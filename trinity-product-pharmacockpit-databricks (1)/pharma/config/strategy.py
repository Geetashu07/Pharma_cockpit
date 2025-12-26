from dataclasses import dataclass, field, fields
from datetime import datetime
from typing import Any, Dict, List, Optional

from pharma.config.column import ColumnConfig
from pharma.constants import (
    DedupStrategy,
    Layer,
    ReadStrategy,
    WriteStrategy,
    WriteStrategyMode,
)


class StrategyConfigStringRepMixin:
    def __str__(self) -> str:
        """String representation of the read strategy configuration."""

        def make_lines_of_dict(dict_config, lines, spaces=2):
            for key, value in dict_config.items():
                if type(value) is dict:
                    lines.append(f"{' ' * spaces}{key}:")
                    return make_lines_of_dict(value, lines, spaces=spaces + 2)
                else:
                    lines.append(f"{' ' * spaces}{key}: {value}")

        # Dynamically loop through attributes to create a string representation
        lines = []
        for f in fields(self):
            config_value = getattr(self, f.name)
            if type(config_value) is dict:
                lines.append(f"{f.name}:")
                make_lines_of_dict(config_value, lines)
            else:
                value = config_value
                lines.append(f"{f.name}: {value}")

        return "\n".join(lines)


@dataclass
class BaseDedupStrategyConfig(StrategyConfigStringRepMixin):
    """Base class for read strategy configuration."""

    name: DedupStrategy

    def __post_init__(self):
        if isinstance(self.name, str):
            self.name = DedupStrategy(self.name)


@dataclass
class PrimaryDedupStrategyConfig(BaseDedupStrategyConfig):
    """Configuration for Autoloader read strategy."""

    # To be set in yaml config
    name: DedupStrategy = DedupStrategy.PRIMARY
    order: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        return super().__str__()

    def __post_init__(self):
        super().__post_init__()


@dataclass
class BaseReadStrategyConfig(StrategyConfigStringRepMixin):
    """Base class for read strategy configuration."""

    name: ReadStrategy

    def __post_init__(self):
        if isinstance(self.name, str):
            self.name = ReadStrategy(self.name)


@dataclass
class AutoloaderReadStrategyConfig(BaseReadStrategyConfig):
    """Configuration for Autoloader read strategy."""

    # To be set in yaml config
    name: ReadStrategy = ReadStrategy.AUTOLOADER
    autoloader_options: Dict[str, str] = field(default_factory=dict)
    file_format_options: Dict[str, str] = field(default_factory=dict)
    write_options: Dict[str, str] = field(default_factory=dict)

    # Updated by framework during runtime
    path: str = ""
    staging_path: str = ""
    staging_format: str = "delta"
    reset_checkpoint: bool = False

    def __str__(self) -> str:
        return super().__str__()

    def __post_init__(self):
        super().__post_init__()


@dataclass
class DeltaReadStrategyConfig(BaseReadStrategyConfig):
    """Configuration for Delta read strategy."""

    # To be set in yaml config
    name: ReadStrategy = ReadStrategy.DELTA

    # Updated by framework during runtime
    qualified_table_name: str = ""
    incremental_start_time: Optional[datetime] = None
    incremental_end_time: Optional[datetime] = None

    def __str__(self) -> str:
        return super().__str__()

    def __post_init__(self):
        super().__post_init__()


@dataclass
class DataFrameReaderStrategyConfig(BaseReadStrategyConfig):
    """Configuration for DataFrame reader strategy."""

    # To be set in yaml config
    name: ReadStrategy = ReadStrategy.DATAFRAME_READER
    format: str = "parquet"
    file_format_options: Dict[str, str] = field(default_factory=dict)

    # Updated by framework during runtime
    path: str = ""
    schema: Optional[str] = None

    # Pass this via client notebooks
    partition_filters: Dict[str, List[str]] = field(default_factory=dict)

    def __str__(self) -> str:
        return super().__str__()

    def __post_init__(self):
        super().__post_init__()


@dataclass
class BaseWriteStrategyConfig(StrategyConfigStringRepMixin):
    """Base class for read strategy configuration."""

    name: WriteStrategy
    mode: WriteStrategyMode

    def __post_init__(self):
        if isinstance(self.name, str):
            self.name = WriteStrategy(self.name)
        if isinstance(self.mode, str):
            self.mode = WriteStrategyMode(self.mode)


@dataclass
class DeltaWriteStrategyConfig(BaseWriteStrategyConfig):
    """Configuration for Delta write strategy."""

    # To be set in yaml config
    name: WriteStrategy = WriteStrategy.DELTA
    mode: WriteStrategyMode = WriteStrategyMode.MERGE
    table_type: str = "managed"
    options: Dict[str, Any] = field(default_factory=dict)

    # Updated by framework during runtime
    qualified_table_name: str = ""
    comment: str = ""
    columns: List[ColumnConfig] = field(default_factory=list)
    primary_keys: List[str] = field(default_factory=list)
    clustering_columns: List[str] = field(default_factory=list)
    partition_columns: List[str] = field(default_factory=list)
    layer_id: Layer = Layer.BRONZE

    def __str__(self) -> str:
        return super().__str__()

    def __post_init__(self):
        super().__post_init__()


class StrategyFactory:
    """Factory for creating read/write strategy instances."""

    READ_STRATEGY_MAP = {
        ReadStrategy.AUTOLOADER: AutoloaderReadStrategyConfig,
        ReadStrategy.DELTA: DeltaReadStrategyConfig,
        ReadStrategy.DATAFRAME_READER: DataFrameReaderStrategyConfig,
    }

    WRITE_STRATEGY_MAP = {WriteStrategy.DELTA: DeltaWriteStrategyConfig}

    DEDUP_STRATEGY_MAP = {DedupStrategy.PRIMARY: PrimaryDedupStrategyConfig}

    @classmethod
    def create_read_strategy(cls, config: Dict) -> BaseReadStrategyConfig:
        """Create appropriate read strategy instance from config."""
        strategy_name = config.get("name", ReadStrategy.DELTA.value)
        strategy_class = cls.READ_STRATEGY_MAP.get(ReadStrategy(strategy_name))
        if not strategy_class:
            raise ValueError(f"Unknown read strategy: {strategy_name}")
        return strategy_class(**config)

    @classmethod
    def create_write_strategy(cls, config: Dict) -> BaseWriteStrategyConfig:
        """Create appropriate write strategy instance from config."""
        strategy_name = config.get("name", WriteStrategy.DELTA.value)
        strategy_class = cls.WRITE_STRATEGY_MAP.get(WriteStrategy(strategy_name))
        if not strategy_class:
            raise ValueError(f"Unknown write strategy: {strategy_name}")
        return strategy_class(**config)

    @classmethod
    def create_dedup_strategy(cls, config: Dict) -> BaseDedupStrategyConfig:
        """Create appropriate dedup strategy instance from config."""
        strategy_name = config.get("name", DedupStrategy.PRIMARY.value)
        strategy_class = cls.DEDUP_STRATEGY_MAP.get(DedupStrategy(strategy_name))
        if not strategy_class:
            raise ValueError(f"Unknown dedup strategy: {strategy_name}")
        return strategy_class(**config)
