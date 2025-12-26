from pathlib import Path

import yaml


class ValidationConfig:
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = (
                Path(__file__).parent.parent / "config" / "validation_rules.yaml"
            )

        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)

        self.yaml_path = Path(__file__).parent.parent / "config" / "config.yaml"
        with open(self.yaml_path, "r") as f:
            self.yaml_config = yaml.safe_load(f)

        # Extract additional configurations from config.yaml
        self.catalog = self.yaml_config["data_catalog"]["catalog_name"]
        self.schema = self.yaml_config["data_catalog"]["schema_name"]
        self.volume = self.yaml_config["data_catalog"]["volume_name"]

    def get_metrics_for_type(self, data_type: str) -> list:
        """Get validation metrics for a given data type."""
        data_type = data_type.lower()
        return self.config["validation_rules"].get(data_type, {}).get("metrics", [])
