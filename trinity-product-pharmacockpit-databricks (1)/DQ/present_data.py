"""
This module contains the PresentData class that can create data quality views.

The PresentData is a subclass of the DQConfigurations class that can be used to
create data quality views using data quality test results and attributes. Each
schema of
views aims to mirror the data model on which tests are applied, resulting in the same
data model filtered for specific data quality attributes.

Two types of schemas can be created:

Filtered views:
This is a mirror of the data model with a predicate applied, with the preciate
DQ=1 user can create a 'good data' schema.

Triage views:
Each triage schema is a mirror of the data model filtered for data quality
issues relating to the specified triage level. This provides those responsible
for resolving data quality issues a filtered view of records they are
responsible for fixing and a clear target; resolve data quality issues and
rerun tests until the views become empty.
The triage schemas can present data quality test failures in a list form or it
can explode the list so that the tables can be sent to other databases that do
not support columns of list type. If a table has no tests applied to it it will
not be included in the triage schema.

REMEBER:
Explode makes each element of the list its own record, duplicating the other
colums to accomodate. This behaviour may make it difficult to accurately identify
the number of unique records in the view.

As an example, two levels of triage could be 'source' and 'developers', the source
triage schema could contain records that providers of the source data are responsible
for fixing, the develpoment triage schema could contain records that the development team
are responsible for fixing. We might explode the source schema so
tables can be used in a powerBI report, while leaving the developer schema as a list because
it will be reviewed in an environment that supports list type columns.

Example implementation:

TODO:
desribe default arguments in doc strings
"""

from DQ.collect_configs import *


