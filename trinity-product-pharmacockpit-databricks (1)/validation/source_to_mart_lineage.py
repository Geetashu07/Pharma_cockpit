# Databricks notebook source
# MAGIC %md
# MAGIC # Install Libraries

# COMMAND ----------

# MAGIC %pip install networkx==3.4.2
# MAGIC %pip install sqllineage==1.5.4

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import json

from networkx.algorithms.dag import descendants
from pyspark.sql import functions as F
from pyspark.sql import types as T
from sqllineage.runner import LineageRunner

from AzureAPI.get_api import API, ROOT_DIR
from ETL.CLASS.etl_class import *
from ETL.CLASS.land_class import *
from ETL.CLASS.sql_class import *
from pharmacy.config.env import ENVIRONMENT as env

# COMMAND ----------

print("Global variables...")
print(f"ROOT_DIR: {ROOT_DIR}")
print(f"API: {API}")
print(f"ETL_CONFIG: {ETL_CONFIG}")
print(f"LAND_CONFIG: {LAND_CONFIG}")
print(f"SQL_CONFIG: {SQL_CONFIG}")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------


def create_etl_mapping():
    database = "trinity_dev_domain_sales.sales_pharma_cockpit_config"
    etl_etl_table = f"{database}.etl_etl"
    etl_landdata_table = f"{database}.etl_landdata"
    etl_sqlprocess_table = f"{database}.etl_sqlprocess"

    etl_df = spark.table(etl_etl_table)
    landdata_df = spark.table(etl_landdata_table)
    sqlprocess_df = spark.table(etl_sqlprocess_table)

    etl_data = etl_df.collect()

    landdata_dict = {row["land_key"]: row.asDict() for row in landdata_df.collect()}

    sqlprocess_dict = {row["sql_key"]: row.asDict() for row in sqlprocess_df.collect()}

    etl_mapping = {}

    for row in etl_data:
        etl_key = row["etl_key"]

        if row["land_keys"] is None:
            land_keys = []
            print("No land_keys found for ETL key: {}".format(etl_key))
        elif isinstance(row["land_keys"], list):
            land_keys = row["land_keys"]
        else:
            land_keys_str = (
                row["land_keys"].strip("[]").replace("'", "").replace(" ", "")
            )
            land_keys = land_keys_str.split(",") if land_keys_str else []

        if row["etl_plan"] is None:
            sql_process_keys = []
            print("No etl_plan found for ETL key: {}".format(etl_key))
        elif isinstance(row["etl_plan"], list):
            sql_process_keys = row["etl_plan"]
        else:
            sql_process_str = (
                row["etl_plan"].strip("[]").replace("'", "").replace(" ", "")
            )
            sql_process_keys = sql_process_str.split(",") if sql_process_str else []

        detailed_land_keys = []
        for land_key in land_keys:
            if land_key in landdata_dict:
                detailed_land_keys.append(landdata_dict[land_key])
            else:
                detailed_land_keys.append({"land_key": land_key, "not_found": True})
                print(
                    f"Land key '{land_key}' not found in landdata table for ETL key: {etl_key}"
                )

        detailed_sql_process = []
        for sql_key in sql_process_keys:
            if sql_key in sqlprocess_dict:
                detailed_sql_process.append(sqlprocess_dict[sql_key])
            else:
                detailed_sql_process.append({"sql_key": sql_key, "not_found": True})
                print(
                    f"SQL key '{sql_key}' not found in sqlprocess table for ETL key: {etl_key}"
                )

        etl_mapping[etl_key] = {
            "land_keys": detailed_land_keys,
            "sql_process": detailed_sql_process,
        }

    etl_mapping_json = json.dumps(etl_mapping, indent=2)

    # print(etl_mapping_json)
    return etl_mapping


# COMMAND ----------


