"""
This module contains the TestDQ class which can perform data quality tests.

TestDQ is a subclass to the DQConfigurations class that uses the
configuration tables to compile and execute a pipeline of spark SQL queries
that perform data quality tests. The tests are carried out as an
ETL process where source and target are the same table.

The TestDQ class is instantiated in the same way as the DQConfigurations class.
After instanatiation a user can fit a table (filter the configuration tables
for relevant tests), construct the query pipeline and execute it.

    Typical usage example:

    DQ = TestDQ('DataQuality/config.csv', 'repo', branch ='dev')
    DQ.fit_table('dbo', 'table', where=["country = 'UK'"])
    DQ.fit_all_tests()
    DQ.run_tests()

The where is an optional paramater that allows tests to be applied to a
selection of data. If the where clause corresponds to a partition in the table
(for example data may be partitioned by country), operations will act on that
partition alone. This allows the user to test multiple segments of the table
seperately and concurrently or have other segments of the table exposed to
different ETL processes at the same time. When providing a where clause unique
tests (that require the entire table) are bypassed.

Tests are broadly split into three categories:

Preliminary tests:
    Tests if the primary keys provided in the writeKey configuration table are
    unique and not null for the selection of data being tested. Where the
    value is not unqiue or null the record fails the primary key test and DQ
    will evaluate to 0. The reason for this is that null or non unique primary
    keys prevent other tests being applied to the record because their
    results cannot be merged into table (can't insert on nulls due to null
    comparison behaviour, non unique values raise a merge error).

Record tests:
    Record tests are ones that can be expressed as case statement on a single
    record, they evaluate the record against a condition set by the user.
    These tests are all conducted in a single pass of the data and merged in
    the same query, we can also think of them as batch tests.
    Case statements are created by methods in the class, there is a method for
    each record test. Case statements are compiled into queries with the
    fit_record_tests method. To integrate a new record test into the framework
    a method that generates case statements using inputs from a configuration
    table and a call to that method in the record_test_method must be added.

Isolated tests:
    Isolated tests are run in sequence and isolated because of the demands they
    make on data comparison or memory use. Examples of isolated tests are
    unique tests and referential test. Unique tests are isolated because they
    require all records to be considered, referential tests are isolated
    because they must be run seperately to reduce the risk of a memory error.
    To integrate a new isolated test a user must write a method for the test and
    incorporate the method in the fit_all_tests function.

A user can choose to only recalculate the DQ column after changing blocking
configurations by making the same function calls in the usage example above but
replacing DQ.fit_all_tests() with DQ.fit_dq().

Where a function has a test_key variable the test_key refers to the name
of the configuration tables given in the master configuration table.
Functions have to be linked to configuration tables, this is an attempt
to consolidate the hard coded aspects of this library to a few sections
of code.

TODO
Logging
Add prints
Reconsider names of record tests
Remove comments about unique test edits
"""

from DQ.collect_configs import *
from pharmacy.config.config import Catalog

# import pandas as pd
# from rb.etl import * #contains configs to api call


