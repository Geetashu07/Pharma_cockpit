# Databricks notebook source
# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("IsPartitioned", "True", "")
dbutils.widgets.text("PartitionColumn", "PartitionCode", "")
dbutils.widgets.text("countryList", "('PT')", "")
dbutils.widgets.text("source", "(Veeva)", "")
dbutils.widgets.text("PartitionTable", "sales_pharma_cockpit_gold.mart_partitions", "")
dbutils.widgets.text("environment", "dev")

# COMMAND ----------

IsPartitioned = dbutils.widgets.get("IsPartitioned")
PartitionColumn = dbutils.widgets.get("PartitionColumn")
countryList = dbutils.widgets.get("countryList")
environment = dbutils.widgets.get("environment")
source = (
    dbutils.widgets.get("source")
    .replace("(", "('")
    .replace(")", "')")
    .replace(",", "','")
)
if dbutils.widgets.get("countryList").lower() == "false":
    dbutils.notebook.exit("Skipping process.")

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

server_name = "jdbc:sqlserver://sqls-trinity-{}{}-pharma-cockpit-northeurope-01.database.windows.net".format(
    environment, "-product" if "prod" in environment.lower() else ""
)
database_name = "rbsalesexecpowerapps01"
url = server_name + ";" + "databaseName=" + database_name + ";"

username = "powerapps_user"
password = dbutils.secrets.get(
    "TRINITY-PHARMA-SECRET", "sqldb-powerappsuser-pass"
)  # Please specify password here

try:
    collection = (
        spark.read.format("com.microsoft.sqlserver.jdbc.spark")
        .option("url", url)
        .option(
            "query",
            "SELECT * FROM dbo.cycle_new where Country in {} and Source in {}".format(
                countryList, source
            ),
        )
        .option("user", username)
        .option("password", password)
        .load()
    )
except ValueError as error:
    print("Connector write failed", error)


collection.createOrReplaceTempView("newcycles")

# COMMAND ----------

# MAGIC %md
# MAGIC # Merge

# COMMAND ----------

PL1 = dbutils.widgets.get("countryList")
PL2 = (
    dbutils.widgets.get("source")
    .replace("(", "('")
    .replace(")", "')")
    .replace(",", "','")
)


query = """MERGE into trinity_{}_domain_sales.sales_pharma_cockpit_gold.mart_cycle as TGT using
            (select * from newcycles) as SRC ON
            SRC.cycleid = TGT.cycleid AND
            SRC.country = TGT.country AND
            TGT.country in {} AND
            SRC.source = TGT.source AND
            TGT.source in {}
            WHEN MATCHED THEN UPDATE SET 
            TGT.StartDate = SRC.StartDate,
            TGT.EndDate = SRC.EndDate,
            TGT.EditedByApp = 1,
            TGT.Channel_LOV = SRC.Channel,
            TGT.CycleDescription = SRC.CycleName,
            TGT.CycleName = SRC.CycleName,
            TGT.Status_LOV = CASE WHEN SRC.isActive = 1 THEN 'Active' ELSE 'Inactive' END,
            --TGT.Status = CASE WHEN SRC.isActive = 1 THEN 'Active' ELSE 'Inactive' END,
            TGT.isDeleted = false
            WHEN NOT MATCHED THEN INSERT 
            (TGT.cycleid,
            TGT.StartDate,
            TGT.EndDate,
            TGT.EditedByApp,
            TGT.country,
            TGT.source,
            TGT.Channel_LOV,
            TGT.Channel,
            TGT.CreatedDate,
            TGT.CycleDescription,
            TGT.CycleName,
            TGT.Status_LOV, 
            --TGT.Status,
            TGT.isDeleted,
            TGT.ETLDate,
            TGT.LastModifiedDate
            )
            values
            (
            SRC.cycleid,
            SRC.StartDate,
            SRC.EndDate,
            1,
            SRC.country,
            SRC.source,
            SRC.Channel,
            SRC.Channel,
            SRC.DateCreated,
            SRC.CycleName,
            SRC.CycleName, 
            CASE WHEN SRC.isActive = 1 THEN 'Active' ELSE 'Inactive' END,
            --CASE WHEN SRC.isActive = 1 THEN 'Active' ELSE 'Inactive' END,
            false,
            SRC.DateCreated,
            SRC.DateCreated            
            )""".format(
    environment, PL1, PL2
)

print(query)
df = spark.sql(query)