def get_sql_keys_and_paths(etl_mapping, etl_key):
    if etl_key not in etl_mapping:
        print(f"ETL key '{etl_key}' not found in the mapping")
        return []

    sql_processes = etl_mapping[etl_key].get("sql_process", [])

    sql_keys = []
    sql_file_paths = []
    for process in sql_processes:
        if process.get("not_found", False):
            print(
                f"Warning: SQL process '{process.get('sql_key', 'unknown')}' not found in sqlprocess table"
            )
            continue

        if "sql_file_path" in process:
            sql_file_paths.append(process["sql_file_path"])
            sql_keys.append(process["sql_key"])
        else:
            print(
                f"Warning: No sql_file_path found for SQL process '{process.get('sql_key', 'unknown')}'"
            )

    return sql_keys, sql_file_paths


# COMMAND ----------


def get_source_entity(file_path):
    flag = file_path.startswith("/closeup") | file_path.startswith("/universal")
    source = file_path.split("/")[1]
    entity = file_path.split("/")[3 if flag else 2]
    return (source, entity)


def get_source_entity_view(etl_mapping, etl_key, land_key):
    etl_data = etl_mapping.get(etl_key, {})
    for land_key_data in etl_data.get("land_keys", []):
        if land_key_data.get("land_key") != land_key:
            continue

        if land_key_data.get("not_found", False):
            return None

        options = land_key_data.get("options", {})
        if not isinstance(options, dict):
            try:
                import ast
                import json

                try:
                    options = json.loads(options)
                except json.JSONDecodeError:
                    try:
                        options = ast.literal_eval(options)
                    except (SyntaxError, ValueError):
                        return None
            except Exception:
                return None

        file_structure = options.get("file_structure")
        if not file_structure:
            return None

        view_name = land_key_data.get("view_name")

        try:
            source, entity = get_source_entity(file_structure)
            return (source, entity, view_name)
        except (IndexError, Exception):
            return None

    return None


# COMMAND ----------


def get_lineage(sql_script):
    return LineageRunner(sql_script, dialect="databricks")


# COMMAND ----------


def clean_cytoscape_prefixes(cytoscape_data):
    """
    Remove '<default>.' prefix from all node IDs, source, and target fields in Cytoscape data.

    Args:
        cytoscape_data (list): List of Cytoscape nodes and edges

    Returns:
        list: Cleaned Cytoscape data with '<default>.' prefixes removed
    """
    cleaned_data = []

    for item in cytoscape_data:
        cleaned_item = {"data": {}}

        for key, value in item["data"].items():
            if (
                key == "id"
                and isinstance(value, str)
                and value.startswith("<default>.")
            ):
                cleaned_item["data"][key] = value.replace("<default>.", "")
            elif (
                key == "source"
                and isinstance(value, str)
                and value.startswith("<default>.")
            ):
                cleaned_item["data"][key] = value.replace("<default>.", "")
            elif (
                key == "target"
                and isinstance(value, str)
                and value.startswith("<default>.")
            ):
                cleaned_item["data"][key] = value.replace("<default>.", "")
            else:
                cleaned_item["data"][key] = value

        cleaned_data.append(cleaned_item)

    return cleaned_data


def create_cytoscape_sql_mapping(cytoscape_data, sql_file_path):
    """
    Create a dictionary mapping source-target pairs to SQL file paths.

    Args:
        cytoscape_data (str or list): Cytoscape graph data as a JSON string or parsed list
        sql_file_path (str): Path to the SQL file

    Returns:
        dict: Dictionary with source-target pairs as keys and SQL file path as values
    """

    edges = []
    for item in cytoscape_data:
        if "data" in item and "id" in item["data"]:
            if "source" in item["data"] and "target" in item["data"]:
                edges.append(
                    {"source": item["data"]["source"], "target": item["data"]["target"]}
                )

    sql_mapping = {}
    for edge in edges:
        key = f"{edge['source']}_{edge['target']}"
        sql_mapping[key] = sql_file_path

    return sql_mapping


