"""This module is
"""
# add print calls and option to persist results
import pandas as pd
from rb.etl import *

from DQ.collect_configs import DQConfigurations


class TestReports(DQConfigurations):
    """Doc string for class"""

    def __init__(self, master_config_source, master_source_type, branch=False):
        """Inherit Unit test config attributes and define empty dictionary for test reports"""

        DQConfigurations.__init__(
            self, master_config_source, master_source_type, branch
        )
        self.test_report = {}

    def get_test_report(self, key=False, where=False):
        """Scans through tables in test report and collects all failed
        test counts, presents results to user.
        """

        # convert test table to temp view for joining onto results
        if key:
            spark_df = spark.createDataFrame(self.test_coverage[key].astype(str))
            spark_df.createOrReplaceTempView("test_coverage_{}".format(key))
        else:
            spark_df = spark.createDataFrame(self.all_tests.astype(str))
            spark_df.createOrReplaceTempView("test_coverage_all_tests")

        where_clause = " WHERE " + " AND ".join(where) if where else ""

        if key:
            check_tables = self.report_config[key][
                ["schema", "table"]
            ].drop_duplicates()
        else:
            check_tables = self.all_tests[["schema", "table"]].drop_duplicates()
            key = "all_tests"

        failed_tests = []
        table_counts = []

        for schema, table in zip(check_tables["schema"], check_tables["table"]):
            failed_tests += [
                """SELECT
                                    '{0}' AS schema,
                                    '{1}' AS table, 
                                    testName, 
                                    COUNT(testName) AS failedCount
                                FROM 
                                    (
                                    SELECT EXPLODE(DQR) AS testName
                                    FROM  {0}.{1}
                                    {2}
                                    )
                                GROUP BY testName
                                """.format(
                    schema, table, where_clause
                )
            ]

            table_counts += [
                """SELECT
                                    '{0}' AS schema,
                                    '{1}' AS table,
                                    CASE WHEN SUM(DQ) IS NULL THEN 0 
                                        ELSE SUM(DQ) 
                                        END AS goodData,
                                    CASE WHEN SUM(CASE WHEN DQ = 0 THEN 1 ELSE 0 END) IS NULL THEN 0
                                        ELSE SUM(CASE WHEN DQ = 0 THEN 1 ELSE 0 END) 
                                        END AS blockedData,
                                    CASE WHEN SUM(CASE WHEN DQ IS NULL THEN 1 ELSE 0 END) IS NULL THEN 0
                                        ELSE SUM(CASE WHEN DQ IS NULL THEN 1 ELSE 0 END) 
                                        END AS untestedData,
                                    COUNT(*) rowCount,
                                    "{2}" AS whereClause 
                                FROM {0}.{1} 
                                    {2}
                                        """.format(
                    schema, table, where_clause
                )
            ]

        # review union implementation if function call ever results in memory error
        fail_query = """CREATE OR REPLACE TEMPORARY VIEW
                        failed_tests_{0} AS """.format(
            key
        ) + " UNION ALL ".join(
            failed_tests
        )

        count_query = """CREATE OR REPLACE TEMPORARY VIEW
                         table_counts_{0} AS """.format(
            key
        ) + "\n UNION ALL \n".join(
            table_counts
        )

        join_query = """CREATE OR REPLACE TEMPORARY VIEW
                            test_report_{0} AS

                        SELECT 
                        
                            t1.schema,
                            t1.table, 
                            t1.column, 
                            t1.testName, 
                            t1.isBlock,
                            t1.isActive,
                            t1.triage,
                            CASE WHEN t3.rowCount=0 THEN 0.00
                                ELSE ROUND(((CASE WHEN t2.failedCount IS NULL THEN 0 ELSE failedCount END)/t3.rowCount)*100, 2) 
                                END AS failedPercent,
                            CASE WHEN t2.failedCount IS NULL THEN 0 ELSE failedCount END AS failedTestCount,
                            t3.rowCount,
                            t3.goodData,
                            t3.blockedData,
                            t3.untestedData,
                            t3.whereClause
                        
                        FROM test_coverage_{0} t1
                        LEFT JOIN failed_tests_{0} t2 
                            ON t1.testName = t2.testName
                        JOIN table_counts_{0} t3 
                            ON t1.schema = t3.schema 
                            AND t1.table = t3.table
                        
                        ORDER BY schema, table, column
                        """.format(
            key
        )

        cache_table = "CACHE TABLE test_report_{0}".format(key)

        print("Creating test_report_{0}...".format(key), end="\t")

        spark.sql(fail_query)
        spark.sql(count_query)
        spark.sql(join_query)
        spark.sql(cache_table)

        self.test_report[key] = spark.sql(
            "SELECT * FROM test_report_{0}".format(key)
        ).toPandas()

        # remove decimal places from isBlock, isActive columns for cleaner look
        self.test_report[key]["isBlock"] = [
            value.replace(".0", "") for value in self.test_report[key]["isBlock"]
        ]
        self.test_report[key]["isActive"] = [
            value.replace(".0", "") for value in self.test_report[key]["isActive"]
        ]

        print("Done.")

    def get_all_test_reports(self, where=False):
        """Get all test reports"""

        for key in self.report_config:
            self.get_test_report(key, where)
