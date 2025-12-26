from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod

from delta import DeltaTable
from pyspark.errors import PySparkException
from pyspark.sql.connect import functions as F
from pyspark.sql.connect.dataframe import DataFrame
from pyspark.sql.connect.readwriter import DataFrameWriter

from pharma.config.strategy import BaseWriteStrategyConfig, DeltaWriteStrategyConfig
from pharma.constants import (
    AuditColumn,
    WriteStrategy,
    WriteStrategyMode,
    spark,
)
from pharma.env.env import Catalog, CloudStorageManager
from pharma.logging import Logger
from pharma.utils.utils import set_owner


class BaseWriteStrategy(ABC):
    """Base class for write strategies."""

    STRATEGY_NAME = None

    def __init__(self, config: BaseWriteStrategyConfig):
        """
        Initialize the write strategy with the given configuration.

        Args:
            config (BaseWriteStrategyConfig): Configuration for the write strategy.
        """
        self.config = config
        self.logger = Logger(self.__class__.__name__)

    @abstractmethod
    def write(self, df: DataFrame, mode: WriteStrategyMode, **options) -> None:
        """Write data using the strategy."""
        pass


class DeltaWriter:
    """Handles Delta table write operations."""

    PREDICATE_THRESHOLD = 50

    def __init__(self, config: DeltaWriteStrategyConfig):
        """Initialize DeltaWriter with configuration."""
        self.logger = Logger(self.__class__.__name__)
        self.config = config
        self.catalog, self.schema, self.entity_id = config.qualified_table_name.split(
            "."
        )
        self.catalog = Catalog(self.catalog)

    def get_delta_writer(
        self, df: DataFrame, mode: str = "overwrite"
    ) -> DataFrameWriter:
        """Creates a configured Delta writer."""
        writer = df.write.format("delta").mode(mode).option("overwriteSchema", "true")

        if self.config.clustering_columns:
            writer = writer.clusterBy(self.config.clustering_columns)
        if self.config.partition_columns:
            writer = writer.partitionBy(self.config.partition_columns)

        return writer

    def write_external_table(self, df: DataFrame) -> None:
        """Writes DataFrame to external Delta table."""
        writer = self.get_delta_writer(df)
        external_location = getattr(
            CloudStorageManager(),
            f"trinity_pharma_lakehouse_{self.config.layer_id.value}",
        ).get_path(self.schema, self.entity_id, "/")
        writer.option("path", external_location).saveAsTable(
            self.config.qualified_table_name
        )

    def write_managed_table(self, df: DataFrame) -> None:
        """Writes DataFrame to managed Delta table."""
        self.get_delta_writer(df).saveAsTable(self.config.qualified_table_name)


