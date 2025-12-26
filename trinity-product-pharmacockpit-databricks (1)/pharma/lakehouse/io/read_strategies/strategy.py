from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Union

from pyspark.errors import PySparkException
from pyspark.sql.connect import functions as F
from pyspark.sql.connect.column import Column
from pyspark.sql.connect.dataframe import DataFrame
from pyspark.sql.streaming.query import StreamingQuery

from pharma.config.strategy import (
    AutoloaderReadStrategyConfig,
    BaseReadStrategyConfig,
    DataFrameReaderStrategyConfig,
    DeltaReadStrategyConfig,
)
from pharma.constants import AuditColumn, Layer, ReadStrategy, dbutils, spark
from pharma.logging import Logger


class BaseReadStrategy(ABC):
    """Base class for read strategies"""

    STRATEGY_NAME: ReadStrategy

    def __init__(self, config: BaseReadStrategyConfig):
        """
        Initialize the read strategy with the given configuration.

        Args:
            config (BaseReadStrategyConfig): Configuration for the read strategy.
        """
        self.config = config
        self.logger = Logger(self.__class__.__name__)

    @abstractmethod
    def read(self) -> Optional[DataFrame]:
        """
        Read data using the specific strategy.

        Returns:
            Optional[DataFrame]: DataFrame containing the read data, or None if no data is found.
        """
        ...


class DeltaStrategy(BaseReadStrategy):
    """Delta implementation of read strategy."""

    STRATEGY_NAME = ReadStrategy.DELTA

    def __init__(self, config: DeltaReadStrategyConfig):
        super().__init__(config)

        # Setting it again so that vs code can infer the type correctly
        self.config = config

    def read(
        self, filter_expression: Union[str, Column] = F.lit(True)
    ) -> Optional[DataFrame]:
        """Read data from Delta table with optional incremental filtering."""
        # Check if the table exists before reading
        if not spark.catalog.tableExists(self.config.qualified_table_name):
            return
        self.logger.info(f"Reading Delta table: {self.config.qualified_table_name}")
        self.logger.info(f"Configuration: {self.config}")
        df = spark.read.table(self.config.qualified_table_name)

        if self.config.incremental_start_time:
            df = self._apply_incremental_filter(df)

        if filter_expression is not None:
            self.logger.info(f"Applying filter: {filter_expression}")
            df = df.filter(filter_expression)

        return df

    def _apply_incremental_filter(self, df: DataFrame) -> DataFrame:
        """Apply incremental time filter to DataFrame."""
        self.logger.info(
            f"Applying incremental filter from {self.config.incremental_start_time} to {self.config.incremental_end_time}"
        )
        return df.filter(
            F.col(AuditColumn.TRINITY_UPDATED_AT.value).between(
                self.config.incremental_start_time, self.config.incremental_end_time
            )
        )


class DataFrameReaderStrategy(BaseReadStrategy):
    """DataFrameReader implementation of read strategy."""

    STRATEGY_NAME = ReadStrategy.DATAFRAME_READER

    def __init__(self, config: DataFrameReaderStrategyConfig):
        super().__init__(config)

        # Setting it again so that vs code can infer the type correctly
        self.config = config

    def read(self, filter_expression: Union[str, Column] = F.lit(True)) -> DataFrame:
        """Read data using Spark DataFrame reader."""
        self.logger.info(f"Reading {self.config.format} file from {self.config.path}")
        self.logger.info(f"Configuration: {self.config}")
        df = self._create_base_reader().load(self.config.path)
        df = df.filter(filter_expression)
        return self._apply_partition_filters(df)

    def _create_base_reader(self):
        """Create configured Spark DataFrame reader."""
        return (
            spark.read.schema(self.config.schema)
            .format(self.config.format)
            .options(**self.config.file_format_options)
        )

    def _apply_partition_filters(self, df: DataFrame) -> DataFrame:
        """Apply partition filters to DataFrame if specified."""
        if self.config.partition_filters:
            self.logger.info(
                f"Applying partition filters: {self.config.partition_filters}"
            )
        for col, values in self.config.partition_filters.items():
            if values:
                df = df.filter(F.col(col).isin(values))
        return df


