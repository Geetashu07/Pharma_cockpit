from dataclasses import dataclass
from typing import Dict, List, Optional, Union

from pyspark.sql.connect import functions as F


@dataclass(frozen=True)
class ColumnConfig:
    """Configuration for a column in an entity."""

    name: str
    source_name: Optional[Union[str, List[str]]] = None
    data_type: str = "string"
    column_expression: Optional[str] = None
    update_expression: Optional[str] = None
    default_value: Optional[str] = None
    default_value_type: str = "literal"
    constraints: Optional[Dict] = None
    comment: Optional[str] = None
    skip_selection: bool = False

    def __post_init__(self):
        """Validate and set defaults after initialization."""
        # Use object.__setattr__ since the class is frozen
        if not self.source_name:
            object.__setattr__(self, "source_name", self.name)

        # Create a column expression if default value is provided
        if self.default_value is not None:
            if self.default_value_type == "literal":
                object.__setattr__(self, "default_value", F.lit(self.default_value))
            else:
                object.__setattr__(self, "default_value", F.expr(self.default_value))

        if self.column_expression:
            object.__setattr__(
                self, "column_expression", F.expr(self.column_expression)
            )