class PresentData(DQConfigurations):
    """Creates data quality views.

    PresentData is a subclass to the DQConfigurations class, it uses
    configuration tables to create views based on data quality attributes.
    A user can create filtered or triage views:
    Filtered views are tables with a simple where clause attatched, for example
    DQ=1 i.e. good data. Triage views are tables filtered for data quality
    issues relating to a given triage category.

    When creating a filter schema a view is created for every table in the
    writeKeys table, a triage schema will exlucde tables that do not have any
    tests with that triage category applied to it.

    Attributes:
        comment (string): Comment to add to all views.
            Informs user that the view was created programtically and describes
            how to recreate the view (which could be necessary if
            configurations are altered or the source tables schema changes).
    """

    def __init__(self, master_config_source, master_source_type, branch=False):
        """Collects configuration tables required to orchestrate view creation.

        Args:
            master_config_source (string): A filepath or table name.
            master_source_type (string): Source type of configuration table.
                Valid arguements: 'sql', 'repo' or 'csv'.
                sql: sql table, collected with query on table (config_source = table name).
                repo: api call to Azure Devops repo (config_source = file path from repo root).
                mount: csv file from mounted directory (config_source = file path from mount root).
            branch (string): branch to switch to if using 'repo' as master_source_type.
        """

        DQConfigurations.__init__(
            self, master_config_source, master_source_type, branch
        )

        self.comment = """
        This view is created programtically using the data quality testing framework.
        If you would like to update this view for any reason, for example when the schema of the source table
        has been updated or configurations have been changed, it is recommended you recreate the view using
        the same framework.

        The documentation for this framework can be found...
        """

    def create_filter_view(
        self,
        source_schema,
        source_table,
        include_dq_columns=False,
        explode=False,
        target_schema="gold",
        where="DQ=1",
    ):
        """Create filtered view of source_table table.

        Default values will result in the creation of a good data view the same
        table name in the schema gold. The option to remove DQ columns is
        provided so that the view can be pushed to other databases that do not
        support list type.

        Note: target_schema must exist before view can be created.

        Args:
            source_schema (string): name of source schema.
            source_table (string): name of source table.
            include_dq_columns (bool): include data quality columns in view.
            explode (bool): explode DQR column.
                If true DQR column (which is type list) will be exploded, this
                creates a record/row for every element of the list (values in
                other columns are carried accross).
            target_schema (string): name of view schema.
                The table created will take the name target_schema.source_table.
            where (string): where clause to apply to source table.
                DQ=1 is good data.
                DQ=0 is bad data.
                SIZE(DQ)>0 is any record with a data quality issue.
        """

        comment = """This view is of good data, achieved by applying the predicate DQ=1
        on the source table. The source table for this view is {0}.{1}
        """.format(
            source_schema, source_table
        )

        if include_dq_columns:
            columns = ["*"]
        else:
            # query table to get column names, collect into list and drop DQ columns
            columns = spark.sql(
                "SHOW COLUMNS FROM {}.{}".format(source_schema, source_table)
            ).collect()
            columns = [i.col_name for i in columns]
            columns.remove("DQR")
            columns.remove("DQ")

        if explode:
            # Option used to evaluate records by test failue (where = SIZE(DQR)>0)
            columns += ["EXPLODE(DQR) AS DataQualityReason"]

        columns = ", ".join(columns)

        query = """
        CREATE OR REPLACE VIEW {target_schema}.{source_table} 
        COMMENT '{comment}
        {class_comment}'
        AS
        SELECT {columns}
        FROM {source_schema}.{source_table}
        WHERE {where}
        """.format(
            target_schema=target_schema,
            source_table=source_table,
            source_schema=source_schema,
            columns=columns,
            comment=comment,
            class_comment=self.comment,
            where=where,
        )

        print(query)
        spark.sql(query)

    def create_filter_schema(
        self,
        include_dq_columns=False,
        explode=False,
        target_schema="gold",
        where="DQ=1",
    ):
        """Creates filtered view for every table in the writeKeys configuration
        table.

        Default values create a gold schema with the filter DQ=1 i.e good data.
        Columns featured in the where clause must be present in every table in
        the writeKeys configuration table.

        Note: target_schema must exist before views can be created.

        Args:
            include_dq_columns (bool): include data quality columns in view.
            target_schema (string): name of view schema.
                The table created will take the name target_schema.source_table.
            where (string): where clause to apply to source table.
                DQ=1 is good data.
                DQ=0 is bad data.
                SIZE(DQR)>0 is any record with a data quality issue.
        """

        for schema, table in zip(
            self.test_config["writeKeys"]["schema"],
            self.test_config["writeKeys"]["table"],
        ):
            self.create_filter_view(
                schema, table, include_dq_columns, explode, target_schema, where
            )

    def create_triage_view(
        self, source_schema, source_table, triage, explode=False, target_schema=False
    ):
        """Creates view of source_table that shows records that have failed
        tests assocatied to the triage category.

        If no tests for the given triage category are applied to source_table
        then no view will be created.

        Note: target_schema must exist before view can be created.

        Args:
            source_schema (string): name of source schema.
            source_table (string): name of source table.
            triage (string): triage category.
                Triage categories are case insensitive.
            explode (bool): explode DQR column.
                If true DQR column (which is type list) will be exploded, this
                creates a record/row for every element of the list (values in
                other columns are carried accross).
            target_schema (string): name of triage schema.
                Default is False and will create the view in a schema with the
                same name as the triage category.
        """

        triage = triage.lower()

        comment = """This is a view of records that fail tests associated with the triage level {}.
        The source table for this view is {}.{}""".format(
            triage, source_schema, source_table
        )

        # if target_schema name not provided use triage category
        if not target_schema:
            target_schema = triage

        schema = source_schema.lower()
        table = source_table.lower()

        filter_all_tests = self.all_tests[
            (self.all_tests["triage"] == triage)
            & (self.all_tests["schema"] == schema)
            & (self.all_tests["table"] == table)
        ]

        tests = list(filter_all_tests["testName"])
        if len(tests) == 0:
            print(
                """No tests with triage level {triage} are applied to table {schema}.{table}.
                  Table {target_schema}.{table} will not be made.
                  """.format(
                    triage=triage,
                    schema=schema,
                    table=table,
                    target_schema=target_schema,
                )
            )
            return

        test_string = str(tests).replace("[", "(").replace("]", ")")
        triage_dqr = "ARRAY_INTERSECT(DQR, ARRAY{})".format(test_string)

        columns = spark.sql("SHOW COLUMNS FROM {}.{}".format(schema, table)).collect()
        columns = [i.col_name for i in columns]
        columns.remove("DQR")

        if explode:
            # Use DataQualityReason instead of DQR due to hard coded aspects of
            # other libraries that prevent DQR column going to hyperscale,
            # this will be fixed at some point (and column changed back
            # to DQR for consistency)
            columns += ["EXPLODE({}) AS DataQualityReason".format(triage_dqr)]
            # DQ values will be exploded, could show DQ = 0 when test is not blocker,
            # removed to prevent confusion
            columns.remove("DQ")
        else:
            columns += ["{} AS DQR".format(triage_dqr)]

        columns = ", ".join(columns)

        query = """
        CREATE OR REPLACE VIEW {target_schema}.{table} 
        COMMENT '{comment}
        {class_comment}'
        AS
        SELECT {columns}
        FROM {schema}.{table}
        WHERE SIZE({triage_dqr})>0
        """.format(
            target_schema=target_schema,
            table=table,
            columns=columns,
            schema=schema,
            triage_dqr=triage_dqr,
            comment=comment,
            class_comment=self.comment,
        )
        print(query)
        spark.sql(query)

    def create_triage_schema(self, triage, explode=False, target_schema=False):
        """Creates a triage view for every table in the writeKeys configuration
        table that has tests of the given triage category applied to it.

        Note: target_schema must exist before views can be created.

        Args:
             triage (string): triage category.
                Triage categories are case insensitive.
            explode (bool): explode DQR column.
                If true DQR column (which is type list) will be exploded, this
                creates a record/row for every element of the list (values in
                other columns are carried accross).
            target_schema (string): name of triage schema.
                Default is False and will create the view in a schema with the
                same name as the triage category.
        """
        for schema, table in zip(
            self.test_config["writeKeys"]["schema"],
            self.test_config["writeKeys"]["table"],
        ):
            self.create_triage_view(schema, table, triage, explode, target_schema)

    @staticmethod
    def drop_view_tables(schema, drop_schema=True):
        """Drop a schema of views.

        Args:
            schema (string): schema of vies to drop.
            drop_schema (bool): drop schema as well.
        """

        tables = [
            i.tableName
            for i in spark.sql("SHOW TABLES FROM {}".format(schema)).collect()
        ]

        for table in tables:
            spark.sql("DROP VIEW {}.{}".format(schema, table))
        if drop_schema:
            spark.sql("DROP SCHEMA {}".format(schema))
