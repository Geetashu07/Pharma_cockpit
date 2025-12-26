"""This module contains the ETL class. This class is used to create an end to end
etl process by landing data with the LandData class and executing sql with the 
SQLProcess class.

The ETL configuration table will describe what data needs to be landed, and an etl
plan describing the sql scripts that will be executed. The land and sql_register 
configurtion tables contain the metadata required to orchestrate the respective
land and sql execution processes.

The class is primarily concerned with processing etl configurations into function 
calls and arguments that will orchestrate landing and transforming data. 
Etl configurations contain arguments that would not change between incremental etl 
processes, eg the file path of the archived data set, a user can pass additional 
arguments that can change between  each etl process, eg the period of data being 
landed (dates corresponding to latest increment).
"""

from ETL.CLASS.land_class import LandData
from ETL.CLASS.sql_class import SQLProcess
from ETL.GLOBALS.etl_config import (
    ETL_CONFIG,
    LAND_CONFIG,
    LAND_RENAME_COLUMN_CONFIG,
    SQL_CONFIG,
    dbutils,
    spark,
)
from ETL.HELPER_FUNCTIONS.collect_config_table import collect_configurations


class ETL:
    def __init__(
        self,
        etl_config=ETL_CONFIG,
        land_config=LAND_CONFIG,
        sql_config=SQL_CONFIG,
        land_rename_column_config=LAND_RENAME_COLUMN_CONFIG,
    ):
        """Retrieve land config table and store as pandas dataframe.

        Args:
          etl_config (string): name of etl configuration table.
          land_config (string): name of land configuration table.
          sql_config (string): name of sql configuration table.
        """
        print(f"etl config: {etl_config}")
        print(f"land config: {land_config}")
        print(f"sql config: {sql_config}")
        self.etl_config = collect_configurations(etl_config)
        self.land_config = land_config
        self.sql_config = sql_config
        self.land_rename_column_config = land_rename_column_config

    def get_etl_config(self, etl_key):
        """Creates attribute etl_key_config, a dictionary  of configurations
        corresponding to the key.

        Args:
        etl_key (string): key to etl process.
            Key corresponds to value in the etl_key column of
            the etl configuration table."""

        print(f"Collecting configurations for {etl_key} etl process")
        filter_df = self.etl_config[self.etl_config["etl_key"] == etl_key]

        try:
            self.etl_key_config = filter_df.to_dict("records")[0]
        except IndexError:
            raise Exception(f"Index error. {etl_key} not present in config table.")
        self.process_etl_config()

    def process_etl_config(self):
        """Process etl configurations for function execution."""

        # evaluate list and dictionaries to convert from strings to
        # proper list or dict type
        self.etl_key_config["land_keys"] = eval(self.etl_key_config["land_keys"])
        self.etl_key_config["etl_plan"] = eval(self.etl_key_config["etl_plan"])
        # and rename this one
        self.etl_key_config["sql_dictionary"] = eval(
            self.etl_key_config["sql_dictionary"]
        )

        # delete keys not needed in function call
        if self.etl_key_config["notes"]:
            print("Notes on configurations...")
            print(self.etl_key_config["notes"])
        del self.etl_key_config["notes"]
        del self.etl_key_config["etl_key"]

        print("Processed configurations...")
        print(self.etl_key_config)
        print()

    def land_data(self, p_dict=None):
        """For a given etl key, land data corresponding to the land keys
        and partitions describes by the p_dict.

        See format_filepath.py for details on how filepaths are formatted
        using a p_dict.

        Args:
            p_dict (dict): a dictionary of partitions to land.
                Eg {'p1':'some_tenant', 'p2':'2020', 'p3':'202001'}

        """
        self.land_class = LandData(
            config_table=self.land_config,
            config_landrenamecolumn=self.land_rename_column_config,
        )
        for key in self.etl_key_config["land_keys"]:
            # data_landed=False if not data was landed
            data_landed = self.land_class.land_data(key, p_dict)

            if not data_landed:
                # stop all processes if any data is not landed because downstream etl will fail.
                # could add logging here.
                raise Exception(
                    "No data landed. Subsequent ETL will fail without landed data."
                )
                # dbutils.notebook.exit('NO DATA LANDED.')

    def run_sql(
        self, sql_dictionary=False, root=False, api=False, p_sql_key=None, execute=True
    ):
        """For a given etl key, execute the associated etl plan.
        An etl plan is an ordered list of sql scripts that must be executed.
        Sql scripts are formatted with values in teh sql_dictionary.

        Args:
            sql_dictionary (dict): key, value pairs for sql scripts.
                Used to populate placeholders in sql scripts with values required
                for exeution.
            root (string): root folder to append to sql script file path.
            api (AzureAPI object): an instantiated AzureAPI class.
                See azure_api.py for further details.
            p_sql_key (string): if passed, execute/return sql scripts only for this key.
                If not passed, execute/return sql scripts for all keys present in etl_key.
            execute: bool: if True execute sql scripts.
                If False, return sql scripts.

        Returns:
            str: Concatenated SQL queries separated by semicolons.
        """

        # if sql_dictionary in config and passed merge them
        if sql_dictionary and self.etl_key_config["sql_dictionary"]:
            # default formattings will take precedence over custom formattings
            self.etl_key_config["sql_dictionary"] = {
                **sql_dictionary,
                **self.etl_key_config["sql_dictionary"],
            }
        # if just passed dictionary replace etl config with it
        elif sql_dictionary:
            self.etl_key_config["sql_dictionary"] = sql_dictionary

        if self.etl_key_config["sql_dictionary"]:
            print("Format dictionary for sql scripts...")
            print(self.etl_key_config["sql_dictionary"])
            print()

        self.sql_class = SQLProcess(
            config_table=self.sql_config,
            sql_dictionary=self.etl_key_config["sql_dictionary"],
            root=root,
            api=api,
        )

        sql_queries = []

        if p_sql_key:
            sql_query = self.sql_class.execute_sql(p_sql_key, execute=execute)
            sql_queries.append(sql_query)
        else:
            for sql_key in self.etl_key_config["etl_plan"]:
                sql_query = self.sql_class.execute_sql(sql_key, execute=execute)
                sql_queries.append(sql_query)

        return "\n;".join(sql_queries)
