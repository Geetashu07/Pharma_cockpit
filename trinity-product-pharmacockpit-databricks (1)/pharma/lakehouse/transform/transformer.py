from typing import Callable, Dict, List, Optional

from pyspark.sql.connect import functions as F
from pyspark.sql.connect import types as T
from pyspark.sql.connect.dataframe import DataFrame
from pyspark.sql.connect.window import Window

from pharma.config.column import ColumnConfig
from pharma.config.entity import EntityConfig
from pharma.constants import AuditColumn, DedupStrategy, Layer
from pharma.env.env import CatalogManager, SQLServerManager
from pharma.logging import Logger


class EntityTransformer:
    """Class for transforming entity DataFrames (deduplication, audit columns, renaming, etc.)."""

    def __init__(
        self,
        entity_config: EntityConfig,
        layer_id: Layer,
    ):
        """
        Initialize the EntityTransformer.

        Args:
            entity_config (EntityConfig): The entity configuration object.
            layer_id (Layer): The data layer identifier.
        """
        self.__entity_config = entity_config
        self.__layer_id = layer_id
        self.logger = Logger(self.__class__.__name__)

    def dedup(self, df: DataFrame, partition_spec=None, order_spec=None) -> DataFrame:
        """
        Deduplicate the DataFrame based on the entity's deduplication strategy.

        Args:
            df (DataFrame): The input DataFrame to deduplicate.

        Returns:
            DataFrame: The deduplicated DataFrame.
        """
        dedup_strategy = self.__entity_config.dedup_strategy

        # set partition spec
        if not partition_spec and dedup_strategy.name == DedupStrategy.PRIMARY:
            partition_spec = self.__entity_config.primary_keys

        # set order spec
        order_cols = dedup_strategy.order
        if not order_spec:
            order_spec = (
                [F.col(col).desc() for col in order_cols]
                if order_cols
                else [F.lit(1).desc()]
            )

        dups_window_spec = Window.partitionBy(partition_spec).orderBy(order_spec)
        deduped_df = (
            df.select("*", F.row_number().over(dups_window_spec).alias("dups_rank"))
            .where("dups_rank = 1")
            .drop("dups_rank")
        )
        return deduped_df

    def add_audit_columns(self, df: DataFrame) -> DataFrame:
        """
        Add audit columns to the DataFrame as per the layer and configuration.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with audit columns added.
        """
        audited_df = df

        # Re-create audit columns for silver & gold layers
        if self.__layer_id in {Layer.SILVER, Layer.GOLD}:
            df = df.drop(
                *[
                    AuditColumn[col].value
                    for col in AuditColumn.get_columns(self.__layer_id)
                ]
            )

        for col in AuditColumn.get_columns(self.__layer_id):
            if AuditColumn[col].value in df.columns:
                continue
            audited_df = audited_df.withColumn(
                AuditColumn[col].value, AuditColumn[col].column_expression()
            )

        return audited_df

    def rename_columns(self, df: DataFrame) -> DataFrame:
        """
        Rename columns in the DataFrame based on the entity configuration.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with columns renamed.
        """
        renamed_df = df
        column_config: ColumnConfig
        for column_config in self.__entity_config.columns:
            if isinstance(column_config.source_name, list):
                source_columns = column_config.source_name
                existing_source_columns = [
                    column for column in source_columns if column in df.columns
                ]
                if existing_source_columns:
                    renamed_df = renamed_df.withColumn(
                        column_config.name, F.coalesce(*existing_source_columns)
                    )
            elif column_config.source_name in df.columns:
                renamed_df = renamed_df.withColumnRenamed(
                    column_config.source_name, column_config.name
                )

        return renamed_df

    def cast_datatype(self, df: DataFrame) -> DataFrame:
        """
        Cast columns in the DataFrame to the types specified in the entity configuration.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with columns cast to specified types.
        """
        casted_df = df

        column_config: ColumnConfig
        for column_config in self.__entity_config.columns:
            if column_config.data_type and column_config.name in df.columns:
                casted_df = casted_df.withColumn(
                    column_config.name,
                    F.col(column_config.name).cast(column_config.data_type),
                )
        return casted_df

    def trim(self, df: DataFrame) -> DataFrame:
        """
        Trim whitespace from string columns in the DataFrame.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with string columns trimmed.
        """
        string_columns = [
            col for col, dtype in df.dtypes if dtype in ["string", "varchar", "char"]
        ]
        if not string_columns:
            return df

        return df.withColumns({col: F.trim(F.col(col)) for col in string_columns})

    def harmonize(self, df: DataFrame) -> DataFrame:
        """
        Rename and cast columns in the DataFrame according to the entity configuration.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The harmonized DataFrame.
        """
        renamed_df = self.rename_columns(df)
        casted_df = self.cast_datatype(renamed_df)
        return casted_df

    def derive_columns(self, df: DataFrame) -> DataFrame:
        """
        Apply column expressions defined in the entity configuration to the DataFrame.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with column expressions applied.
        """
        expressions = {
            col.name: col.column_expression
            for col in self.__entity_config.columns
            if col.column_expression is not None
        }
        if not expressions:
            return df

        return df.withColumns(expressions)

    def apply_defaults(self, df: DataFrame) -> DataFrame:
        """
        Coalesce nulls with default value expression specified in config. The value can either be a literal or a spark expression.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with defaults applied.
        """
        defaults = {
            col.name: F.coalesce(F.col(col.name), col.default_value.cast(col.data_type))
            for col in self.__entity_config.columns
            if col.default_value is not None
        }

        if not defaults:
            return df

        return df.withColumns(defaults)

    def has_lov_changed(self, target_df: DataFrame) -> Dict[tuple, bool]:
        """Checks if the Local to Global Value (LOV) mappings have changed since the last run for each (source, country) pair.

        target_df (DataFrame): The target DataFrame containing the latest processed data, including 'source', 'country', and audit columns.

        Dict[tuple, bool]: A dictionary where each key is a (source, country) tuple and the value is True if the LOV mapping has changed since the last run, otherwise False.
        """
        sources = [
            row["source"]
            for row in target_df.select(F.lower(F.col("source"))).distinct().collect()
        ]
        sources_formatted = "(" + ", ".join(f"'{s}'" for s in sources) + ")"
        query = (
            "SELECT source, country, MAX(dateMapped) as dateMapped "
            "FROM mapping.mappedvalueslov WITH (NOLOCK) "
            f"WHERE LOWER(tableName) = LOWER('{self.__entity_config.lov_entity.removeprefix('mart_')}') and LOWER(source) IN {sources_formatted}"
            "GROUP BY source, country"
        )

        lov_mappings = SQLServerManager.lov.read(query=query)
        max_date_mapped = lov_mappings.collect()

        last_run_date = (
            target_df.groupBy("source", "country")
            .agg(F.max(AuditColumn.TRINITY_UPDATED_AT.value).alias("last_run_date"))
            .collect()
        )

        has_lov_changed = {}

        for row in max_date_mapped:
            source_country = (row["source"], row["country"])
            last_run_row = next(
                (
                    r
                    for r in last_run_date
                    if (r["source"], r["country"]) == source_country
                ),
                None,
            )
            if not last_run_row or row["dateMapped"] > last_run_row["last_run_date"]:
                has_lov_changed[source_country] = True

        return has_lov_changed

    def apply_lov_mappings(self, df: DataFrame) -> DataFrame:
        """
        Apply Local to Global Value (LOV) mappings to the DataFrame.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with LOV mappings applied.
        """
        # Get distinct sources from the DataFrame
        sources = [row["source"] for row in df.select("source").distinct().collect()]
        if not sources:
            self.logger.warning(
                f"No sources found in DataFrame for entity {self.__entity_config.name}"
            )
            return df

        sources_formatted = "(" + ", ".join(f"'{s}'" for s in sources) + ")"

        query = (
            "SELECT CONCAT(LOWER(columnName), '_lov') AS columnName, LOWER(columnValue) AS columnValue, "
            "country, source, mapsTo, dateMapped "
            "FROM mapping.mappedvalueslov WITH (NOLOCK) "
            f"WHERE tableName = '{self.__entity_config.lov_entity.removeprefix('mart_')}' and source IN {sources_formatted}"
        )

        lov_mappings = SQLServerManager.lov.read(query=query)
        lov_mappings = self.dedup(
            lov_mappings,
            partition_spec=["columnName", "columnValue", "source", "country"],
            order_spec=[F.desc("dateMapped")],
        )

        if not lov_mappings.take(1):
            self.logger.warning(
                f"No LOV mappings found for entity {self.__entity_config.name} and sources {sources}"
            )
            return df

        # Find lov columns present in both DataFrame and mappings
        lov_columns = set(list(map(str.lower, df.columns))).intersection(
            set(row["columnName"] for row in lov_mappings.distinct().collect())
        )
        if not lov_columns:
            self.logger.warning(
                f"No columns to map in entity {self.__entity_config.name}"
            )
            return df

        self.logger.info(
            f"Applying LOV mappings for columns {lov_columns} in entity {self.__entity_config.name}"
        )

        # Apply mappings for each lov column
        for idx, lov_col in enumerate(lov_columns):
            col_map = lov_mappings.filter(f"columnName = '{lov_col}'").select(
                "source", "country", "columnValue", "mapsTo"
            )
            df = (
                df.join(
                    col_map.alias(f"col_map_{idx}"),
                    on=(
                        F.lower(df["source"]) == F.lower(F.col(f"col_map_{idx}.source"))
                    )
                    & (
                        F.lower(df["country"])
                        == F.lower(F.col(f"col_map_{idx}.country"))
                    )
                    & (
                        F.when(df[lov_col].isNull(), F.lit("null")).otherwise(
                            F.lower(df[lov_col])
                        )
                        == F.col(f"col_map_{idx}.columnValue")
                    ),
                    how="left",
                )
                .withColumn(
                    lov_col.removesuffix("_lov"),
                    F.col(f"col_map_{idx}.mapsTo"),
                )
                .drop(*[F.col(f"col_map_{idx}.{col}") for col in col_map.columns])
            )

        return df

    def add_missing_columns(self, df: DataFrame) -> DataFrame:
        """Add columns that are missing in DataFrame but declared in config

        Args:
            df (DataFrame): DataFrame to add missing columns

        Returns:
            DataFrame: DataFrame with missing columns added
        """
        # Identify missing columns, ignore case sensitivity
        df_columns = {col.lower() for col in df.columns}
        missing_columns = [
            col
            for col in self.__entity_config.columns
            if col.name.lower() not in df_columns
        ]

        if missing_columns:
            df = df.withColumns(
                {
                    opt_col.name: (
                        opt_col.default_value.cast(opt_col.data_type)
                        if opt_col.default_value is not None
                        else F.lit(None)
                    )
                    for opt_col in missing_columns
                }
            )

        return df

    def select_columns(self, df: DataFrame) -> DataFrame:
        """
        Select and order columns as per the entity configuration

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with selected columns.

        Raises:
            ValueError: If columns are not set in the lakehouse config file.
        """
        if not self.__entity_config.columns:
            raise ValueError("Please set columns in lakehouse config file")
        columns = [
            f"`{col.name}`"
            for col in self.__entity_config.columns
            if not col.skip_selection
        ]

        df = df.select(*columns)
        return df

    def flatten(self, df: DataFrame, sep: str = "-") -> DataFrame:
        """Flattens a Spark DataFrame containing complex types (Array and Struct).

        Args:
            df (DataFrame): The input DataFrame to be flattened.
            sep (str, optional): The separator used to create column names for flattened fields. Defaults to "-".

        Returns:
            DataFrame: The flattened DataFrame.
        """
        complex_fields = [
            field.name
            for field in df.schema.fields
            if isinstance(field.dataType, (T.ArrayType, T.StructType))
        ]

        while complex_fields:
            col_name = complex_fields.pop(0)

            # flatten the struct
            if isinstance(df.schema[col_name].dataType, T.StructType):
                struct_fields = [
                    F.col(col_name + "." + k).alias(col_name + sep + k)
                    for k in df.schema[col_name].dataType.fieldNames()
                ]
                df = df.select("*", *struct_fields).drop(col_name)
                complex_fields.extend(
                    [f for f in df.schema.fieldNames() if f.startswith(col_name + sep)]
                )
            # explode the array
            elif isinstance(df.schema[col_name].dataType, T.ArrayType):
                df = df.withColumn(col_name, F.explode_outer(col_name))
                complex_fields.extend([col_name])

        return df

    def union_by_name(
        self, dfs: List[DataFrame], allow_missing_columns: bool = False
    ) -> DataFrame:
        """Unions a list of DataFrames by name, optionally allowing missing columns.

        Args:
            dfs (List[DataFrame]): A list of DataFrames to be unioned.
            allow_missing_columns (bool, optional): If True, allows missing columns. Default is False.

        Returns:
            DataFrame: A single Spark DataFrame resulting from the union of all input DataFrames.
        """

        # Function for union operation by name
        def unionByName(df1: DataFrame, df2: DataFrame) -> DataFrame:
            return df1.unionByName(df2, allowMissingColumns=allow_missing_columns)

        # pairwise_reduce to combine DataFrames using the unionByName operation
        return self.pairwise_reduce(dfs, unionByName)

    def pairwise_reduce(
        self,
        dfs: List[DataFrame],
        operation: Callable[[DataFrame, DataFrame], DataFrame],
    ) -> DataFrame:
        """Applies a binary operation pairwise to a list of DataFrames until only one DataFrame remains.

        Args:
            dfs (List[DataFrame]): A list of DataFrames to be combined.
            operation (Callable[[DataFrame, DataFrame], DataFrame]): A binary operation to apply pairwise to DataFrames.

        Returns:
            DataFrame: The single remaining DataFrame after applying the operation pairwise.
        """
        while len(dfs) > 1:
            # Combine DataFrames pairwise
            combined_dataframes = [
                operation(df1, df2) for df1, df2 in zip(dfs[::2], dfs[1::2])
            ]

            # Handle the case where there is an odd number of DataFrames
            if len(dfs) % 2 == 1:
                combined_dataframes.append(dfs[-1])

            # Update dataframes to the newly combined list
            dfs = combined_dataframes

        # Return the last remaining DataFrame
        return dfs[0]

    def add_partition_code(self, df: DataFrame) -> DataFrame:
        partitions_df = CatalogManager.sales_catalog.get_dataframe(
            "sales_pharma_cockpit_config", "partitions"
        )

        df = df.drop("PartitionCode")

        return df.join(
            partitions_df,
            on=["Source", "Country"],
        ).select(df["*"], partitions_df["PartitionCode"])

    def enforce_not_nulls(self, df: DataFrame) -> DataFrame:
        """
        Enforce not-null constraints as per the entity configuration.

        Args:
            df (DataFrame): The input DataFrame.

        Returns:
            DataFrame: The DataFrame with not-null constraints enforced.
        """
        not_null_columns = self.__entity_config.primary_keys

        filter_expr = " AND ".join([f"{col} IS NOT NULL" for col in not_null_columns])

        return df.filter(filter_expr)
