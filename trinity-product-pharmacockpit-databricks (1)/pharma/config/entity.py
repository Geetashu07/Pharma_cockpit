from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional, Union

from pharma.config.column import ColumnConfig
from pharma.config.strategy import (
    BaseDedupStrategyConfig,
    BaseReadStrategyConfig,
    BaseWriteStrategyConfig,
    StrategyFactory,
)
from pharma.constants import (
    DedupStrategy,
    ReadStrategy,
    WriteStrategy,
    WriteStrategyMode,
)


class EntityConfig:
    """Configuration class for an entity."""

    def __init__(
        self,
        name: str,
        comment: Optional[str] = None,
        columns: Optional[List[Dict]] = None,
        primary_keys: Optional[List[str]] = None,
        partition_columns: Optional[List[str]] = None,
        clustering_columns: Optional[List[str]] = None,
        write_strategy: Optional[Union[Dict, BaseWriteStrategyConfig]] = None,
        read_strategy: Optional[Union[Dict, BaseReadStrategyConfig]] = None,
        dedup_strategy: Optional[Union[Dict, BaseDedupStrategyConfig]] = None,
        source_entity: Optional[str] = None,
        lov_entity: Optional[str] = None,
        **kwargs,
    ) -> None:
        """
        Initialize an EntityConfig instance.

        Args:
            name (str): The entity name.
            columns (Tuple[Dict], optional): Tuple of column definitions.
            primary_keys (Tuple[str], optional): Tuple of primary key column names.
            partition_columns (Tuple[str], optional): Tuple of partition column names.
            clustering_columns (Tuple[str], optional): Tuple of clustering column names.
            write_strategy (Union[Dict, BaseWriteStrategyConfig], optional): Write strategy config.
            read_strategy (Union[Dict, BaseReadStrategyConfig], optional): Read strategy config.
            dedup_strategy (Union[Dict, BaseDedupStrategyConfig], optional): Deduplication strategy config.
            source_entity (str, optional): Source entity name.
            lov_entity (str, optional): List of values entity name in SQL Server.
            **kwargs: Additional keyword arguments.

        Raises:
            ValueError: If both clustering_columns and partition_columns are set,
                      or if strategy configuration is invalid.
        """
        self.name = name
        self.comment = comment
        self.columns = [ColumnConfig(**col) for col in (columns or [])]
        self.primary_keys = primary_keys if primary_keys else []
        self.partition_columns = partition_columns if partition_columns else []
        self.clustering_columns = clustering_columns if clustering_columns else []

        # Handle write strategy
        if isinstance(write_strategy, dict):
            self.write_strategy = StrategyFactory.create_write_strategy(write_strategy)
        elif isinstance(write_strategy, BaseWriteStrategyConfig):
            self.write_strategy = write_strategy
        else:
            self.write_strategy = StrategyFactory.create_write_strategy(
                self.__default_write_strategy()
            )

        # Handle read strategy
        if isinstance(read_strategy, dict):
            self.read_strategy = StrategyFactory.create_read_strategy(read_strategy)
        elif isinstance(read_strategy, BaseReadStrategyConfig):
            self.read_strategy = read_strategy
        else:
            self.read_strategy = StrategyFactory.create_read_strategy(
                self.__default_read_strategy()
            )

        # Handle dedup strategy
        if isinstance(dedup_strategy, dict):
            self.dedup_strategy = StrategyFactory.create_dedup_strategy(dedup_strategy)
        elif isinstance(dedup_strategy, BaseDedupStrategyConfig):
            self.dedup_strategy = dedup_strategy
        else:
            self.dedup_strategy = StrategyFactory.create_dedup_strategy(
                self.__default_dedup_strategy()
            )

        self.source_entity = source_entity or name
        self.lov_entity = lov_entity or name

        self._validate_configuration()

    def _validate_configuration(self) -> None:
        """Validate the entity configuration."""
        if self.clustering_columns and self.partition_columns:
            raise ValueError(
                "Only one of partition_columns or clustering_columns may be set. "
                "Clustering should be preferred over partitioning."
            )

        # Validate column names exist in configuration
        defined_columns = {col.name for col in self.columns}
        for key in self.primary_keys:
            if key not in defined_columns:
                raise ValueError(f"Primary key '{key}' not found in column definitions")

        for col in self.partition_columns + self.clustering_columns:
            if col not in defined_columns:
                raise ValueError(f"Column '{col}' not found in column definitions")

    def __default_write_strategy(self) -> Dict[str, Enum]:
        """Get the default write strategy configuration."""
        return {
            "name": WriteStrategy.DELTA,
            "mode": WriteStrategyMode.MERGE,
        }

    def __default_read_strategy(self) -> Dict[str, Enum]:
        """Get the default read strategy configuration."""
        return {
            "name": ReadStrategy.DELTA,
        }

    def __default_dedup_strategy(self) -> Dict:
        """Get the default deduplication strategy configuration."""
        return {
            "name": DedupStrategy.PRIMARY,
            "order": ["date_id"],
        }