class TestDQ(DQConfigurations):
    """Compiles and executes data quality tests.

    TestDQ is a subclass to the DQConfigurations class, it uses
    configuration tables to compile and execute a pipeline of spark SQL queries
    that perform data quality tests. The tests are carried out as an
    ETL process where source and target are the same table.

    The TestDQ class is instantiated in the same way as the DQConfigurations class.
    After instanatiation a user can fit a table (filter the configuration tables
    for relevant tests), construct the query pipeline and execute it.

    Typical usage example:

    DQ = TestDQ('DataQuality/config.csv', 'repo', branch ='dev')
    DQ.fit_table('dbo', 'table', where=["country = 'UK'"])
    DQ.fit_all_tests()
    DQ.run_tests()

    Attributes:
        table_name (string): table to test.
            Provided by user during fit_table call, cast to lowercase.
        schema_name (string) = schema of table.
            Provided by user during fit_table call, cast to lowercase.
        fitted_test_config (dictionary of datafames): Test configuration tables.
            Test configuration tables filtered for tests applied to fitted
            table.
        blockers (list of strings): Tests that block records.
            A list of test names, the presence of any of these test names in
            records in the DQR column (each record a list of failed test
            results) will result in the the corresponding record in the DQ
            column evalauting to 0 (bad data).
        write_key (string): The primary key column of the fitted table.
            Sourced from writeKeys configuration table.
        where_statement (string): Where statement for sql queries.
            A where clause that is generated from the list of conditions provided
            as the optional where arguement in the fit table function.
        merge_statement (string): Merge statement for sql queries.
            A merge condition that is generated from the list of conditions provided
            as the optional where arguement in the fit table function.
        test_pipeline (list of strings): SQL queries that carry out tests.
        record_tests (list of string): Record test queries.
            A list of case statements that perform record tests, they are
            compiled into a query in the fit_all_record_tests method.
        record_test_names (list of stings): Record test names.
            A list or record test names used in fit_all_record_tests method.
    """

    def __init__(self, master_config_source, master_source_type, branch=False):
        """Collects configuration tables required to orchestrate data quality
        tests.

        Args:
            master_config_source (string): A filepath or table name.
            master_source_type (string): Source type of configuration table.
                Valid arguements: 'sql', 'repo' or 'csv'.
                sql: sql table, collected with query on table (config_source = table name).
                repo: api call to Azure Devops repo (config_source = file path from repo root).
                mount: csv file from mounted directory (config_source = file path from mount root).
            branch (string): branch to switch to if using 'repo' as master_source_type.
        """

        # add a settings file that will instantiate this with default variables
        DQConfigurations.__init__(
            self, master_config_source, master_source_type, branch
        )

        self.table_name = None
        self.schema_name = None
        self.catalog_name = Catalog.sales_catalog.name
        self.fitted_test_config = {}
        self.blockers = None
        self.write_key = None
        self.where_statement = None
        self.merge_statement = None
        self.test_pipeline = None
        self.record_tests = None
        self.record_test_names = None

    def fit_table(self, schema_name, table_name):
        """Creates filtered configuration tables from DQConfigurations attributes.

        Create additional attributes required to orchestrate tests.
        """

        self.schema_name = schema_name.lower()
        self.table_name = table_name.lower()
        self.blockers = []
        self.record_tests = []
        self.record_test_names = []
        self.test_pipeline = []
        self.where_statement = ""
        self.merge_statement = ""

        for key in self.test_config:
            self.get_fitted_test_config(key)
            self.get_blockers(key)

        # collect primary key from writeKey config table
        write_key = list(self.fitted_test_config["writeKeys"]["column"])
        assert (
            len(write_key) == 1
        ), """Multiple write keys provided, review configurations"""
        self.write_key = write_key[0]

    def get_blockers(self, key):
        """Adds blockers to the blockers attribute. Executed for each test table."""

        self.blockers += list(
            self.fitted_test_config[key][self.fitted_test_config[key]["isBlock"] == 1][
                "testName"
            ]
        )

    def get_fitted_test_config(self, key):
        """Creates test configuration tables for tests corresponding to
        schema_name.table_name
        """

        self.fitted_test_config[key] = self.test_config[key][
            (self.test_config[key]["table"] == self.table_name)
            & (self.test_config[key]["schema"] == self.schema_name)
            & (self.test_config)[key]["isActive"]
            == 1
        ]

    def fit_all_tests(self, where=False, clear_dq=False):
        """Populates test_pipeline with sql queries that orchestrate data
        quality tests.

        Unique tests are only applied if where is False.

        Args:
            where (list of strings): Where clauses to subset data.
            Where statements must be a list of strings, each string must start
            with a column name and no white space.
            Example:

                ["Country = 'UK'",
                 "ETLDate >=  DATE_ADD(CURRENT_TIMESTAMP(), -7)]
            clear_dq (bool): If true, clears existing DQ results before tests.
            Sets the value of test records DQ and DQR columns to null before
            executing tests.

            This configuration could be used to test data in a single partition
            that was ingested in the last week.
        """

        # change where statements if where clause list provided
        if where:
            self.reconstruct_where_statement(where)
        self.reconstruct_merge_statement(where)

        # test write key for uniqueness (within where clause) and nulls
        # a record that fails preliminary tests can't be exposed to more tests
        write_key_test_name = list(self.fitted_test_config["writeKeys"]["testName"])[0]
        write_key_test_name = write_key_test_name.replace(".", "_")
        self.fit_prelimnary_tests(test_name=write_key_test_name, clear_dq=clear_dq)

        # add additional where clause that prevents merge errors from occouring
        if where:
            safe_where = where + ["DQR != ARRAY('{0}')".format(write_key_test_name)]
        else:
            safe_where = ["DQR != ARRAY('{0}')".format(write_key_test_name)]

        self.reconstruct_where_statement(safe_where)

        self.fit_record_tests()

        self.fit_ref_tests("refTests")  # refTests: hard coded test key

        # USE WHOLE DATA SET TO DETERMINE UNIQUENESS OF SUBSET OF DATA
        # ONLY WRITE RESULTS FOR SUBSET
        # cannot test for uniqueness on subset of data
        # if where:
        #     print("Where clause provided, skipping unique tests.")
        # else:
        self.fit_unique_tests("uniqueTests")  # uniqueTests: hard coded test key

        self.fit_dq()

    def reconstruct_where_statement(self, where):
        """Parses where clauses into where statemet to be added to queries in test pipeline."""

        where_clauses = ["{}.{}".format(self.table_name, clause) for clause in where]
        where_statement = " WHERE " + " AND ".join(where_clauses)
        self.where_statement = where_statement

    def reconstruct_merge_statement(self, where):
        """Parses where clauses into merge statemet to be added to queries in test pipeline."""

        key_merge = ["{0} = SRC.{0}".format(write_key) for write_key in self.write_key]

        if where:
            merge_clauses = ["TGT.{}".format(clause) for clause in (key_merge + where)]
        else:
            merge_clauses = ["TGT.{}".format(clause) for clause in (key_merge)]

        merge_statement = "ON " + " AND ".join(merge_clauses)
        self.merge_statement = merge_statement

    def run_tests(self, print_query=True):
        """Executes test pipeline."""
        # add logging functionality
        print(
            "Executing query pipeline ({} queries in pipeline)...".format(
                len(self.test_pipeline)
            )
        )
        for index in range(len(self.test_pipeline)):
            if print_query:
                print("Query {}...".format(index + 1))
                print(self.test_pipeline[index])
            spark.sql(self.test_pipeline[index])
        print("Done.")

    def fit_prelimnary_tests(self, test_name, clear_dq=False):
        """Prelimnary tests prepare the DQR columns for testing.
        Establishes non unique write keys, these will not be exposed to any other tests
        because merging results in requires a unique merge option in source table.
        Sets DQR to empty array where it is null to prevent null comparisons in where clause
        assocaited with skipping records from non unique write keys.
        """

        # alter where statement so it can be added to existing where clause
        and_where_statement = self.where_statement.replace(" WHERE ", " AND ")

        # empties dq, dqr columns of existing values
        if clear_dq:
            self.clear_dq()

        # where DQR is null set to empty array to avoid null comparison
        resolve_dqr_nulls = """
        UPDATE {catalog_name}.{schema_name}.{table_name}
        SET DQR = ARRAY() 
        WHERE DQR IS NULL {and_where}
        """.format(
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            and_where=and_where_statement,
        )

        # where primary key is null auto fail test and block record
        test_nulls = """
        UPDATE {catalog_name}.{schema_name}.{table_name}
        SET DQR = ARRAY('{test_name}'), DQ=0  
        WHERE CONCAT({write_key}) IS NULL {and_where}
        """.format(
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            test_name=test_name,
            write_key=", ".join(self.write_key),
            and_where=and_where_statement,
        )

        # where primary key is not unique in data selection fail test and block
        # record
        test_unique = """
        CREATE OR REPLACE TEMP VIEW primary_key_test AS 
        SELECT DISTINCT(*) 
        FROM (
            SELECT 
            {write_key}, 
            CASE WHEN cnt>1 THEN ARRAY('{test_name}') ELSE ARRAY_REMOVE(DQR, '{test_name}') END AS newDQR,
            CASE WHEN cnt>1 THEN 0 ELSE DQ END AS newDQ
            FROM (
                SELECT 
                {write_key}, 
                COUNT({write_key}) OVER (PARTITION BY {write_key}) AS cnt,
                DQ, 
                DQR
                FROM {catalog_name}.{schema_name}.{table_name}
                {where}
                )
            )       
            """.format(
            write_key=", ".join(self.write_key),
            table_name=self.table_name,
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            test_name=test_name,
            where=self.where_statement,
        )

        merge_unique_results = """
        MERGE INTO {catalog_name}.{schema_name}.{table_name} AS TGT
        USING primary_key_test AS SRC
        {merge_conditions}
        WHEN MATCHED THEN UPDATE SET
        TGT.DQR = SRC.newDQR, TGT.DQ = SRC.newDQ
        """.format(
            write_key=self.write_key,
            table_name=self.table_name,
            schema_name=self.schema_name,
            catalog_name=self.catalog_name,
            merge_conditions=self.merge_statement,
        )

        self.test_pipeline += [
            resolve_dqr_nulls,
            test_nulls,
            test_unique,
            merge_unique_results,
        ]

    def fit_record_tests(self):
        """
        Record tests are ones that can be expressed with a single case statement that evaluates an indivdiual record/row and whose result is independant of any other record/row, by grouping
        these test together we can run all tests with a single pass of the data.
        The hard-coded tests eg isNull(), establish the test result with a case statement, returning the test name (column_testName naming convention) if the test fails or NULL if it passes.
        Each hard coded test corresponds to a configuration table.
        fitRecordTests converts tests into sequence of queries and places them in an ordered list for execution.
        """

        # Get test statements for each record test.
        # Test keys correspond to the table names in the master config file.
        if "isNull" in self.fitted_test_config:
            self.isNull("isNull")
        if "containTests" in self.fitted_test_config:
            self.containTests("containTests")
        if "isFuture" in self.fitted_test_config:
            self.isFuture("isFuture")
        if "invalidValues" in self.fitted_test_config:
            self.invalidValues("invalidValues")
        if "like_test" in self.fitted_test_config:
            self.like_test("like_test")
        if "length_test" in self.fitted_test_config:
            self.length_test("length_test")
        if "relationship_test" in self.fitted_test_config:
            self.relationship_test("relationship_test")

        if len(self.record_test_names) == 0:
            return

        test_names = "('" + "', '".join(self.record_test_names) + "')"
        test_statements = ", \n".join(self.record_tests)

        # creates query that combines all record tests to get results in single temp view
        stage_query = """
        CREATE OR REPLACE TEMPORARY VIEW batchResults AS
        SELECT 
        {write_key}, 
        {test_statements},
        DQR
        FROM {catalog_name}.{schema_name}.{table_name} 
        {where}
        """.format(
            write_key=", ".join(self.write_key),
            test_statements=test_statements,
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            where=self.where_statement,
        )

        # create new DQR column (from new test results and existing DQR column)
        transform_query = """
        CREATE OR REPLACE TEMPORARY VIEW batchResultsTransform AS
        SELECT 
        {write_key}, 
        ARRAY_UNION(ARRAY_EXCEPT(DQR, ARRAY{test_names}), ARRAY_EXCEPT(ARRAY{test_columns}, ARRAY(NULL))) AS DQR
        FROM batchResults
        """.format(
            write_key=", ".join(self.write_key),
            test_names=test_names,
            test_columns=test_names.replace("'", "`"),
        )

        # merge results into target table
        merge_query = """
        MERGE INTO {catalog_name}.{schema_name}.{table_name} AS TGT 
        USING batchResultsTransform AS SRC
        {merge_conditions}
        WHEN MATCHED THEN UPDATE SET
        TGT.DQR = SRC.DQR
        """.format(
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            merge_conditions=self.merge_statement,
        )

        self.test_pipeline += [stage_query, transform_query, merge_query]

    ####### RECORD TESTS
    # Binary question applied to single record.
    # Functions add case statements to record_tests and test names to
    # record_test_names, the fit_record_tests method compiles these into queries.

    def isNull(self, test_key):
        """Creates case statements for null Test. Checks whether a value is
        null or not."""

        for column, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN {0} IS NULL THEN '{1}' ELSE NULL END AS {1}".format(
                    column, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    def containTests(self, test_key):
        """Creates case statement for contains tests.

        Contain tests check whether a value corresponds to a list of valid values.
        A contains test cannot check for nulls."""

        # if fitted config table empty or not provided skip tests
        for column, contains, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["_values"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN {0} NOT IN {1} THEN '{2}' ELSE NULL END AS {2}".format(
                    column, contains, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    def invalidValues(self, test_key):
        """Creates case statement for invalid values test. Cannot test for nulls."""

        for column, values, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["_values"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN {0} IN {1} THEN '{2}' ELSE NULL END AS {2}".format(
                    column, values, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    def isFuture(self, test_key):
        """Creates case statement for is future test. Nulls will pass this test."""

        for column, dateFormat, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["dateFormat"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN {0} > DATE_FORMAT(CURRENT_TIMESTAMP(), '{1}') THEN '{2}' ELSE NULL END AS {2}".format(
                    column, dateFormat, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    def length_test(self, test_key):
        """Checks length of string matches given length"""

        for column, length, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["length"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN LENGTH({0}) = {1} THEN NULL ELSE '{2}' END AS {2}".format(
                    column, length, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    def like_test(self, test_key):
        """Checks if a string is like a given string"""
        for column, like, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["like"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN {0} LIKE '%{1}%' THEN NULL ELSE '{2}' END AS {2}".format(
                    column, like, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    def relationship_test(self, test_key):
        """Checks if a column has correct relationship with another column, eg <, <=, >"""
        for column, expectedRelationship, compareColumn, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["expectedRelationship"],
            self.fitted_test_config[test_key]["compareColumn"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")
            self.record_tests += [
                "CASE WHEN {0} {1} {2} THEN NULL ELSE '{3}' END AS `{3}`".format(
                    column, expectedRelationship, compareColumn, testName
                )
            ]
            self.record_test_names += ["{0}".format(testName)]

    ####### END OF RECORD TESTS

    def fit_ref_tests(self, test_key):
        """Creates queries for referential tests (check if column joins onto target table).
        Adds queries to test pipeline."""

        for column, toTable, toColumn, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["toTable"],
            self.fitted_test_config[test_key]["toColumn"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")

            # construct select statement for write keys, need to specify table name in case other
            # table in test has columns with same names
            select = ", ".join(
                [
                    "{0}.{1}".format(self.table_name, write_key)
                    for write_key in self.write_key
                ]
            )

            stage_query = """
            CREATE OR REPLACE TEMPORARY VIEW {test_name} AS
            SELECT {select}, 
            CASE WHEN {table_name}.DQR IS NULL THEN ARRAY() ELSE ARRAY_REMOVE({table_name}.DQR, '{test_name}') END AS testRemoved,
            CASE WHEN {to_table}.{to_column} IS NULL THEN ARRAY('{test_name}') ELSE ARRAY() END AS testResult
            FROM {catalog_name}.{schema_name}.{table_name} 
            LEFT JOIN {schema_name}.{to_table} 
            ON {table_name}.{column} = {to_table}.{to_column}
            {where}
            """.format(
                select=select,
                column=column,
                to_column=toColumn,
                table_name=self.table_name,
                to_table=toTable,
                test_name=testName,
                catalog_name=self.catalog_name,
                schema_name=self.schema_name,
                where=self.where_statement,
            )

            transform_query = """
            CREATE OR REPLACE TEMPORARY VIEW {test_name}Transform AS
            SELECT DISTINCT(*) 
            FROM 
                (SELECT 
                {write_key},
                ARRAY_UNION(testRemoved,testResult) AS DQR 
                FROM {test_name}
                )
            """.format(
                write_key=", ".join(self.write_key), test_name=testName
            )

            merge_query = """
            MERGE INTO {catalog_name}.{schema_name}.{table_name} AS TGT
            USING {test_name}Transform AS SRC
            {merge_conditions}
            WHEN MATCHED THEN UPDATE SET
            TGT.DQR = SRC.DQR
            """.format(
                table_name=self.table_name,
                test_name=testName,
                catalog_name=self.catalog_name,
                schema_name=self.schema_name,
                merge_conditions=self.merge_statement,
            )

            self.test_pipeline += [stage_query, transform_query, merge_query]

    def fit_unique_tests(self, test_key):
        """Creates queries for unique tests, adds them to test pipeline."""

        for column, testName in zip(
            self.fitted_test_config[test_key]["column"],
            self.fitted_test_config[test_key]["testName"],
        ):
            testName = testName.replace(".", "_")

            stage_query = """
            CREATE OR REPLACE TEMPORARY VIEW {test_name} AS 
            SELECT DISTINCT(*) 
            FROM( 
                SELECT {write_key}, 
                CASE WHEN cnt>1 THEN ARRAY_UNION(DQR, ARRAY('{test_name}')) ELSE DQR END AS newDQR
                FROM
                    (SELECT 
                    {write_key}, 
                    ARRAY_REMOVE(DQR, '{test_name}') AS DQR,
                    COUNT({column}) OVER (PARTITION BY {column}) AS cnt
                    FROM {catalog_name}.{schema_name}.{table_name} 
                    )
                )
            """.format(
                write_key=", ".join(self.write_key),
                column=column,
                catalog_name=self.catalog_name,
                schema_name=self.schema_name,
                table_name=self.table_name,
                test_name=testName,
                # trying new unique implementation, calculate results with whole table
                # only populate results in records that fit merge criteria
                # where=self.where_statement,
            )

            merge_query = """
            MERGE INTO {catalog_name}.{schema_name}.{table_name} AS TGT
            USING {test_name} AS SRC
            {merge_conditions}
            WHEN MATCHED THEN UPDATE SET
            TGT.DQR = SRC.newDQR
            """.format(
                catalog_name=self.catalog_name,
                schema_name=self.schema_name,
                table_name=self.table_name,
                merge_conditions=self.merge_statement,
                test_name=testName,
            )

            self.test_pipeline += [stage_query, merge_query]

    def fit_dq(self):
        """Creates queries to calculate value of DQ column, queries added to
        test pipeline."""

        blocker_string = "'" + "', '".join(self.blockers) + "'"
        blocker_string = blocker_string.replace(".", "_")

        stage_query = """
        CREATE OR REPLACE TEMPORARY VIEW stagingPopulate AS
        SELECT {write_key}, 
        DQR,
        CASE WHEN SIZE (ARRAY_INTERSECT(DQR, ARRAY({blockers})))=0 THEN 1 ELSE 0 END as newDQ
        FROM {catalog_name}.{schema_name}.{table_name} 
        {where}
        """.format(
            write_key=",".join(self.write_key),
            blockers=blocker_string,
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            where=self.where_statement,
        )

        merge_query = """
        MERGE INTO {catalog_name}.{schema_name}.{table_name} AS TGT
        USING stagingPopulate AS SRC
        {merge_conditions}
        WHEN MATCHED THEN UPDATE SET
        TGT.DQ = SRC.newDQ
        """.format(
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            write_key=self.write_key,
            merge_conditions=self.merge_statement,
        )

        self.test_pipeline += [stage_query, merge_query]

    def clear_dq(self):
        """Creates query that empties all values from DQ and DQR column."""

        clear_dq_values = """
        UPDATE {catalog_name}.{schema_name}.{table_name}
        SET DQR = ARRAY(), DQ = NULL 
        {where}
        """.format(
            catalog_name=self.catalog_name,
            schema_name=self.schema_name,
            table_name=self.table_name,
            where=self.where_statement,
        )

        self.test_pipeline += [clear_dq_values]
