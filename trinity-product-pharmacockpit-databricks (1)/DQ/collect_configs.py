"""
This module contains the DQConfigurations class, this class acts as a super
class to all other data quality classes.

The DQConfigurations class collects and prepares configuration tables required
to orchestrate data quality processes (system setup, test orchestration and
results analysis). Afer instantiating the class, configurations tables are
available as pandas dataframes.

To instantiate the class user must supply the filepath or table name
of the the master configuration table (and it's type). Eg:

    DQ = DQConfigurations('sqlscripts/dq/config.txt', 'repo', branch ='dev')

Configuration tables and other generated tables are available after
instantiating the class:

    DQ.master_config: Master configuration table 
    DQ.test_config: A dictionary of test configuration tables
    DQ.report_config: A dictionary of report configuration tables
    DQ.test_coverage: A dictionary of test coverage tables, one for
                      each report table
    DQ.all_tests: A table describing all tests

To integrate new tests into the framework a user is required to alter the
add_test_names_to_configurations() method of the DQConfigurations class
such that it will generate unqiue test names using the test configurations
and a descriptive key word(s) that describes the failure attribute of the
test eg is_null, invalid_value. See readme for more detailings on adding
tests to the framework.

Styling is broadly in line with google's styling guide.
   http://google.github.io/styleguide/pyguide.html


TODO
Make it so filepaths can be accessed relative to master config file path
instead of explicitly stating location of each config file (would make
changing folder of configs less hassle)
"""

import random
import time
from io import StringIO

import IPython
import pandas as pd

spark = IPython.get_ipython().user_ns["spark"]


# imports spark, API and ROOT_DIR


