# Databricks notebook source
# MAGIC %md
# MAGIC # Getting Started
# MAGIC Follow the steps below for a smooth experience:
# MAGIC
# MAGIC - **Step 1:** Installing Necessary Packages  
# MAGIC - **Step 2:** Importing Libraries  
# MAGIC - **Step 3:** Declaring Widgets and Variables  
# MAGIC - **Step 4:** Preparing the Query  
# MAGIC   - After running this step, you can tweak the widgets, datasource, group_by, includes, etc.  
# MAGIC   - The query in the output cell should change accordingly. Ensure that your changes are reflected appropriately in the generated query.  
# MAGIC - **Step 5:** Write the result of this generated query to compare later with the pulse.  
# MAGIC - **Step 6:** Use this query and run it in the pulse environment, download the result, rename it to `pulse.csv`, and load it at this '[path](https://adb-4826308381940078.18.azuredatabricks.net/explore/data/volumes/trinity_dev_domain_sales/sales_pharma_cockpit_config/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_config?o=4826308381940078&volumePath=%2FVolumes%2Ftrinity_dev_domain_sales%2Fsales_pharma_cockpit_config%2Fev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_config%2Fvalidations)/{table_name}'. By now, you should be able to see the `trinity.csv` file inside it.  
# MAGIC   - After this step, you should see both `pulse.csv` and `trinity.csv` at this location.  
# MAGIC - **Step 7:** Now, you are ready to trigger the `validator.compare_result()` function.  
# MAGIC - **Step 8:** In the same location where you pasted the `pulse.csv` file, you should see a `reports` folder.  
# MAGIC   - Below this, you will find two files:  
# MAGIC     - `{table_name}_comparison_result.xlsx`  
# MAGIC     - `{table_name}_summary_report.txt`

# COMMAND ----------

# MAGIC %md
# MAGIC # Troubleshooting
# MAGIC
# MAGIC 1. Ensure the table name you have entered is correct.  
# MAGIC 2. If the query is generated but you're not getting the desired result, check the `WHERE` clause, `ORDER BY`, and `GROUP BY` fields to ensure they meet your requirements. If not, try refreshing the page and start a new query.  
# MAGIC 3. Sometimes, the `country` and `source` field names may differ across tables. If you encounter a `KeyError`, verify that the `group_by` fields in the query are correct.  
# MAGIC 4. I generally recommend including all the datasources in the query. However, if the tables are too large and take too long to process, consider querying one datasource at a time.

# COMMAND ----------

# DBTITLE 1,Step 1: Installing necessary packages
!pip install pyyaml
!pip install openpyxl

# COMMAND ----------

# DBTITLE 1,Step 2: importing libraries
from table_validator.validator import TableValidator
from utils.io import write

# COMMAND ----------

# DBTITLE 1,Step 3: Declaring Widgets
dbutils.widgets.dropdown("schema", "mart", ["mart", "gold_views", "gold", "pbi_views"])
dbutils.widgets.text("table", "accounthistory_2")
dbutils.widgets.multiselect(
    "datasource",
    "Newspage_PH",
    ["Newspage_PH", "Newspage_HC", "Cegedim 46 File", "Universal", "Veeva"],
)
dbutils.widgets.multiselect("group_by", "Country", ["Country", "source"])

schema = dbutils.widgets.get("schema")
table = dbutils.widgets.get("table")
datasources = [] if dbutils.widgets.get("datasource") == '' else dbutils.widgets.get("datasource").split(",")

is_trinity = (
    spark.conf.get("spark.databricks.clusterUsageTags.clusterOwnerOrgId")
    == "4826308381940078"
)

qualified_table_name = (
    f"trinity_dev_domain_sales.sales_pharma_cockpit_gold.{schema}_{table}"
    if is_trinity
    else f"{schema}.{table}"
)

validator = TableValidator(table=f"{schema}_{dbutils.widgets.get('table')}")

output_path = validator.path("trinity")

fields = validator.get_fields(qualified_table_name=qualified_table_name)
dbutils.widgets.multiselect("group_by", fields[0], fields)

fields_with_none = ["None"] + fields
fields_with_all = ["All"] + fields

dbutils.widgets.multiselect(
    "includes", "All", fields_with_all, "Select the fields you want to include in your query. If 'All' is selected, every field will be included except those listed in the 'excludes' widget."
)

try: 
    dbutils.widgets.multiselect(
        "excludes",
        "ETLDate",
        fields_with_none,
        "Select fields you don't want to see in your query",
    )
except:
    dbutils.widgets.multiselect(
        "excludes",
        "None",
        fields_with_none,
        "Select fields you don't want to see in your query",
    )

# COMMAND ----------

# DBTITLE 1,Step 4: Preparing Query
# Generate validation query
table = dbutils.widgets.get("table")
query = validator.generate_validation_query(
    qualified_table_name=qualified_table_name,
    includes=dbutils.widgets.get("includes").split(","),
    excludes=dbutils.widgets.get("excludes").split(","),
    group_by=dbutils.widgets.get("group_by").split(","),
    where_clause=f"source in ({', '.join(repr(s) for s in datasources)})"
    if datasources
    else None,
    order_by=dbutils.widgets.get("group_by").split(","),
)

print(query)

source_results = spark.sql(query)

# COMMAND ----------

# DBTITLE 1,Step 5: Writing Query Result for Trinity
write.csv(source_results, output_path)

# COMMAND ----------

# MAGIC %md
# MAGIC <br></br>
# MAGIC Before running below command make sure to run above query on pulse side and store it\'s result at [path](https://adb-4826308381940078.18.azuredatabricks.net/explore/data/volumes/trinity_dev_domain_sales/sales_pharma_cockpit_config/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_config?o=4826308381940078&volumePath=%2FVolumes%2Ftrinity_dev_domain_sales%2Fsales_pharma_cockpit_config%2Fev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_config%2Fvalidations)/{table_name} with the name `pulse.csv`.

# COMMAND ----------

# DBTITLE 1,Step 6: Comparing Trinity and Pulse
validator.compare_results(group_by_columns=dbutils.widgets.get("group_by").split(","))

# COMMAND ----------

source_results.display()

# COMMAND ----------

dbutils.notebook.exit("Success")

# COMMAND ----------

# MAGIC %sql
# MAGIC describe table trinity_dev_domain_sales.sales_pharma_cockpit_gold.pbi_views_fact_call_t

# COMMAND ----------


