# Databricks notebook source
# MAGIC %md
# MAGIC # About this Notebook
# MAGIC
# MAGIC The script is reponsible for copying newspage files to the right folders in the bronze container. There are used adf_parameters, like country (ex. 'MX') and channel (ex. 'HC').

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.text("source_directory", "")
dbutils.widgets.text("target_directory", "")
dbutils.widgets.text("adf_parameters", "")

# COMMAND ----------

source_directory = dbutils.widgets.get("source_directory")
target_directory = dbutils.widgets.get("target_directory")
adf_parameters = dbutils.widgets.get("adf_parameters")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

# MAGIC %run "../archive_functions"

# COMMAND ----------


# function creates a list of groups of digits found in the string parameter; returns the group with the index provided if conditions for a date are met
def retreiveDateFromString(string_with_date, date_index=1):
    digits_list = re.findall(r"[0-9]+", str(string_with_date))
    date_digits = digits_list[date_index]
    if len(date_digits) >= 8 and date_digits[:8].isdigit() == True:
        return date_digits[:8]
    else:
        raise ValueError(
            "A very specific bad thing happened - failed to retreive a date from a filename."
        )


# COMMAND ----------


def copy_newspage_file(file_path, file_name, target, v_country, v_channel):
    # table
    # m = re.search('RB0._[A-Z]+_[A-Z]{2}|RB0._[A-Z]+', file_name)
    m = re.search("RB0._[A-Z_]+", file_name)

    table = m.group(0)
    table = table[:-1]  # last underscore to be removed

    # custom changes
    # 1. For nordics there is only MERCHDTL table name, not MERCHDTL_DC or MERCHDTL_FA etc -> rename MERCHDTL to MERCHDTL_DC
    if table == "RB02_MERCHDTL":
        table = "RB02_MERCHDTL_DC"
    elif table == "RB02_MERCHHDR":
        table = "RB02_MERCHHDR_DC"

    # channel
    channel = v_channel
    # country
    country = v_country
    # tenant_id
    source_name = "Newspage"
    source_name_full = "Newspage" + "_" + channel
    tenant_id = source_name_full + "_" + country
    # date
    date = retreiveDateFromString(file_name)
    # month
    month = date[:6]

    target_path = (
        target
        + f"/{table}/tenant_id={tenant_id}/month_id={month}/date_id={date}/{file_name}"
    )

    print(f"Source file: {file_path}")
    print(f"Target: {target_path}")

    result = dbutils.fs.mv(file_path, target_path)
    print(result)


# COMMAND ----------

# source_directory =
#'/Volumes/trinity_dev_domain_sales/sales_pharma_cockpit_raw/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_raw/newspage_temp_landing/newspage_temporary_HC_MX_20240607_101629_98105_AM'
# /Volumes/trinity_dev_domain_sales/sales_pharma_cockpit_raw/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_raw/newspage_temp_landing/newspage_temporary_HC_MX_20240607_114825_58467_AM
# target_directory = '/Volumes/trinity_dev_domain_sales/sales_pharma_cockpit_bronze/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_bronze'
#                     /Volumes/trinity_dev_domain_sales/sales_pharma_cockpit_bronze/ev_trinity_dev_dd_trinity_dev_domain_sales_pharma_cockpit_bronze/

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

# handle adf_parameters widget parameters
p_adf_parameters_list = adf_parameters.split(",")
p_adf_country = p_adf_parameters_list[0]
p_adf_channel = p_adf_parameters_list[1]

# COMMAND ----------

# MAGIC %md
# MAGIC # Copy

# COMMAND ----------

file_info = get_file_list(source_directory)
file_count = len(file_info)
print(f"{file_count} files to transfer.")

for file in file_info:
    if file[0][-4:] in (".zip"):
        print(f"{file[0]} file occured. It is going to be skipped.")
    else:
        copy_newspage_file(
            file.path, file.name, target_directory, p_adf_country, p_adf_channel
        )
dbutils.fs.rm(source_directory, True)