class DeltaStrategy(BaseWriteStrategy):
    """Delta Lake implementation of write strategy."""

    STRATEGY_NAME = WriteStrategy.DELTA

    def __init__(self, config: DeltaWriteStrategyConfig):
        """Initialize DeltaStrategy with configuration."""
        super().__init__(config)

        # Setting it again so that vs code can infer the type correctly
        self.config = config
        self.delta_writer = DeltaWriter(self.config)
        self.table = None

    def write(self, df: DataFrame, mode: WriteStrategyMode, **options) -> None:
        """Main write method that delegates to appropriate write strategy."""
        table_exists = self.delta_writer.catalog.table_exists(
            self.delta_writer.schema, self.delta_writer.entity_id
        )
        write_mode = mode or self.config.mode

        self.logger.info(
            f"Running using {self.STRATEGY_NAME} strategy in {write_mode} mode"
        )

        write_methods = {
            WriteStrategyMode.OVERWRITE: self._overwrite,
            WriteStrategyMode.MERGE: self._merge,
            WriteStrategyMode.APPEND: self._append,
            WriteStrategyMode.PARTITION_OVERWRITE: self._partition_overwrite,
            WriteStrategyMode.REPLACE_WHERE: self._replace_where,
        }

        if not table_exists or write_mode == WriteStrategyMode.OVERWRITE:
            write_methods[WriteStrategyMode.OVERWRITE](df)
        else:
            write_method = write_methods.get(write_mode)
            if write_method:
                write_method(df, **options)
            else:
                raise ValueError(f"Unsupported write mode: {write_mode}")

        # Apply table comment if specified in the config
        self._apply_table_comment()

        # Apply column comments if specified in the config
        self._apply_columns_comments()

    def _get_delta_table(self) -> DeltaTable:
        """Gets or creates DeltaTable instance."""
        if not self.table:
            self.table = DeltaTable.forName(spark, self.config.qualified_table_name)
        return self.table

    def _apply_table_comment(self) -> None:
        """
        Apply comment to the Delta table based on the configuration.

        This method checks if a comment is defined in the configuration and applies it
        to the Delta table.
        """
        if self.config.comment:
            existing_comment = json.loads(
                spark.sql(
                    f"DESCRIBE EXTENDED {self.config.qualified_table_name} AS JSON"
                ).collect()[0]["json_metadata"]
            ).get("comment")

            # Check if the existing comment is different from the one in config or if it doesn't exist
            if not existing_comment or self.config.comment != existing_comment:
                self.logger.info(
                    f"Applying comment to table {self.config.qualified_table_name}"
                )
                try:
                    spark.sql(
                        f"""COMMENT ON TABLE {self.config.qualified_table_name} IS "{self.config.comment}" """
                    )
                except PySparkException as e:
                    self.logger.warning(f"Failed to add comment to table: {e}")

    def _apply_columns_comments(self) -> None:
        """
        Apply comments to columns in the Delta table based on the configuration.

        This method iterates through the columns defined in the configuration and applies
        comments to each column in the Delta table.
        """
        df = self._get_delta_table().toDF()
        schema = df.schema
        comments = {col.name: col.comment for col in self.config.columns if col.comment}
        for field in schema.fields:
            if field.name in comments:
                comment = comments[field.name]
                if field.metadata.get("comment") != comment:
                    self.logger.info(
                        f"Adding comment '{comment}' to column '{field.name}' in table {self.config.qualified_table_name}"
                    )
                    # Use SQL to add comments to the column
                    try:
                        spark.sql(
                            f"ALTER TABLE {self.config.qualified_table_name} ALTER COLUMN {field.name} COMMENT '{comment}'"
                        )
                    except PySparkException as e:
                        self.logger.warning(
                            f"Failed to add comment to column '{field.name}': {e}"
                        )

    def _apply_pk_constraint(self) -> None:
        """
        Apply primary key constraints to the Delta table based on the configuration.

        This method checks if primary keys are defined in the configuration and applies
        the constraints to the Delta table.
        """
        if not self.config.primary_keys:
            return

        entity_name = self.config.qualified_table_name.split(".")[-1]

        self.logger.info(
            f"Applying primary key constraint on columns {self.config.primary_keys} in table {self.config.qualified_table_name}"
        )

        # First, alter primary key columns to be NOT NULL
        for pk_column in self.config.primary_keys:
            try:
                self.logger.info(
                    f"Setting column {pk_column} as NOT NULL in table {self.config.qualified_table_name}"
                )
                spark.sql(
                    f"ALTER TABLE {self.config.qualified_table_name} ALTER COLUMN {pk_column} SET NOT NULL"
                )
            except PySparkException as e:
                self.logger.warning(
                    f"Failed to set column {pk_column} as NOT NULL: {e}. This might be because the column is already NOT NULL or contains NULL values."
                )

        # Drop existing primary key constraint if it exists
        spark.sql(
            f"ALTER TABLE {self.config.qualified_table_name} DROP CONSTRAINT IF EXISTS pk_{entity_name}"
        )

        # Add new primary key constraint
        spark.sql(
            f"ALTER TABLE {self.config.qualified_table_name} ADD CONSTRAINT pk_{entity_name} PRIMARY KEY ({', '.join(self.config.primary_keys)})"
        )

    def _append(self, df: DataFrame, **options) -> None:
        """Append records to the target table."""
        self.logger.info(
            f"Appending records into table {self.config.qualified_table_name}"
        )
        df.write.insertInto(self.config.qualified_table_name, overwrite=False)

    def _merge(self, df: DataFrame, **options) -> None:
        """Merge records into the target table using Delta Lake merge."""
        target_table = self._get_delta_table()
        base_condition = options.get(
            "merge_condition",
            " AND ".join(
                [f"tgt.`{key}` <=> src.`{key}`" for key in self.config.primary_keys]
            ),
        )
        predicate_condition = options.get(
            "predicate_condition", self._generate_predicates(df, **options)
        )
        merge_condition = (
            f"{base_condition} AND ({predicate_condition})"
            if predicate_condition
            else base_condition
        )

        update_condition = options.get(
            "update_condition",
            {
                f"tgt.{col.name}": (col.update_expression or f"src.{col.name}")
                for col in self.config.columns
                if col.name in df.columns
                and col.name
                not in set(
                    self.config.primary_keys + [AuditColumn.TRINITY_CREATED_AT.value]
                )
            },
        )

        # We only want to insert columns that are present in the df & config
        insert_expression = {
            f"tgt.{col.name}": f"src.{col.name}"
            for col in self.config.columns
            if col.name in df.columns
        }

        self.logger.info(
            f"Merging records into table {self.config.qualified_table_name}"
        )
        self.logger.info(f"Using merge condition - {merge_condition}")

        merge_builder = (
            target_table.alias("tgt")
            .merge(df.alias("src"), merge_condition)
            .whenMatchedUpdate(set=update_condition)
            .whenNotMatchedInsert(values=insert_expression)
        )

        if self.config.options.get("when_not_matched_by_source_delete"):
            merge_builder = merge_builder.whenNotMatchedBySourceDelete(
                condition=predicate_condition
            )

        merge_builder.execute()

    def _generate_predicates(self, df: DataFrame, **options) -> str:
        """
        Generate predicate conditions for merge or replace operations.

        Args:
            df (DataFrame): The DataFrame for which to generate predicates.
            **options: Additional keyword arguments.

        Returns:
            str: The generated predicate condition string.
        """
        self.logger.info("Attempting to generate generic predicate condition")
        predicate_condition = ""

        # Gather predicate columns from config
        # Predicate generation can only be reliably done on partition columns
        predicate_columns = self.config.partition_columns

        if not predicate_columns:
            return predicate_condition

        # Sort so that string columns appear first
        predicate_columns_dtypes = df.select(*predicate_columns).dtypes
        predicate_columns_dtypes.sort(key=lambda c: 1 if c[1] == "string" else 2)
        predicate_columns = [c[0] for c in predicate_columns_dtypes]

        last_column = predicate_columns[-1]
        last_column_dtype = df.select(last_column).dtypes[0][1]
        all_predicates = []
        if last_column_dtype not in ("string", "boolean"):
            predicates = df.groupby(predicate_columns[:-1]).agg(
                F.min(last_column).alias(f"min_{last_column}"),
                F.max(last_column).alias(f"max_{last_column}"),
            )
        else:
            predicates = df.select(predicate_columns).distinct()

        if predicates.count() > self.delta_writer.PREDICATE_THRESHOLD:
            return ""

        predicate_rows = predicates.collect()

        for row in predicate_rows:
            per_row = []
            for col in predicate_columns[:-1]:
                per_row.append(f"tgt.{col} = '{row[col]}'")

            if last_column_dtype not in ("string", "boolean"):
                min, max = row[f"min_{last_column}"], row[f"max_{last_column}"]
                per_row.append(f"tgt.{last_column} BETWEEN '{min}' AND '{max}'")
            else:
                per_row.append(f"tgt.{last_column} = '{row[last_column]}'")

            all_predicates.append(f"({' AND '.join(per_row)})")

        predicate_condition = " OR ".join(all_predicates)
        return predicate_condition

    def _overwrite(self, df: DataFrame) -> None:
        """
        Overwrite the target table with the provided DataFrame.

        Args:
            df (DataFrame): The DataFrame to overwrite the table with.
        """
        self.logger.info(f"Overwriting table {self.config.qualified_table_name}")

        if self.config.table_type == "external":
            self.delta_writer.write_external_table(df)
        else:
            self.delta_writer.write_managed_table(df)
        try:
            self._apply_pk_constraint()
        except PySparkException as e:
            self.logger.error(
                f"Failed to apply primary key constraint: {e}. Continuing without primary key."
            )

        # Set owner for the table
        set_owner(self.config.qualified_table_name)

    def _partition_overwrite(self, df: DataFrame, **options) -> None:
        """
        Dynamically overwrite partitions of the target table.

        Args:
            df (DataFrame): The DataFrame to write.
            **options: Additional keyword arguments.

        Raises:
            ValueError: If partition_columns are not set or the target table is not partitioned.
        """
        partition_columns = self.config.partition_columns
        qualified_table_name = self.config.qualified_table_name

        if not partition_columns:
            raise ValueError(
                "Please set partition_columns in yaml before using partition_overwrite strategy"
            )

        try:
            spark.sql(f"SHOW PARTITIONS {qualified_table_name}")
        except PySparkException as pe:
            raise ValueError("The target table is not partitioned") from pe

        self.logger.info(
            f"Dynamically overwriting partitions of table {qualified_table_name}"
        )
        df.write.option("partitionOverwriteMode", "dynamic").insertInto(
            qualified_table_name, overwrite=True
        )

    def _replace_where(self, df: DataFrame, replace_condition, **options) -> None:
        """
        Replace data in the target Delta table that matches a specified predicate condition.

        Args:
            df (DataFrame): The DataFrame containing new data to write.
            replace_condition (str): SQL predicate condition to identify rows to replace.
            **options: Additional keyword arguments for replace conditions.
        """
        # replacewhere accepts only column names as part of condition
        # hence any prefix is removed
        replace_condition = re.sub(r"\b\w+\.", "", replace_condition)

        self.logger.info(
            f"Replacing data in {self.config.qualified_table_name} matching the predicate {replace_condition}"
        )
        df.write.option("mergeSchema", "true").option(
            "replaceWhere", replace_condition
        ).insertInto(self.config.qualified_table_name, overwrite=True)

    def _scd2(self, df: DataFrame, **options) -> None:
        # TODO: Implement SCD Type 2
        ...
