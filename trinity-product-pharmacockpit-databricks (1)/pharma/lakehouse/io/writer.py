from typing import Optional, Union

from delta.tables import DeltaTable
from pyspark.errors.exceptions.connect import SparkConnectGrpcException
from pyspark.sql.connect.column import Column
from pyspark.sql.connect.dataframe import DataFrame

from pharma.config.entity import EntityConfig
from pharma.config.lakehouse import LakehouseConfig
from pharma.constants import (
    Layer,
    WriteStrategyMode,
    spark,
)
from pharma.lakehouse.io.write_strategies import (
    BaseWriteStrategy,
    WriteStrategyFactory,
)
from pharma.utils.utils import retry

try:
    from pyspark.dbutils import DBUtils

    dbutils = DBUtils(spark)
except ModuleNotFoundError:
    ...


class EntityWriter:
    """Writer class for handling entity write operations to the data lakehouse."""

    def __init__(
        self,
        lakehouse_config: LakehouseConfig,
        entity_config: EntityConfig,
        layer_id: Layer,
    ):
        """
        Initialize the EntityWriter.

        Args:
            lakehouse_config (LakehouseConfig): The lakehouse configuration object.
            entity_config (EntityConfig): The entity configuration object.
            layer_id (str): The data layer identifier.
        """
        self.__lakehouse_config = lakehouse_config
        self.__entity_config = entity_config
        self.__layer_id = layer_id
        self.__prev_layer_id = layer_id.previous_layer()
        self.__target_table_name = f"{self.__lakehouse_config.qualified_table_name(self.__entity_config.name, self.__layer_id)}"

        self.write_factory = WriteStrategyFactory()

    def write(self, df: DataFrame, mode: Optional[WriteStrategyMode], **options):
        """
        Write the DataFrame to the target table using the configured write strategy.

        Args:
            df (DataFrame): The DataFrame to write.
            overwrite (bool, optional): Whether to overwrite the table. Defaults to False.
            **kwargs: Additional keyword arguments for specific strategies.
        """
        self.__write_strategy: BaseWriteStrategy = self.write_factory.get(
            self.__entity_config.write_strategy.name,
            lakehouse_config=self.__lakehouse_config,
            entity_config=self.__entity_config,
            layer_id=self.__layer_id,
            **options,
        )
        mode = mode if mode else self.__entity_config.write_strategy.mode

        return self.__write_strategy.write(df, mode, **options)

    @property
    def write_strategy(self) -> BaseWriteStrategy:
        """
        Get the write strategy being used by the EntityWriter.
        Returns:
            BaseWriteStrategy: The write strategy instance.
        """
        return self.__write_strategy

    @retry(
        tries=3,
        delay=10,
        backoff=2,
        exceptions=(SparkConnectGrpcException,),
        optimistic=True,
    )
    def optimize(self):
        """
        Optimize the target Delta table by compacting small files.

        Returns:
            None
        """
        target_table = DeltaTable.forName(spark, self.__target_table_name)
        print(f"Optimizing {self.__target_table_name}")
        return target_table.optimize().executeCompaction()

    def vacuum(self, retention_threshold: int = 168, dry_run: bool = False):
        """
        Vacuums the table based on the retention threshold.

        Args:
            retention_threshold (int, optional): Delta table data files are deleted according to the time
                they have been logically removed from Delta's transaction log plus retention hours.
                Defaults to 7 days i.e. 168 hours.
            dry_run (bool, optional): Whether to run a dry run. Defaults to False.
                If True, the vacuum statement is printed but not executed.
                This is useful for debugging.
        """
        vacuum_statement = (
            f"VACUUM {self.__target_table_name} RETAIN {retention_threshold} HOURS"
        )
        if dry_run:
            vacuum_statement += " DRY RUN"
        print(f"Vacuuming {self.__target_table_name}")

    def delete(self, condition: Optional[Union[Column, str]] = None):
        """
        Delete records from the target table based on a condition, or truncate the table.

        Args:
            condition (Union[Column, str], optional): The condition for deleting records. If None, truncates the table.

        Returns:
            None
        """
        target_table = DeltaTable.forName(spark, self.__target_table_name)
        if condition is not None:
            print(
                f"Deleting records from {self.__target_table_name} matching condition"
            )
            return target_table.delete(condition=condition)
        else:
            print(f"Truncating {self.__target_table_name}")
            return target_table.delete()
