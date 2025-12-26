import os
import shutil
from datetime import datetime, timedelta
from typing import List, Optional

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Border, PatternFill, Side
from openpyxl.styles.borders import BORDER_THICK
from pyspark.sql import SparkSession

from .config import ValidationConfig
from .metrics import MetricGenerator


class TableValidator:
    def __init__(
        self, table: str, spark: SparkSession = None, config_path: Optional[str] = None
    ):
        """
        Initialize TableValidator with a Spark session.

        Args:
            spark: SparkSession instance. If None, will try to get active session
            config_path: Optional path to validation rules config file
        """
        self.table = table
        self.config = ValidationConfig(config_path)
        self.metric_generator = MetricGenerator()

        # Get or create Spark session
        if spark is None:
            self.spark = SparkSession.builder.getOrCreate()
        else:
            self.spark = spark

    def get_fields(
        self,
        qualified_table_name: str,
    ):
        df = self.spark.table(qualified_table_name)
        return df.columns

    def get_dbutils(self):
        from pyspark.sql import SparkSession

        spark = SparkSession.getActiveSession()
        if spark.conf.get("spark.databricks.service.client.enabled") == "true":
            from pyspark.dbutils import DBUtils

            return DBUtils(spark)
        else:
            import IPython

            return IPython.get_ipython().user_ns["dbutils"]

    def generate_validation_query(
        self,
        qualified_table_name: str,
        includes: List[str] = None,
        excludes: List[str] = None,
        group_by: List[str] = None,
        where_clause: str = None,
        order_by: List[str] = None,
        last_x_days: Optional[int] = None,
        month_id: Optional[str] = None,
    ) -> str:
        """
        Generate a validation query for the specified table with optional filters for last_x_days and month_id.

        Args:
            qualified_table_name: Full table name (e.g., 'database.schema.table')
            group_by: Optional list of columns to group by
            where_clause: Optional WHERE clause to filter the data
            last_x_days: Optional number of days to filter by recent records
            month_id: Optional specific month_id to filter records

        Returns:
            str: Generated SQL query for validation
        """
        # Get table schema
        df = self.spark.table(qualified_table_name)
        schema = df.schema

        select_expressions = []
        group_by = group_by or []
        includes = includes or []
        excludes = excludes or []

        # Add group by columns to select list
        for col in group_by:
            select_expressions.append(col)

        select_expressions[0] = f"    {select_expressions[0]}"
        metric_method = getattr(self.metric_generator, "count")
        expression = metric_method()
        select_expressions.extend([expr.strip() for expr in expression.split(",")])
        # Generate metrics for each column based on its type

        for field in schema:
            if (
                field.name in group_by
                or field.name in excludes
                or (field.name not in includes and "All" not in includes)
            ):
                continue

            data_type = field.dataType.typeName().lower()
            metrics = self.config.get_metrics_for_type(data_type)

            for metric in metrics:
                metric_method = getattr(self.metric_generator, metric)
                expression = metric_method(field.name)
                select_expressions.extend(
                    [expr.strip() for expr in expression.split(",")]
                )

        # Build WHERE clause for filters
        additional_filters = []

        date_id_col = "CAST(regexp_extract(sourcefile, 'date_id=([0-9]{8})', 1) AS INT)"
        month_id_col = (
            "CAST(regexp_extract(sourcefile, 'month_id=([0-9]{6})', 1) AS INT)"
        )

        if last_x_days is not None:
            current_date = datetime.now()
            start_date = (current_date - timedelta(days=last_x_days)).strftime("%Y%m%d")
            additional_filters.append(f"{date_id_col} >= {start_date}")

        if month_id is not None:
            additional_filters.append(f"{month_id_col} = {month_id}")

        if where_clause:
            additional_filters.append(where_clause)

        final_where_clause = " AND ".join(additional_filters)

        # Build the final query
        query_parts = [
            "SELECT",
            ",\n    ".join(select_expressions),
            f"FROM {qualified_table_name}",
        ]

        if final_where_clause:
            query_parts.append(f"WHERE {final_where_clause}")

        if group_by:
            query_parts.append(f"GROUP BY {', '.join(group_by)}")

        if order_by:
            query_parts.append(f"ORDER BY {', '.join(order_by)}")

        return "\n".join(query_parts)

    def destination_folder(self):
        return f"/Volumes/{self.config.catalog}/{self.config.schema}/{self.config.volume}/validations/{self.table}"

    def path(self, source: str) -> str:
        return f"/Volumes/{self.config.catalog}/{self.config.schema}/{self.config.volume}/validations/{self.table}/{source}.csv"

    def generate_mismatch_report(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        group_by_columns: List[str],
    ) -> str:
        """
        Generate a human-readable report of mismatches between source and target dataframes.
        """
        # Prepare DataFrames similar to original code
        source_df_renamed = source_df.copy()
        target_df_renamed = target_df.copy()

        # Rename columns
        for col in source_df.columns:
            if col not in group_by_columns:
                source_df_renamed = source_df_renamed.rename(
                    columns={col: f"{col}_pulse"}
                )

        for col in target_df.columns:
            if col not in group_by_columns:
                target_df_renamed = target_df_renamed.rename(
                    columns={col: f"{col}_trinity"}
                )

        # Merge DataFrames
        merged_df = pd.merge(
            source_df_renamed, target_df_renamed, on=group_by_columns, how="outer"
        )

        # Extract metric columns
        metric_columns = [
            col.replace("_pulse", "")
            for col in merged_df.columns
            if col.endswith("_pulse") and col not in group_by_columns
        ]

        # Generate report
        report_lines = ["Data Mismatch Report", "==================="]
        mismatch_count = 0
        total_value_mismatches = 0

        # Analyze each group
        for group_values, group_data in merged_df.groupby(
            group_by_columns, dropna=False
        ):
            mismatches_found = False
            group_lines = []

            # Create group header
            group_desc = " | ".join(
                f"{col}: {val}" for col, val in zip(group_by_columns, group_values)
            )
            group_lines.append(f"\nGroup: {group_desc}")

            # Check each metric
            current_group_mismatches = 0
            for metric in metric_columns:
                pulse_val = group_data[f"{metric}_pulse"].iloc[0]
                trinity_val = group_data[f"{metric}_trinity"].iloc[0]

                # Using the same logic as Excel formatting
                is_mismatch = False
                if pd.isna(pulse_val) and pd.isna(trinity_val):
                    is_mismatch = False  # Both NULL - match
                elif pd.isna(pulse_val) != pd.isna(trinity_val):
                    is_mismatch = True  # One NULL, one not NULL - mismatch
                elif pulse_val == trinity_val:
                    is_mismatch = False  # Equal values - match
                else:
                    is_mismatch = True  # Different values - mismatch

                if is_mismatch:
                    mismatches_found = True
                    current_group_mismatches += 1
                    group_lines.append(f"  - {metric}:")
                    group_lines.append(f"    Pulse: {pulse_val}")
                    group_lines.append(f"    Trinity: {trinity_val}")

                    # Calculate difference only for numeric values
                    try:
                        if not pd.isna(pulse_val) and not pd.isna(trinity_val):
                            # Convert to float for numeric comparison
                            pulse_num = float(pulse_val)
                            trinity_num = float(trinity_val)
                            diff = trinity_num - pulse_num
                            # Format difference based on the magnitude
                            if abs(diff) < 0.01:
                                diff_str = f"{diff:.10f}"
                            else:
                                diff_str = f"{diff:.2f}"
                            group_lines.append(f"    Difference: {diff_str}")
                    except (ValueError, TypeError):
                        # If conversion to float fails, it's not a numeric field
                        group_lines.append("    Difference: N/A (non-numeric values)")

            if mismatches_found:
                mismatch_count += 1
                total_value_mismatches += current_group_mismatches
                report_lines.extend(group_lines)

        # Add summary
        total_groups = len(merged_df.groupby(group_by_columns))
        total_comparisons = total_groups * len(metric_columns)

        is_equal = mismatch_count == 0
        try:
            summary = f"""
    Summary:
        - Total groups analyzed: {total_groups}
        - Total fields compared: {total_comparisons}
        - Groups with mismatches: {mismatch_count}
        - Total value mismatches: {total_value_mismatches}
        - Group match rate: {((total_groups - mismatch_count) / total_groups * 100):.1f}%
        - Field match rate: {((total_comparisons - total_value_mismatches) / total_comparisons * 100):.1f}%"""
        except ZeroDivisionError:
            summary = f"""
    Summary:
        - Total groups analyzed: {total_groups}
        - Total fields compared: {total_comparisons}
        - Groups with mismatches: {mismatch_count}
        - Total value mismatches: {total_value_mismatches}"""

        report_lines.append(summary)

        return is_equal, summary, "\n".join(report_lines)

    def compare_results(
        self,
        group_by_columns: List[str],
        source_df: pd.DataFrame = None,
        target_df: pd.DataFrame = None,
    ):
        # Step 1: Read CSV files into DataFrames
        if source_df is None or target_df is None:
            source_df = pd.read_csv(self.path("pulse"))
            target_df = pd.read_csv(self.path("trinity"))

            source_prefix = "_pulse"
            target_prefix = "_trinity"
        else:
            source_prefix = "_dev"
            target_prefix = "_prod"

        # Step 2: Add suffixes to all columns except group by columns
        # group_by_columns = ['Country', 'source']

        # Create copies of DataFrames with renamed columns
        source_df_renamed = source_df.copy()
        target_df_renamed = target_df.copy()

        # Rename columns in source DataFrame
        for col in source_df.columns:
            if col not in group_by_columns:
                source_df_renamed = source_df_renamed.rename(
                    columns={col: f"{col}{source_prefix}"}
                )

        # Rename columns in target DataFrame
        for col in target_df.columns:
            if col not in group_by_columns:
                target_df_renamed = target_df_renamed.rename(
                    columns={col: f"{col}{target_prefix}"}
                )

        # Step 3: Merge DataFrames on group_by_columns
        merged_df = pd.merge(
            source_df_renamed, target_df_renamed, on=group_by_columns, how="outer"
        )

        # Step 4: Extract metric columns (all columns except the group-by columns)
        metric_columns = [
            col.replace(source_prefix, "")
            for col in merged_df.columns
            if col.endswith(source_prefix) and col not in group_by_columns
        ]

        # Step 5: Create a new Excel workbook and select the active sheet
        wb = Workbook()
        ws = wb.active

        # Step 6: Create header list with source and target columns adjacent
        headers = group_by_columns.copy()
        for metric in metric_columns:
            headers.extend([f"{metric}{source_prefix}", f"{metric}{target_prefix}"])
        ws.append(headers)

        # Step 7: Define styles
        green_fill = PatternFill(
            start_color="90EE90", end_color="90EE90", fill_type="solid"
        )
        red_fill = PatternFill(
            start_color="db7698", end_color="db7698", fill_type="solid"
        )

        # Define thick border
        thick_border = Border(
            left=Side(border_style=BORDER_THICK),
            right=Side(border_style=BORDER_THICK),
            top=Side(border_style=BORDER_THICK),
            bottom=Side(border_style=BORDER_THICK),
        )

        # Step 8: Write the data and apply formatting
        total_rows = len(merged_df) + 1  # +1 for header row
        total_cols = len(headers)

        mismatched_columns = set()
        for idx, row in merged_df.iterrows():
            row_values = []

            # Add group by column values
            row_values.extend([row[col] for col in group_by_columns])

            # Add source and target metrics in pairs
            for metric in metric_columns:
                row_values.extend(
                    [row[f"{metric}{source_prefix}"], row[f"{metric}{target_prefix}"]]
                )

            # Append the row values
            ws.append(row_values)

            # Apply conditional formatting and borders for each metric pair
            for col_idx, metric in enumerate(metric_columns):
                # Calculate column positions
                base_col = len(group_by_columns) + 1 + (col_idx * 2)
                source_cell = ws.cell(row=idx + 2, column=base_col)
                target_cell = ws.cell(row=idx + 2, column=base_col + 1)

                source_value = row[f"{metric}{source_prefix}"]
                target_value = row[f"{metric}{target_prefix}"]

                # Color cells based on comparison
                if pd.isna(source_value) and pd.isna(target_value):
                    source_cell.fill = green_fill
                    target_cell.fill = green_fill
                elif pd.isna(source_value) != pd.isna(target_value):
                    source_cell.fill = red_fill
                    target_cell.fill = red_fill
                    mismatched_columns.add(metric)
                elif source_value == target_value:
                    source_cell.fill = green_fill
                    target_cell.fill = green_fill
                else:
                    source_cell.fill = red_fill
                    target_cell.fill = red_fill
                    mismatched_columns.add(metric)

        # Apply borders to all cells
        for row in range(1, total_rows + 1):
            # Add borders after group by columns
            for col in range(1, len(group_by_columns) + 1):
                cell = ws.cell(row=row, column=col)
                cell.border = Border(
                    right=Side(border_style=BORDER_THICK)
                    if col == len(group_by_columns)
                    else Side(border_style=None),
                    left=Side(border_style=BORDER_THICK)
                    if col == 1
                    else Side(border_style=None),
                    top=Side(border_style=BORDER_THICK)
                    if row == 1
                    else Side(border_style=None),
                    bottom=Side(border_style=BORDER_THICK)
                    if row == total_rows
                    else Side(border_style=None),
                )

            # Add borders for metric pairs
            for col_idx in range(len(metric_columns)):
                base_col = len(group_by_columns) + 1 + (col_idx * 2)

                # Source cell borders
                source_cell = ws.cell(row=row, column=base_col)
                source_cell.border = Border(
                    left=Side(border_style=BORDER_THICK)
                    if col_idx == 0
                    else Side(border_style=None),
                    top=Side(border_style=BORDER_THICK)
                    if row == 1
                    else Side(border_style=None),
                    bottom=Side(border_style=BORDER_THICK)
                    if row == total_rows
                    else Side(border_style=None),
                )

                # Target cell borders
                target_cell = ws.cell(row=row, column=base_col + 1)
                target_cell.border = Border(
                    right=Side(border_style=BORDER_THICK),
                    top=Side(border_style=BORDER_THICK)
                    if row == 1
                    else Side(border_style=None),
                    bottom=Side(border_style=BORDER_THICK)
                    if row == total_rows
                    else Side(border_style=None),
                )

        # Step 9: Save the workbook
        os.makedirs(f"reports", exist_ok=True)
        wb.save(f"reports/{self.table}_comparison_result.xlsx")

        _, _, report = self.generate_mismatch_report(
            source_df, target_df, group_by_columns
        )

        file_path = f"reports/{self.table}_summary_report.txt"
        with open(file_path, "w") as file:
            file.write(report)

        destination_folder = self.destination_folder()

        try:
            self.get_dbutils().fs.ls(f"{destination_folder}")
        except:
            self.get_dbutils().fs.mkdirs(destination_folder)

        if self.get_dbutils().fs.ls(f"{destination_folder}"):
            self.get_dbutils().fs.rm(f"{destination_folder}/reports", recurse=True)
        try:
            shutil.move(f"reports", f"{destination_folder}")
        except:
            shutil.move(
                f"reports/{self.table}_comparison_result.xlsx",
                f"{destination_folder}/reports/{self.table}_comparison_result.xlsx",
            )

            shutil.move(
                f"reports/{self.table}_summary_report.txt",
                f"{destination_folder}/reports/{self.table}_summary_report.txt",
            )
            shutil.rmtree("reports")

        print("Reports created successfully!")
        return list(mismatched_columns)
