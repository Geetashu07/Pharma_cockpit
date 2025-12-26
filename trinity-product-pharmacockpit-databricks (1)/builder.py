from __future__ import annotations

import argparse
import logging
import platform
import shutil
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class Environment(Enum):
    """Environment configuration for deployment."""

    DEV = "DEV"
    PROD = "PROD"


class StorageContainer(Enum):
    """Azure Storage Container configuration."""

    DEV = "adlstrinitydevpcdatast-config@satrinitydevpcdatast01"
    PROD = ""

    @property
    def storage_account(self) -> str:
        return self.value.split("@")[1]

    @property
    def container(self) -> str:
        return self.value.split("@")[0]

    def get_uri(self) -> str:
        return f"https://{self.storage_account}.blob.core.windows.net/{self.container}"

    def get_path(self, *parts: str) -> str:
        paths = [part.strip("/") for part in parts]
        return "/".join([self.get_uri(), *paths])


class Subscription(Enum):
    """Azure Subscription configuration."""

    DEV = "1c8e6f54-0377-489d-bf28-4fd0060fe722"
    PROD = ""


@dataclass
class BuildConfig:
    """Configuration for the build process."""

    env: Environment
    data_sub_domain: str
    datasource_id: Optional[str]
    usecase_id: Optional[str]
    builds_path: Path = Path("builds")

    @property
    def is_generic_run(self) -> bool:
        return self.data_sub_domain == "generic"

    @property
    def adls_config_folder(self) -> str:
        if self.is_generic_run:
            return "sales_pharma_config"

        if self.datasource_id:
            return f"sales_{self.data_sub_domain}_{self.datasource_id}_config"
        if self.usecase_id:
            return f"sales_{self.data_sub_domain}_{self.usecase_id}_config"
        return f"sales_{self.data_sub_domain}_config"

    @property
    def generic_config_path(self) -> Path:
        return Path("generic/pharma/config")

    @property
    def datasource_files_path(self) -> Path:
        return Path(f"datasources/{self.data_sub_domain}/{self.datasource_id}/config")

    @property
    def usecase_files_path(self) -> Path:
        if self.usecase_id:
            return Path(f"usecases/{self.data_sub_domain}/{self.usecase_id}/config")
        return Path(f"usecases/{self.data_sub_domain}/config")


class ConfigBuilder:
    """Handles the building and deployment of configuration files."""

    def __init__(self, config: BuildConfig):
        self.config = config
        self._validate_config()

    def _validate_config(self) -> None:
        """Validate the build configuration."""
        if self.config.usecase_id and self.config.datasource_id:
            raise ValueError(
                "Keyword arguments --datasource-id and --usecase-id cannot be used together"
            )

    def _clean_builds_directory(self) -> None:
        """Clean the builds directory if it exists."""
        if self.config.builds_path.exists():
            logger.info(
                "Found builds directory in current path. Deleting existing builds directory"
            )
            shutil.rmtree(self.config.builds_path)

        logger.info("Creating a new builds directory")
        self.config.builds_path.mkdir()

    def _create_config_directory(self) -> None:
        """Create the configuration directory for the build."""
        config_dir = self.config.builds_path / self.config.adls_config_folder
        logger.info(
            f"Creating a {self.config.adls_config_folder} folder under {self.config.builds_path}"
        )
        config_dir.mkdir()

    def _copy_directory_contents(self, source: Path, destination: Path) -> None:
        """Copy directory contents while ignoring Python files."""
        if not source.exists():
            return

        shutil.copytree(
            source,
            destination,
            ignore=lambda _, names: [name for name in names if name.endswith(".py")],
            dirs_exist_ok=True,
        )

    def build(self) -> None:
        """Build the configuration files."""
        self._clean_builds_directory()

        if not self.config.is_generic_run:
            self._create_config_directory()
            config_dir = self.config.builds_path / self.config.adls_config_folder

            # Copy datasource configs
            if self.config.datasource_id:
                self._copy_directory_contents(
                    self.config.datasource_files_path, config_dir
                )

            # Copy usecase configs
            self._copy_directory_contents(self.config.usecase_files_path, config_dir)

            logger.info(
                f"All files for {self.config.env.value} were staged successfully"
            )
            self._generate_deploy_script()
        else:
            self._create_config_directory()
            config_dir = self.config.builds_path / self.config.adls_config_folder
            # Copy generic config files
            self._copy_directory_contents(self.config.generic_config_path, config_dir)
            logger.info(f"Generic config files copied successfully")
            self._generate_deploy_script()

    def _generate_deploy_script(self) -> None:
        """Generate the deployment script."""
        logger.info("Generating deploy script")
        operating_system = platform.system()
        script_name = "deploy.ps1" if operating_system == "Windows" else "deploy.sh"

        # Get the first directory in builds_path
        directory_path = next(self.config.builds_path.iterdir())
        destination_path = self.config.adls_config_folder

        command_lines = [
            "# Copy directory to adls",
            f"az account set --subscription {Subscription[self.config.env.name].value}",
            f"""az storage blob upload-batch \\
  --destination {StorageContainer[self.config.env.name].container} \\
  --account-name {StorageContainer[self.config.env.name].storage_account} \\
  --source "{directory_path}" \\
  --destination-path "{destination_path}" \\
  --overwrite \\
  --auth-mode login""",
        ]

        script_path = self.config.builds_path / script_name
        script_path.write_text("\n".join(command_lines) + "\n")


def parse_arguments(args: Sequence[str]) -> Dict[str, Any]:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Prepare config files for supplied environment"
    )
    parser.add_argument(
        "env",
        type=str,
        choices=["dev", "prod"],
        help="Environment name",
    )
    parser.add_argument(
        "data_sub_domain",
        type=str,
        choices=["generic", "pharma"],
        default="generic",
        help="DataSubDomain to build artefacts for",
    )
    parser.add_argument(
        "--datasource-id",
        type=str,
        choices=["newspage_ph", "newspage_hc", "cegedim", "veeva", "universal"],
        required=False,
        help="Datasource to build artefacts for",
    )
    parser.add_argument(
        "--usecase-id",
        type=str,
        choices=["cockpit"],
        required=False,
        help="Usecase to build artefacts for",
    )

    return vars(parser.parse_args(args))


def main() -> None:
    """Main entry point for the script."""
    args = parse_arguments(sys.argv[1:])
    config = BuildConfig(
        env=Environment[args["env"].upper()],
        data_sub_domain=args["data_sub_domain"],
        datasource_id=args.get("datasource_id"),
        usecase_id=args.get("usecase_id"),
    )

    builder = ConfigBuilder(config)
    builder.build()


if __name__ == "__main__":
    main()
