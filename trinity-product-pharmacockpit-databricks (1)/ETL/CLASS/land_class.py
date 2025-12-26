"""This module contains the LandData class. This class is used to call functions that land
data as tempoorary views using a configuration table that contains the function calls 
and input variables required to perform such operations.

The intention is to provide a connection between commonly ran processes and the python
functions that facilitate them such that the python functions are decoupled from any 
configurations. In this respect, the LandData class is the one of the few modules in 
this library that contain hard coding in the form of land_config dictionary keys that
correspond to the column names of the land configuration table.

For a given land_key, this class will collect the function call and arguments from the
land config table, combine it with additional args provided by the user and compile it
into a string representing the function call. The string is then evaluated using the
eval() function.
"""

from ETL.HELPER_FUNCTIONS.collect_config_table import collect_configurations
from ETL.LAND.read_metadata import spark_read_metadata
from ETL.LAND.spark_read import spark_read_delta, spark_read_file
from pharmacy.config.env import ENVIRONMENT


class LandData:
    """A class that orchestrates creating temporary views from archived data."""

    def __init__(self, config_table, config_landrenamecolumn):
        """Retrieve land config table and store as pandas dataframe.

        Args:
          config_table (string): name of sql table.
          config_landrenamecolumn (string): name of sql table.
        """

        # Convert config tables to pandas dataframes
        self.land_config = collect_configurations(config_table)
        self.landrenamecolumn_config = collect_configurations(config_landrenamecolumn)

    def get_land_config(self, land_key):
        """Return land configurations as dictionary.

        Args:
            land_key (string): key to land process.
            Key corresponds to value in the land_key column of
            the land configuration table.
        """

        filter_df = self.land_config[self.land_config["land_key"] == land_key]

        try:
            self.land_key_config = filter_df.to_dict("records")[0]
        except IndexError:
            raise Exception(f"Index error. {land_key} not present in config table.")

    def get_landrenamecolumn_config(self, land_key):
        """Return renaming attributes configuration as dictionary.

        Args:
            land_key (string): key to land process.
            Key corresponds to value in the land_key column of
            the land-rename-columns configuration table.
        """
        filter_df = self.landrenamecolumn_config[
            self.landrenamecolumn_config["land_key"] == land_key
        ]
        if len(filter_df) == 0:
            self.landrenamecolumn_key_config = {}
        else:
            filter_df = filter_df.drop(["land_key"], axis=1)
            self.landrenamecolumn_key_config = filter_df.to_dict("records")

    def process_land_config(self):
        """Prepare land configurations for function execution."""

        # evaluate list and dictionaries to convert from strings to
        # proper list or dict type

        self.land_key_config["options"] = eval(self.land_key_config["options"])
        self.land_key_config["schema"] = eval(self.land_key_config["schema"])

        BRONZE_VOLUME = f"/Volumes/trinity_{ENVIRONMENT}_domain_sales/sales_pharma_cockpit_bronze/ev_trinity_{ENVIRONMENT}_dd_trinity_{ENVIRONMENT}_domain_sales_pharma_cockpit_bronze"

        if self.land_key_config["options"].get("file_structure"):
            self.land_key_config["options"]["file_structure"] = (
                BRONZE_VOLUME + self.land_key_config["options"]["file_structure"]
            )

        if "spark_read_options" in self.land_key_config[
            "options"
        ] and self.land_key_config["options"]["spark_read_options"].get("basePath"):
            self.land_key_config["options"]["spark_read_options"]["basePath"] = (
                BRONZE_VOLUME
                + self.land_key_config["options"]["spark_read_options"]["basePath"]
            )

        # land functions have default arguement False schema or is not
        # needed, if schema is False remove key from dict
        if not self.land_key_config["schema"]:
            del self.land_key_config["schema"]

        # put key, value pairs of options dictionary in main dict
        self.land_key_config = {
            **self.land_key_config,
            **self.land_key_config["options"],
        }

        # move land_process to own attribute
        self.function_call = self.land_key_config["land_process"]

        # delete keys not needed in function call
        del self.land_key_config["land_key"]
        del self.land_key_config["notes"]
        del self.land_key_config["land_process"]
        del self.land_key_config["options"]

    def land_data(self, land_key, p_dict=None):
        """Land data for given land key and parition dictionary.

        Args:
            land_key (string): key to land process.
                Should correspond to a value in the land_key column of
                land configuration table.
            p_dict (dict): partitions to land.
                A dict or list of dicts with key value pairs that correspond
                to partitions of the landed data.
        """

        print(f"Collecting configurations for {land_key} land process")
        self.get_land_config(land_key)
        self.process_land_config()

        # add p_dict to config dict
        self.land_key_config["p_dict"] = p_dict

        if self.function_call == "spark_read_file":
            self.get_landrenamecolumn_config(land_key)
            if self.landrenamecolumn_key_config:
                self.land_key_config[
                    "columns_to_rename"
                ] = self.landrenamecolumn_key_config

        # create string that represents function call with args
        execute = "{}(**{})".format(self.function_call, self.land_key_config)
        print("Landing data...")
        print(execute)
        print()

        # Evaluate function call with args
        # Returns True/False depending on whether data landed.
        data_landed = eval(execute)
        print()
        return data_landed  # False if no data landed