def join_mapping_dicts(mapping_dict1, mapping_dict2):
    """
    Join two mapping dictionaries. When a key exists in both dictionaries,
    the value in the resulting dictionary will be a list containing values from both dictionaries.

    Args:
        mapping_dict1 (dict): First mapping dictionary
        mapping_dict2 (dict): Second mapping dictionary

    Returns:
        dict: Joined dictionary with concatenated values for matching keys
    """
    joined_dict = {}

    for key, value in mapping_dict1.items():
        if not isinstance(value, list):
            joined_dict[key] = [value]
        else:
            joined_dict[key] = value

    for key, value in mapping_dict2.items():
        if key in joined_dict:
            joined_dict[key].extend(value)
        else:
            if not isinstance(value, list):
                joined_dict[key] = [value]
            else:
                joined_dict[key] = value

    return joined_dict


def get_sql_file_path(mapping_dict, source, target):
    """
    Get the SQL file path for a given source and target.

    Args:
        mapping_dict (dict): Dictionary mapping source-target pairs to SQL file paths
        source (str): Source table name
        target (str): Target table name

    Returns:
        str or None: SQL file path if found, None otherwise
    """
    key = f"{source}_{target}"
    return mapping_dict.get(key)


# COMMAND ----------


def cytoscape_to_dataframe(
    cytoscape_data, p_source, etl_key, sql_path_mapping, view_entity_mapping
):
    """
    Convert Cytoscape graph data to a PySpark DataFrame showing direct source-to-target relationships
    with intermediate tables as an array and all unique SQL file paths involved.

    Args:
        cytoscape_data (str or list): Cytoscape graph data as a JSON string or parsed list
        etl_key (str): ETL key for the current process
        sql_path_mapping (dict): Dictionary mapping source-target pairs to SQL file paths

    Returns:
        DataFrame: PySpark DataFrame with columns for source, target, intermediate tables, etl_key, and sql_file_paths
    """
    try:
        nodes = {}
        edges = []

        for item in cytoscape_data:
            if "data" in item and "id" in item["data"]:
                if "source" in item["data"] and "target" in item["data"]:
                    edges.append(
                        {
                            "source": item["data"]["source"],
                            "target": item["data"]["target"],
                        }
                    )
                else:
                    nodes[item["data"]["id"]] = item["data"]["id"]

        direct_paths = {}

        def find_paths(start, end, path=None):
            if path is None:
                path = []

            path = path + [start]

            if start == end:
                return [path]

            paths = []
            for edge in edges:
                if edge["source"] == start and edge["target"] not in path:
                    new_paths = find_paths(edge["target"], end, path)
                    for new_path in new_paths:
                        paths.append(new_path)

            return paths

        sources = set()
        targets = set()

        for edge in edges:
            sources.add(edge["source"])
            targets.add(edge["target"])

        root_sources = sources - targets
        leaf_targets = targets - sources

        all_paths = []
        edge_path_mapping = {}
        for source in root_sources:
            for target in leaf_targets:
                paths = find_paths(source, target)
                key = f"{source}_{target}"
                edge_path_mapping[key] = paths
                all_paths.extend(paths)

        path_dict = {}

        # Process all paths
        for path in all_paths:
            if len(path) >= 2:
                source = path[0]
                target = path[-1]

                key = f"{source}_{target}"
                intermediates = path[1:-1] if len(path) > 2 else []
                all_sql_paths = []

                for i in range(len(path) - 1):
                    source_node = path[i]
                    target_node = path[i + 1]

                    sql_paths = get_sql_file_path(
                        sql_path_mapping, source_node, target_node
                    )
                    if sql_paths:
                        # If it's a list, extend; if it's a single value, append
                        if isinstance(sql_paths, list):
                            all_sql_paths.extend(sql_paths)
                        else:
                            all_sql_paths.append(sql_paths)

                # Add or update the path in the dictionary
                if key not in path_dict:
                    path_dict[key] = {
                        "source": source,
                        "target": target,
                        "intermediates": intermediates,
                        "sql_paths": all_sql_paths,
                    }
                else:
                    # Merge intermediates without duplicates
                    current_intermediates = path_dict[key]["intermediates"]
                    for intermediate in intermediates:
                        if intermediate not in current_intermediates:
                            current_intermediates.append(intermediate)

                    # Merge SQL paths without duplicates
                    current_sql_paths = path_dict[key]["sql_paths"]
                    for sql_path in all_sql_paths:
                        if sql_path not in current_sql_paths:
                            current_sql_paths.append(sql_path)

                    path_dict[key]["intermediates"] = current_intermediates
                    path_dict[key]["sql_paths"] = current_sql_paths

        rows = []
        for key, data in path_dict.items():
            unique_sql_paths = []
            for val in edge_path_mapping[key]:
                for p in range(1, len(val)):
                    src_tgt = f"{val[p-1]}_{val[p]}"
                    unique_sql_paths.extend(sql_path_mapping[src_tgt])

            unique_sql_paths = list(set(unique_sql_paths))

            if data["source"] in view_entity_mapping:
                entity_name = view_entity_mapping[data["source"]]
            else:
                entity_name = None

            mart = data["target"]

            # Exception: Required to hardcode because sqllineage at this moment can't get the lineage for DELETE and UPDATE queries
            if mart in ("rows_to_update", "rows_to_delete"):
                mart = f"trinity_{environment}_domain_sales.sales_pharma_cockpit_gold.mart_TimeOffTerritory"

            rows.append(
                (
                    entity_name,
                    data["source"],
                    mart,
                    data["intermediates"],
                    p_source,
                    etl_key,
                    unique_sql_paths,
                )
            )

        # Create the etl metadata schema for the DataFrame
        schema = T.StructType(
            [
                T.StructField("source_entity", T.StringType(), True),
                T.StructField("land_view", T.StringType(), True),
                T.StructField("mart", T.StringType(), True),
                T.StructField("intermediate_tables", T.ArrayType(T.StringType()), True),
                T.StructField("source", T.StringType(), True),
                T.StructField("etl_key", T.StringType(), True),
                T.StructField("sql_file_path", T.ArrayType(T.StringType()), True),
            ]
        )

        # Create the DataFrame
        df = spark.createDataFrame(rows, schema)
        return df
    except Exception as e:
        raise e


# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

countries = "('GB')"
environment = "dev"
branch = "master"
raise_error = True
sql_dictionary = {"countries": countries, "environment": f"trinity_{env}_domain_sales"}

# COMMAND ----------

# if branch is master lib is going to pick scripts from adlsgen2
# if branch != master the scripts are taken from DEVOPS feature branch
if branch == "master":
    ROOT_DIR = f"/Volumes/trinity_{environment}_domain_sales/sales_pharma_cockpit_config/ev_trinity_{environment}_dd_trinity_{environment}_domain_sales_pharma_cockpit_config/"
    #'/dbfs/mnt/salesexecfsdlg2/'
    API = False

# COMMAND ----------

# if in dev environment pick up scripts with api call to devops repo
if API:
    print(f"API object available. Current branch is {API.branch}")
    if API.branch != branch:
        API.switch_branch(branch)

# COMMAND ----------

# if raise_error:
#     # error will raise if any land process results in file not found
#     etl.land_data(p_dict=partition_dictionary)

# else:
#     try:
#         etl.land_data(p_dict=partition_dictionary)
#         data_landed = True
#     except Exception as e:
#         print(f"ERROR MESSAGE: {e}")
#         data_landed = False

#     if not data_landed:
#         dbutils.notebook.exit("No data was landed. Exit without raising error")

# COMMAND ----------

schema = T.StructType(
    [
        T.StructField("etl_key", T.StringType(), False),
        T.StructField("source", T.StringType(), True),
        T.StructField("entities", T.ArrayType(T.StringType()), True),
        T.StructField("mart_tables", T.ArrayType(T.StringType()), True),
        T.StructField("land_view_names", T.ArrayType(T.StringType()), True),
        T.StructField("sql_files", T.ArrayType(T.StringType()), True),
        T.StructField("comments", T.StringType(), True),
    ]
)