class AutoloaderStrategy(BaseReadStrategy):
    """Autoloader implementation of read strategy."""

    STRATEGY_NAME = ReadStrategy.AUTOLOADER

    def __init__(self, config: AutoloaderReadStrategyConfig):
        super().__init__(config)

        # Setting it again so that vs code can infer the type correctly
        self.config = config

    def read(self) -> Optional[DataFrame]:
        """Read data using Databricks Autoloader."""
        self.logger.info(f"Using AUTOLOADER to read from {self.config.path}")
        self.logger.info(f"Configuration: {self.config}")

        if self.config.reset_checkpoint:
            self.reset_checkpoint()

        try:
            df = self._create_streaming_reader()
            df = self._add_audit_columns(df)
        except PySparkException as pe:
            if pe.getErrorClass() == "CF_EMPTY_DIR_FOR_SCHEMA_INFERENCE":
                self.logger.error(
                    f"[CF_EMPTY_DIR_FOR_SCHEMA_INFERENCE] No new files found on path: {self.config.path}"
                )
                # Return any previously staged data
                self.logger.info(
                    "Attempting to read from staging for any previously staged data"
                )
                return self._read_staging()
            elif pe.getErrorClass() == "PATH_NOT_FOUND":
                self.logger.error(
                    f"[PATH_NOT_FOUND] Source entity path was not found: {self.config.path}"
                )
                # Return any previously staged data
                self.logger.info(
                    "Attempting to read from staging for any previously staged data"
                )
                return self._read_staging()
            else:
                raise pe

        query = self._write_stream(df)
        self._validate_processing(query)

        return self._read_staging()

    def _read_staging(self) -> Optional[DataFrame]:
        """Read data from the staging area."""
        self.logger.info(f"Reading from staging path: {self.config.staging_path}")
        try:
            df = spark.read.format(self.config.staging_format).load(
                self.config.staging_path
            )
            df.take(1)
        except PySparkException as e:
            if e.getErrorClass() == "PATH_NOT_FOUND":
                self.logger.error(
                    f"[PATH_NOT_FOUND] Could not find staging path: {self.config.staging_path}. No new records were staged"
                )
                return None
            else:
                self.logger.error(e.message)
                raise e
        return df

    def _create_streaming_reader(self) -> DataFrame:
        """Create and configure streaming reader."""
        reader = spark.readStream.format("cloudFiles")

        # Apply options
        for options in [
            self.config.autoloader_options,
            self.config.file_format_options,
        ]:
            for key, value in options.items():
                reader = reader.option(key, value)
        self.logger.info(f"Reading stream from {self.config.path}")
        return reader.load(self.config.path)

    def _add_audit_columns(self, df: DataFrame) -> DataFrame:
        """Add missing audit columns to DataFrame."""
        for col in AuditColumn.get_columns(Layer.BRONZE):
            if AuditColumn[col].value not in df.columns:
                df = df.withColumn(
                    AuditColumn[col].value, AuditColumn[col].column_expression()
                )
        return df

    def _write_stream(self, df: DataFrame) -> StreamingQuery:
        """Configure and start the streaming write."""
        writer = (
            df.writeStream.format(self.config.staging_format)
            .trigger(availableNow=True)
            .outputMode("append")
        )

        # Apply write options
        for key, value in self.config.write_options.items():
            writer = writer.option(key, value)
        self.logger.info(f"Staging stream at {self.config.staging_path}")
        return writer.start(self.config.staging_path)

    def _validate_processing(self, query: StreamingQuery) -> None:
        """Validate streaming query results."""
        query.awaitTermination()

        progress = query.lastProgress
        if not progress:
            raise ValueError(self._get_error_message())

        last_progress = progress
        num_input_rows = last_progress.get("numInputRows", 0)

        if num_input_rows == 0:
            self.logger.error("No new records were processed by autoloader.")
            return
            # raise FileNotFoundError(self._get_error_message())

        self.logger.info(f"Successfully staged {num_input_rows} new records")

    def _get_error_message(self) -> str:
        """Get formatted error message for processing failures."""
        return (
            "No new records were processed by autoloader. Please check:\n"
            "1. If source data exists at the specified path\n"
            "2. If the file pattern matches your source files\n"
            "3. If the file format and options are correct"
        )

    def reset_checkpoint(self) -> None:
        """Reset the checkpoint for the autoloader strategy."""
        checkpoint_location = self.config.write_options.get("checkpointLocation")
        if checkpoint_location:
            self.logger.info(f"Resetting checkpoint at {checkpoint_location}")
            dbutils.fs.rm(checkpoint_location, recurse=True)

    def clean_staging(self) -> None:
        """Clean the staging area for the autoloader strategy."""
        if self.config.staging_path:
            self.logger.info(f"Cleaning staging path at {self.config.staging_path}")
            dbutils.fs.rm(self.config.staging_path, recurse=True)