class DQConfigurations:
    """Contains data quality configuration tables.

    Longer description

    Attributes:
        master_config (dataframe): Master configuration table.
            Contains the names, types and location of all other configuration tables.
        test_config (dictionary of datafames): Test configuration tables.
            A configuration table for each unqiue test. Configuration tables contain
            paramaters required to orchestrate the test, an isBlock flag that determines
            if a test is a 'blocker' (if any blocker test fails the DQ column will
            be set to 0 at the end of the test pipeline) and a triage level that
            subclasses use to isolate groups (in reports or views) of failed
            tests for analysis.
        report_config (dictionary of dataframes): Report configuration tables.
            A configuration table for each report, tables describe the columns
            used to carry out a business function eg KPI calculation.
        all_test_names (dataframe): A table describing all tests.
        test_coverage (dictionary of dataframes): Test coverage tables.
            A table for each report that describes the tests either applied to
            or blocking records in the columns listed in the corresponding
            report_config. Null values are converted to empty strings so a user
            can easily see columns with inadequate test coverage.
    """

    def __init__(self, master_config_source, api=False, root_dir=False):
        """Collects configuration tables required to orchestrate data quality tests.

        Args:
            master_config_source (string): A filepath or table name.
            master_source_type (string): Source type of configuration table.
                Valid arguements: 'sql', 'repo' or 'csv'.
                sql: sql table, collected with query on table (config_source = table name).
                repo: api call to Azure Devops repo (config_source = file path from repo root).
                mount: csv file from mounted directory (config_source = file path from mount root).
            branch (string): branch to switch to if using 'repo' as master_source_type.
        """

        print("Collecting all data quality configuration tables...", end="\t")
        self.master_config = collect_configurations(master_config_source, api, root_dir)
        self.test_config = {}
        self.report_config = {}
        self.test_coverage = {}

        for table_type, table, source in zip(
            self.master_config["tableType"],
            self.master_config["table"],
            self.master_config["source"],
        ):
            if table_type.lower() == "test":
                self.test_config[table] = drop_duplicates(
                    collect_configurations(source, api, root_dir)
                )

            if table_type.lower() == "report":
                self.report_config[table] = drop_duplicates(
                    collect_configurations(source, api, root_dir)
                )

        self.add_test_names_to_configurations()
        self.create_all_tests_table()
        self.create_test_coverage_tables()

        print("Done.")

    def add_test_names_to_configurations(self, write_key_triage="duplicate"):
        """Adds test names to each test configuration table.

        Test names are generated using the schema, table, column,
        test details and other test variables. Test names are unique.
        The strings in if statements correspond to the keys for
        configuration tables in the master configuration table.

        To add a new test to the framework add code here that will
        construct the testName column in the test configuration table.

        Paramaters:
            write_key_triage: triage level for write key failures.
                Triage levels are set by users, in this implementation
                we use the term 'dev' to denote developers are responsible
                for fixing these errrors.
        """
        # isNull corresponds to the table name in the master config file
        if "isNull" in self.test_config:
            self.test_config["isNull"]["testName"] = [
                "{}_{}_{}_is_null".format(schema, table, column)
                for schema, table, column in zip(
                    self.test_config["isNull"]["schema"],
                    self.test_config["isNull"]["table"],
                    self.test_config["isNull"]["column"],
                )
            ]

        if "containTests" in self.test_config:
            self.test_config["containTests"]["testName"] = [
                "{}_{}_{}_contains_fail".format(schema, table, column)
                for schema, table, column in zip(
                    self.test_config["containTests"]["schema"],
                    self.test_config["containTests"]["table"],
                    self.test_config["containTests"]["column"],
                )
            ]

        if "dateTests" in self.test_config:
            self.test_config["dateTests"]["testName"] = [
                "{}_{}_{}_is_future".format(schema, table, column)
                for schema, table, column in zip(
                    self.test_config["dateTests"]["schema"],
                    self.test_config["dateTests"]["table"],
                    self.test_config["dateTests"]["column"],
                )
            ]

        if "refTests" in self.test_config:
            self.test_config["refTests"]["testName"] = [
                "{}_{}_{}_to_{}_{}_join_fail".format(
                    schema, table, column, toTable, toColumn
                )
                for schema, table, column, toTable, toColumn in zip(
                    self.test_config["refTests"]["schema"],
                    self.test_config["refTests"]["table"],
                    self.test_config["refTests"]["column"],
                    self.test_config["refTests"]["toTable"],
                    self.test_config["refTests"]["toColumn"],
                )
            ]

        if "uniqueTests" in self.test_config:
            self.test_config["uniqueTests"]["testName"] = [
                "{}_{}_{}_unique_fail".format(schema, table, column)
                for schema, table, column in zip(
                    self.test_config["uniqueTests"]["schema"],
                    self.test_config["uniqueTests"]["table"],
                    self.test_config["uniqueTests"]["column"],
                )
            ]

        if "invalidValues" in self.test_config:
            self.test_config["invalidValues"]["testName"] = [
                "{}_{}_{}_invalid_value".format(schema, table, column)
                for schema, table, column in zip(
                    self.test_config["invalidValues"]["schema"],
                    self.test_config["invalidValues"]["table"],
                    self.test_config["invalidValues"]["column"],
                )
            ]

        if "like_test" in self.test_config:
            self.test_config["like_test"]["testName"] = [
                "{}_{}_{}_not_like_{}".format(schema, table, column, like)
                for schema, table, column, like in zip(
                    self.test_config["like_test"]["schema"],
                    self.test_config["like_test"]["table"],
                    self.test_config["like_test"]["column"],
                    self.test_config["like_test"]["like"],
                )
            ]

        if "length_test" in self.test_config:
            self.test_config["length_test"]["testName"] = [
                "{}_{}_{}_not_length_{}".format(schema, table, column, length)
                for schema, table, column, length in zip(
                    self.test_config["length_test"]["schema"],
                    self.test_config["length_test"]["table"],
                    self.test_config["length_test"]["column"],
                    self.test_config["length_test"]["length"],
                )
            ]

        if "relationship_test" in self.test_config:
            self.test_config["relationship_test"]["testName"] = [
                "{}_{}_{}_not_{}_than_{}".format(
                    schema, table, column, expectedRelationship, compareColumn
                )
                for schema, table, column, expectedRelationship, compareColumn in zip(
                    self.test_config["relationship_test"]["schema"],
                    self.test_config["relationship_test"]["table"],
                    self.test_config["relationship_test"]["column"],
                    self.test_config["relationship_test"]["expectedRelationship"],
                    self.test_config["relationship_test"]["compareColumn"],
                )
            ]

        if "writeKeys" in self.test_config:
            # converts all elements of column to type list (allows framework to support composite primary keys)
            list_column = [
                column.split(";") for column in self.test_config["writeKeys"]["column"]
            ]
            self.test_config["writeKeys"]["column"] = list_column

            self.test_config["writeKeys"]["testName"] = [
                "{}_{}_{}_primary_key_fail".format(schema, table, "%".join(column))
                for schema, table, column in zip(
                    self.test_config["writeKeys"]["schema"],
                    self.test_config["writeKeys"]["table"],
                    self.test_config["writeKeys"]["column"],
                )
            ]

            # all write key tests are active by default (required to orchestrate other tests)
            self.test_config["writeKeys"]["isActive"] = 1
            self.test_config["writeKeys"]["triage"] = write_key_triage

            if "isBlock" not in self.test_config["writeKeys"]:
                self.test_config["writeKeys"]["isBlock"] = 1

    def create_all_tests_table(self):
        """Creates table of all tests."""

        assert len(self.test_config) > 0, "No test configuration tables found."

        table_list = [self.test_config[key] for key in self.test_config]

        if len(table_list) == 1:
            all_tests = table_list[0]
        else:
            all_tests = table_list[0].append(table_list[1:], sort=True)

        # convert list column in writeKeys table to readable format that can be deduplicated
        all_tests["column"] = [
            ", ".join(col) if type(col) == list else col for col in all_tests["column"]
        ]

        self.all_tests = clean_table(all_tests)

    def create_test_coverage_tables(self):
        """Creates a test coverage table for each test report configuration table.

        A test coverage table shows what tests are being applied to the columns
        in a given report configuration file (a csv of schemas, tables and columns).
        The tests returned are a union of exact matches (i.e. all tests applied to
        columns featured in report config) and table matches on tests that have
        isBlock = 1 i.e. tests that are not applied to columns featured in the report
        config, but may impact the availability of data in those columns.

        Where a column featured in a test report config has no data quality tests
        applied to it there is an empty record for the corresponding schema, table
        and column in the test coverage table. This is an intentional feature that
        helps a user identify when there is an inadequate number of tests applied
        to the columns described in a test report.
        """

        for key in self.report_config:
            # test applied to columns named in test report (exact matches)
            df1 = self.report_config[key].join(
                self.all_tests.set_index(["schema", "table", "column"]),
                on=["schema", "table", "column"],
                how="left",
            )

            # tests applied to tables named in test report that result in block
            df2 = self.report_config[key].join(
                self.all_tests[self.all_tests["isBlock"] == 1].set_index(
                    ["schema", "table"]
                ),
                on=["schema", "table"],
                how="inner",
                lsuffix="**",
            )
            df2 = df2.drop(labels="column**", axis=1)

            test_coverage = pd.concat([df1, df2])

            self.test_coverage[key] = clean_table(test_coverage)


