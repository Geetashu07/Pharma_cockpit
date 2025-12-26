"""This module contains the SQLProcess class. This class is used to call functions that 
execute paramaterised sql queries using a configuration table that contains the 
function calls and input variables required to perform such operations.

The intention is to provide a connection between commonly ran processes and the python
functions that facilitate them such that the python functions are decoupled from any 
configurations. In this respect, the SQLProcess class is the one of the few modules in 
this library that contain hard coding in the form of sql_config dictionary keys that
correspond to the column names of the sql_register configuration table.

For a given sql_key, this class will collect the function call and arguments from the
sql_register config table, combine it with additional args provided by the user and 
compile it into a string representing the function call. The string is then evaluated 
using the eval() function.
"""

from ETL.HELPER_FUNCTIONS.collect_config_table import collect_configurations
from ETL.SQL.sql_functions import scd_sql, simple_sql, transform_to_key_val_sql
from pharmacy.config.env import ENVIRONMENT


class SQLProcess:
    """A class that orchestrates etl processes by collecting, preparing and
    executing sql scripts."""

    def __init__(self, config_table, sql_dictionary=False, root=False, api=False):
        """Retrieve land config table and store as pandas dataframe.
        Set root and api for sourcing sql scripts.
        Set sql_dictionary, used to populate sql script placeholders.

        Args:
            config_table (string): name of sql table.
            sql_dictionary (dict): key, value pairs for sql scripts.
                Used to populate placeholders in sql scripts with values required
                for exeution.
            root (string): root folder to append to sql script file path.
            api (AzureAPI object): an instantiated AzureAPI class.
                See azure_api.py for further details.
        """

        self.sql_config = collect_configurations(config_table)
        self.root = root
        self.api = api
        self.sql_dictionary = sql_dictionary

    def get_sql_config(self, sql_key):
        """Creates attribute sql_key_config, a dictionary of of configurations
        corresponding to the sql_key.

        Args:
            sql_key (string): key to sql process.
                Key corresponds to value in the sql_key column of
                the sql configuration table."""

        filter_df = self.sql_config[self.sql_config["sql_key"] == sql_key]
        print(f"Collecting configs for {sql_key} sql key.")
        try:
            self.sql_key_config = filter_df.to_dict("records")[0]
        except IndexError:
            raise Exception(f"Index error. {sql_key} not present in config table.")

    def process_sql_config(self):
        """Prepare sql configurations for function execution."""

        # evaluate list and dictionaries to convert from strings to
        # proper list or dict type
        self.sql_key_config["sql_options"] = eval(self.sql_key_config["sql_options"])

        # put key, value pairs of options dictionary in main dict
        self.sql_key_config = {
            **self.sql_key_config,
            **self.sql_key_config["sql_options"],
        }

        # move sql_process to own attribute
        self.function_call = self.sql_key_config["sql_process"]

        # add root and sql_dictionary to sql_key_config
        self.sql_key_config["root"] = self.root

        # if sql_dictionary argument present in sql_register table make
        # merge with passed sql_dictionary such that dictionary
        #  values in sql register take precendence.
        if self.sql_key_config.get("sql_dictionary"):
            self.sql_key_config["sql_dictionary"] = {
                **self.sql_dictionary,
                **self.sql_key_config["sql_dictionary"],
            }
        else:
            self.sql_key_config["sql_dictionary"] = self.sql_dictionary

        # delete keys not needed in function call
        del self.sql_key_config["sql_process"]
        del self.sql_key_config["sql_key"]
        del self.sql_key_config["sql_options"]
        del self.sql_key_config["notes"]

        if not self.sql_key_config["sql_file_path"]:
            del self.sql_key_config["sql_file_path"]

    def execute_sql(self, sql_key, execute=True):
        """Execute sql function associated with sql_key.

        Collects configurations relating to sql_key, creates string
        that represents function call and executes it with eval function.

        Args:
            sql_key (string): key to sql process.
                Key corresponds to value in the sql_key column of
                the sql configuration table.
            execute: bool: if True execute sql scripts.
                If False, return sql scripts.

        Returns:
            str: Concatenated SQL query for given sql_key.
        """

        self.get_sql_config(sql_key)
        self.process_sql_config()

        # cannot pass api via dict in eval function because an instantiated
        # API object can not be represented as a string
        execute_f = f"{self.function_call}(api = self.api, execute = execute, **{self.sql_key_config})"
        print("Executing sql process...")

        # replace self.api with API on print statement so command can be
        # copy/pasted for execution when trouble shooting errors.
        print(execute_f)
        print()
        return eval(execute_f)