etl = ETL(etl_config=ETL_CONFIG, land_config=LAND_CONFIG, sql_config=SQL_CONFIG)
etl_mapping = create_etl_mapping()
all_metadata_dfs = []
data = []

for etl_key in etl_mapping:
    try:
        etl.get_etl_config(etl_key)
        sql_path_mapping = {}
        sql_keys, sql_file_paths = get_sql_keys_and_paths(etl_mapping, etl_key)

        for sql_key, sql_file_path in zip(sql_keys, sql_file_paths):
            sql_query = etl.run_sql(
                sql_dictionary=sql_dictionary,
                root=ROOT_DIR,
                api=API,
                p_sql_key=sql_key,
                execute=False,
            )

            lineage_runner = get_lineage(sql_query)
            cytoscape_data = lineage_runner.to_cytoscape()
            cytoscape_data = clean_cytoscape_prefixes(cytoscape_data)

            sql_mapping_dict = create_cytoscape_sql_mapping(
                cytoscape_data, sql_file_path
            )
            sql_path_mapping = join_mapping_dicts(sql_mapping_dict, sql_path_mapping)

        land_keys = [
            land_key["land_key"] for land_key in etl_mapping[etl_key]["land_keys"]
        ]

        view_entity_mapping = {}
        for land_key in land_keys:
            _source, entity, view_name = get_source_entity_view(
                etl_mapping, etl_key, land_key
            )
            view_entity_mapping[view_name.lower()] = entity
        source = _source

        sql_script = etl.run_sql(
            sql_dictionary=sql_dictionary, root=ROOT_DIR, api=API, execute=False
        )
        lineage_runner = get_lineage(sql_script)
        cytoscape_data = lineage_runner.to_cytoscape()
        cytoscape_data = clean_cytoscape_prefixes(cytoscape_data)

        metadata_df = cytoscape_to_dataframe(
            cytoscape_data, source, etl_key, sql_path_mapping, view_entity_mapping
        )
        all_metadata_dfs.append(metadata_df)
        landing_nodes = lineage_runner.source_tables

        # Lineage between source & mart tables
        lineage = {
            landing_node.raw_name: [
                node.raw_name
                for node in descendants(
                    lineage_runner._sql_holder.table_lineage_graph, landing_node
                )
                if node.raw_name.startswith("mart_")
            ]
            for landing_node in landing_nodes
        }

        entity_lineage = {
            (
                view if view not in view_entity_mapping else view_entity_mapping[view]
            ): lineage[view]
            for view in lineage
        }

        entities = list(set(view_entity_mapping.values()))
        mart_tables = list(
            set([table for tables in lineage.values() for table in tables])
        )
        land_view_names = list(view_entity_mapping.keys())
        sql_files = sql_file_paths
        data.append(
            (etl_key, source, entities, mart_tables, land_view_names, sql_files, None)
        )

    except Exception as e:
        data.append((etl_key, None, None, None, None, None, str(e)))


etl_metadata_df = spark.createDataFrame(data, schema)

lineage_df = None
if len(all_metadata_dfs) > 0:
    lineage_df = all_metadata_dfs[0]
    if len(all_metadata_dfs) > 1:
        for metadat_df in all_metadata_dfs[1:]:
            lineage_df = lineage_df.unionAll(metadat_df)


# COMMAND ----------

# MAGIC %md
# MAGIC # Write

# COMMAND ----------

etl_metadata_df.write.format("delta").mode("overwrite").saveAsTable(
    "trinity_dev_domain_sales.sales_pharma_cockpit_config.etl_metadata"
)

# COMMAND ----------

lineage_df.write.format("delta").mode("overwrite").saveAsTable(
    "trinity_dev_domain_sales.sales_pharma_cockpit_config.lineage"
)