# bring this to top of module
def collect_configurations(config_source, api=False, root_dir=False):
    """Collects coniguration asset from source and returns as pandas dataframe.

    Args:
        config_source (string): A filepath or table name.
        source_type (string): Source type of configuration table.
            Valid arguements: 'sql', 'repo' or 'csv'
            sql: sql table, collected with query on table (config_source = table name)
            repo: api call to Azure Devops repo (config_source = file path from repo root)
            mount: csv file from mounted directory (config_source = file path from mount root)
        branch (string): branch to switch to if using 'repo' as master_source_type

    Returns:
        config_table: pandas dataframe
    """

    # assert source_type in ['repo', 'sql', 'mount'], "valid options are: 'sql', 'repo' or 'mount'"

    # if source_type == 'sql':
    #     config_table = spark.sql("SELECT * FROM {}".format(config_source)).toPandas()

    if root_dir:
        file_path = root_dir + config_source
    else:
        file_path = config_source

    if api:
        raw_string = api.retrieve_item("{}".format(file_path))
        string_data = StringIO(raw_string)
        config_table = pd.read_csv(string_data, sep=",")

    else:
        config_table = (
            spark.read.format("csv")
            .options(header="true", inferSchema="true")
            .load("{}".format(file_path))
            .toPandas()
        )

    return config_table


# make these two functions static class methods
def drop_duplicates(dataframe):
    """Case insensitive dataframe deduplication.

    Where possible, casts column to lower case before deduplication.
    If a column name starts with an underscore the column will not be cast to
    lower case. Casting to lower case where possible ensures there are no
    functionally duplicate records in configuration tables.
    """

    for column in dataframe.columns:
        if column[0] == "_":
            continue
        try:
            dataframe[column] = dataframe[column].str.lower()
        except AttributeError:
            pass

    dedup_dataframe = dataframe.drop_duplicates().reset_index(drop=True)

    return dedup_dataframe


def clean_table(dataframe):
    """Cleans test dataframe.

    Reorders columns, drops duplicates, fills None's,
    sorts values and resets index for test dataframes.
    """

    mandatory_columns = [
        "schema",
        "table",
        "column",
        "isBlock",
        "isActive",
        "triage",
        "testName",
    ]
    optional_columns = [
        col for col in dataframe.columns if col not in mandatory_columns
    ]
    dataframe = dataframe[mandatory_columns + optional_columns]
    if "goldFilter" in optional_columns:
        dataframe = dataframe.drop("goldFilter", axis=1)
    dataframe = dataframe.drop_duplicates()
    dataframe = dataframe.fillna("")
    dataframe = dataframe.sort_values(by=["schema", "table", "column", "testName"])
    dataframe = dataframe.reset_index(drop=True)

    return dataframe
