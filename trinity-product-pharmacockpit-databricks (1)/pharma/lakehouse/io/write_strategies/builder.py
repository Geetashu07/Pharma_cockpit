from abc import ABC, abstractmethod
from typing import Any, Dict, Protocol

from pharma.config.entity import EntityConfig
from pharma.config.lakehouse import LakehouseConfig
from pharma.config.strategy import DeltaWriteStrategyConfig
from pharma.constants import Layer, WriteStrategy
from pharma.lakehouse.io.write_strategies.strategy import (
    BaseWriteStrategy,
    DeltaStrategy,
)


class StrategyBuilder(Protocol):
    """Protocol for strategy builders."""

    def __call__(self, **kwargs) -> BaseWriteStrategy: ...


class BaseStrategyBuilder(ABC):
    """Abstract base class for strategy builders."""

    @abstractmethod
    def __call__(self, **kwargs) -> BaseWriteStrategy:
        """Build and return a write strategy."""
        pass

    def _apply_config_overrides(
        self, config: DeltaWriteStrategyConfig, options: Dict[str, Any]
    ) -> None:
        """Apply configuration overrides to the write strategy."""
        for key, value in options.items():
            if isinstance(value, dict) and hasattr(config, key):
                for inner_key, inner_value in value.items():
                    getattr(config, key, {}).update({inner_key: inner_value})
            elif isinstance(value, str) and hasattr(config, key):
                setattr(config, key, value)


class WriteStrategyFactory:
    """Factory class to create write strategy instances."""

    def __init__(self) -> None:
        self._builders: Dict[WriteStrategy, StrategyBuilder] = {}
        self._register_default_builders()

    def _register_default_builders(self) -> None:
        """Register the default strategy builders."""
        self.register_builder(WriteStrategy.DELTA, DeltaStrategyBuilder())

    def register_builder(
        self, strategy_name: WriteStrategy, builder: StrategyBuilder
    ) -> None:
        """
        Register a builder for a specific write strategy.

        Args:
            strategy_name (WriteStrategy): The write strategy.
            builder (StrategyBuilder): The builder instance for the strategy.
        """
        self._builders[strategy_name] = builder

    def get(self, strategy_name: WriteStrategy, **options) -> BaseWriteStrategy:
        """
        Get the appropriate write strategy based on the strategy name.

        Args:
            strategy_name (WriteStrategy): The name of the write strategy.
            **options: Additional configuration options.

        Returns:
            BaseWriteStrategy: An instance of the specified write strategy.

        Raises:
            ValueError: If the strategy is not supported.
        """
        builder = self._builders.get(strategy_name)
        if not builder:
            raise ValueError(f"Unsupported write strategy: {strategy_name}")
        return builder(**options)


class DeltaStrategyBuilder(BaseStrategyBuilder):
    """Builder for Delta write strategy configuration."""

    def __call__(
        self,
        lakehouse_config: LakehouseConfig,
        entity_config: EntityConfig,
        layer_id: Layer,
        **options: Dict[str, Any],
    ) -> DeltaStrategy:
        """
        Build Delta write strategy with configuration.

        Args:
            lakehouse_config (LakehouseConfig): The lakehouse configuration.
            entity_config (EntityConfig): The entity configuration.
            layer_id (Layer): The layer identifier.
            **options: Additional configuration options.

        Returns:
            DeltaStrategy: Configured Delta write strategy instance.
        """
        strategy_config = entity_config.write_strategy
        if not isinstance(strategy_config, DeltaWriteStrategyConfig):
            raise ValueError(
                f"Expected DeltaWriteStrategyConfig, got {type(strategy_config)}"
            )
        strategy_config.qualified_table_name = lakehouse_config.qualified_table_name(
            entity_config.name, layer_id
        )
        strategy_config.comment = entity_config.comment or ""
        strategy_config.columns = entity_config.columns
        strategy_config.primary_keys = entity_config.primary_keys
        strategy_config.clustering_columns = entity_config.clustering_columns
        strategy_config.partition_columns = entity_config.partition_columns
        strategy_config.table_type = (
            "external" if layer_id == Layer.BRONZE else "managed"
        )
        strategy_config.layer_id = layer_id

        self._apply_config_overrides(strategy_config, options)
        return DeltaStrategy(strategy_config)
