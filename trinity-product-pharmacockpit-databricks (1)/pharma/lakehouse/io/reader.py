from datetime import datetime
from typing import Optional

from pyspark.sql.connect.dataframe import DataFrame

from pharma.config.entity import EntityConfig
from pharma.config.lakehouse import LakehouseConfig
from pharma.constants import AuditColumn, Layer
from pharma.lakehouse.io.read_strategies import BaseReadStrategy, ReadStrategyFactory
from pharma.logging import Logger


class EntityReader:
    """Reader for entities in the data lakehouse."""

    def __init__(
        self,
        lakehouse_config: LakehouseConfig,
        entity_config: EntityConfig,
        layer_id: Layer,
    ):
        """
        Initialize the EntityReader.

        Args:
            lakehouse_config (LakehouseConfig): The lakehouse configuration object.
            entity_config (EntityConfig): The entity configuration object.
            layer_id (Layer): The data layer identifier.
        """
        self.logger = Logger(self.__class__.__name__)
        self.__lakehouse_config = lakehouse_config
        self.__entity_config = entity_config
        self.__layer_id = layer_id
        self.__prev_layer_id = layer_id.previous_layer()

        self.read_factory = ReadStrategyFactory()

    def read(self, **options) -> Optional[DataFrame]:
        """
        Reads entity data using the configured read strategy.

        This method retrieves the appropriate read strategy from the read factory based on the entity configuration,
        and uses it to load the data for the specified layer.

        Keyword Args:
            **options: Additional options to pass to the read strategy.
        """
        self.logger.info(
            f"Fetching read strategy for entity: {self.__entity_config.name}"
        )
        self.__read_strategy: BaseReadStrategy = self.read_factory.get(
            self.__entity_config.read_strategy.name,
            lakehouse_config=self.__lakehouse_config,
            entity_config=self.__entity_config,
            layer_id=self.__layer_id,
            **options,
        )

        return self.__read_strategy.read(**options)

    def read_source(
        self,
        incremental: bool = True,
        incremental_start_time: Optional[datetime] = None,
        incremental_end_time: Optional[datetime] = datetime.now(),
        **options,
    ) -> Optional[DataFrame]:
        self.logger.info(
            f"Fetching read strategy for source entity: {self.__entity_config.source_entity}"
        )
        source_entity_config = self.__lakehouse_config.get_entity_config(
            entity_id=self.__entity_config.source_entity,
            layer_id=self.__prev_layer_id,
        )

        is_backfill = False
        incremental_end_time = incremental_end_time or datetime.now()
        if incremental:
            target_df = self.read()
            if target_df is None:
                self.logger.warning(
                    f"No data found in the target table for entity {self.__entity_config.name}. "
                    "Assuming this is the first read."
                )
                # For first time reading, we do not have any data in the target table.
                incremental_start_time = None

            else:
                if incremental_start_time:
                    self.logger.info(
                        f"Attempting to backfill entity {self.__entity_config.name} from {incremental_start_time} to {incremental_end_time}"
                    )
                    is_backfill = True
                else:
                    self.logger.info(
                        f"Computing 'incremental_start_time' using expression max({AuditColumn.TRINITY_UPDATED_AT.value})"
                    )
                    incremental_start_time = target_df.selectExpr(
                        f"max({AuditColumn.TRINITY_UPDATED_AT.value})"
                    ).first()[0]

            self.logger.info(
                f"Attempting to read the source entity {source_entity_config.name} incrementally"
            )
        else:
            incremental_start_time = None
            incremental_end_time = None
            self.logger.info(
                f"Attempting to read the source entity {source_entity_config.name} fully"
            )

        self.__source_read_strategy: BaseReadStrategy = self.read_factory.get(
            source_entity_config.read_strategy.name,
            lakehouse_config=self.__lakehouse_config,
            entity_config=source_entity_config,
            layer_id=self.__prev_layer_id,
            is_incremental=incremental,
            is_backfill=is_backfill,
            incremental_start_time=incremental_start_time,
            incremental_end_time=incremental_end_time,
            **options,
        )

        source_df = self.__source_read_strategy.read(**options)

        return source_df

    @property
    def read_strategy(self) -> BaseReadStrategy:
        """
        Get the read strategy used by the EntityReader.

        Returns:
            BaseReadStrategy: The read strategy instance.
        """
        return self.__read_strategy

    @property
    def source_read_strategy(self) -> BaseReadStrategy:
        """
        Get the source read strategy used by the EntityReader.

        Returns:
            BaseReadStrategy: The source read strategy instance.
        """
        return self.__source_read_strategy
