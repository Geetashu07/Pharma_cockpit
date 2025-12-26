from pyspark.sql.functions import col, lit
from pyspark.sql.types import StringType


def rename_columns(df, landrenamecolumn_config, tenant_id):
    """This module contains a function that will add new columns to a dataframe, basing on a config table.
    This feature is called 'renaming attributes', as existing attributes are sources for some of the new columns.

    Args:
    df (dataframe): contains loaded data for a specific land_key.
    landrenamecolumn_config (list of dicts): contains a dictionary of config data (current source: etl.landrenamecolumn table)
    tenant_id (string): contains tenant_id value; this argument is used to determine whether a new column should contain data from another column, or should countain NULLs.

    For example, if BronzeToSilver process is being triggered for tenant_id = Newspage_HC_MX and DistributionAudit area
    and config table looks like this:

    land_key	                        tenant_id	    source_column	rename_column
    Newspage_HC_DistributionAuditHeader	Newspage_HC_MX	CompanyCode	    CustNo
    Newspage_HC_DistributionAuditHeader	Newspage_HC_DK	Txt2	        SAP_Code
    Newspage_HC_VisionStore	            Newspage_HC_MX	Txt2	        CallSrcId
    Newspage_HC_DistributionAuditHeader	Newspage_HC_MX	Txt1	        IsMSL

    ... following attributes will be added to a dataframe:
    - CustNo (with 'CompanyCode' values) - as tenant_id matches with the processed one
    - SAP_Code (with NULL values) - tenant_id doesn't match
    - IsMSL (with 'Txt1' values) - as tenant_id matches with the processed one
    """

    print("Adding attributes from etl.LandRenameColumn config table started...")

    append_columns = ""
    for config_dict in landrenamecolumn_config:
        conf_tenant_id = config_dict["tenant_id"]
        conf_source_column = config_dict["source_column"]
        conf_rename_column = config_dict["rename_column"]

        if conf_tenant_id == tenant_id[0]:
            execute = "df.withColumn('{}', df.{}.cast(StringType()))".format(
                conf_rename_column, conf_source_column
            )
        else:
            execute = "df.withColumn('{}', lit(None).cast(StringType()))".format(
                conf_rename_column
            )
        append_columns += ", " + conf_rename_column

        try:
            df = eval(execute)
        except AttributeError:
            raise Exception(
                f"Attribute error. Please check configuration in etl.landrenamecolumn config table."
            )

    print(f"{append_columns[2:]} added.")

    return df
