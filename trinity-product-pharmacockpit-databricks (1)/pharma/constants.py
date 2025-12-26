from enum import Enum

from pyspark.sql.connect import functions as F
from pyspark.sql.connect.session import SparkSession

DATA_DOMAIN = "sales"
spark = SparkSession.builder.getOrCreate()

try:
    from pyspark.dbutils import DBUtils

    dbutils = DBUtils(spark)
except ModuleNotFoundError:
    dbutils = None


class BaseEnum(Enum):
    """Base Enum class with utility methods."""

    @classmethod
    def values(cls):
        """Get a list of all enum values.

        Returns:
            list: List of enum values.
        """
        return [e.value for e in cls]

    @classmethod
    def names(cls):
        """Get a list of all enum names.

        Returns:
            list: List of enum names.
        """
        return [e.name for e in cls]


# Project specific enums
class Datasource(BaseEnum):
    """Enumeration of supported data sources."""

    NEWSPAGE_PH = "newspage_ph"
    CEGEDIM = "cegedim"
    NEWSPAGE_HC = "newspage_hc"
    VEEVA = "veeva"
    UNIVERSAL = "universal"
    GENERIC = "generic"

    @property
    def gold_value(self):
        exceptions = {
            self.NEWSPAGE_PH: "Newspage_PH",
            self.NEWSPAGE_HC: "Newspage_HC",
            self.CEGEDIM: "Cegedim 46 File",
        }
        return exceptions.get(self, self.value.title())


class CountryCode(BaseEnum):
    """Enumeration of country codes."""

    AUSTRALIA = "AU"
    AUSTRIA = "AT"
    BELGIUM = "BE"
    CZECH_REPUBLIC = "CZ"
    FRANCE = "FR"
    GERMANY = "DE"
    GREAT_BRITAIN = "GB"
    GREECE = "GR"
    HUNGARY = "HU"
    ITALY = "IT"
    MEXICO = "MX"
    POLAND = "PL"
    PORTUGAL = "PT"
    ROMANIA = "RO"
    SLOVAKIA = "SK"
    SOUTH_KOREA = "KR"
    SPAIN = "ES"
    SWITZERLAND = "CH"
    UNITED_STATES = "US"


class DataSubDomain(BaseEnum):
    """Enumeration of data subdomains."""

    PHARMA = "pharma"


class Usecase(BaseEnum):
    """Enumeration of use cases."""

    COCKPIT = "cockpit"
    GENERIC = "generic"


# Generic specific enums
class Layer(BaseEnum):
    """Enumeration of data layers."""

    RAW = "raw"
    ARCHIVE = "archive"
    CONFIG = "config"
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"

    @classmethod
    def medallion_layers(cls):
        """Get a list of medallion layer values.

        Returns:
            list: List of medallion layer values.
        """
        return [cls.CONFIG, cls.BRONZE, cls.SILVER, cls.GOLD]

    def previous_layer(self):
        """Returns the previous data layer.

        This method determines the preceding layer for the current Layer enum member.
        If the current layer is the lowest (RAW), a ValueError is raised.

            ValueError: If the current layer does not have a previous layer.

            Layer: The previous Layer.
        """
        if self == Layer.BRONZE:
            return Layer.RAW
        if self == Layer.SILVER:
            return Layer.BRONZE
        if self == Layer.GOLD:
            return Layer.SILVER
        if self == Layer.CONFIG:
            return Layer.CONFIG
        else:
            raise ValueError(f"Layer {self.value} does not have a previous layer.")

    def next_layer(self):
        """Returns the next data layer.

        This method determines the subsequent layer for the current Layer enum member.
        If the current layer is the highest (GOLD), a ValueError is raised.

            ValueError: If the current layer does not have a next layer.

            Layer: The next Layer.
        """
        if self == Layer.RAW:
            return Layer.BRONZE
        if self == Layer.BRONZE:
            return Layer.SILVER
        if self == Layer.SILVER:
            return Layer.GOLD
        else:
            raise ValueError(f"Layer {self.value} does not have a next layer.")


class ExtractionMode(BaseEnum):
    """Enumeration of extraction modes."""

    INCREMENTAL = "incremental"
    FULL = "full"
    BACKFILL = "backfill"


class RefreshMode(BaseEnum):
    """Enumeration of refresh modes."""

    INCREMENTAL = "incremental"
    FULL = "full"


class ReadStrategy(BaseEnum):
    """Enumeration of read strategies."""

    AUTOLOADER = "autoloader"
    DATAFRAME_READER = "dataframe_reader"
    DELTA = "delta"


class WriteStrategy(BaseEnum):
    """Enumeration of write strategies."""

    DELTA = "delta"


class WriteStrategyMode(BaseEnum):
    """Enumeration of write strategy modes."""

    MERGE = "merge"
    APPEND = "append"
    OVERWRITE = "overwrite"
    PARTITION_OVERWRITE = "partition_overwrite"
    REPLACE_WHERE = "replace_where"


class DedupStrategy(BaseEnum):
    """Enumeration of deduplication strategies."""

    PRIMARY = "primary"


class AuditColumn(BaseEnum):
    """Enumeration of audit columns."""

    TRINITY_CREATED_AT = "trinity_created_at"
    TRINITY_UPDATED_AT = "trinity_updated_at"
    TRINITY_RAW_FILE_PATH = "trinity_raw_file_path"
    # TRINITY_EXTRACTION_DATE = "extraction_date"
    # TRINITY_EXTRACTION_MODE = "extraction_mode"
    TRINITY_RAW_FILE_NAME = "trinity_raw_file_name"

    @classmethod
    def get_columns(cls, layer_id: Layer):
        """Get the relevant audit columns for a given layer.

        Args:
            layer_id (str): The layer identifier.

        Returns:
            list: List of audit column names.
        """
        if layer_id == Layer.BRONZE:
            return cls.names()
        else:
            return [cls.TRINITY_CREATED_AT.name, cls.TRINITY_UPDATED_AT.name]

    def column_expression(self):
        """Get the Spark SQL expression for the audit column.

        Returns:
            pyspark.sql.Column: The column expression.
        """
        exprs = {
            self.TRINITY_CREATED_AT: F.current_timestamp(),
            self.TRINITY_UPDATED_AT: F.current_timestamp(),
            self.TRINITY_RAW_FILE_PATH: F.col("_metadata.file_path"),
            # self.TRINITY_EXTRACTION_DATE: F.col(self.value),
            # self.TRINITY_EXTRACTION_MODE: F.col(self.value),
            self.TRINITY_RAW_FILE_NAME: F.col("_metadata.file_name"),
        }
        return exprs[self]
