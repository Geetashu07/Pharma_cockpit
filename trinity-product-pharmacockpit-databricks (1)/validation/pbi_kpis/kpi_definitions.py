def get_kpi_defintions(
    namespace,
    country,
    year,
    months,
    latest_selected_month,
    agg_by_cols,
    user_requested_kpis,
):
    required_kpi_definitions = {}

    kpi_definitions = {
        "active_sales_reps": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT FACT_UNIVERSE.SalesRepIdNumHash) AS active_sales_reps
FROM {namespace}.pbi_views_universe_history FACT_UNIVERSE
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
        ON FACT_UNIVERSE.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
        ON FACT_UNIVERSE.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
        ON FACT_UNIVERSE.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
        ON FACT_UNIVERSE.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
        ON FACT_UNIVERSE.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
WHERE 
    FACT_UNIVERSE.IsON_PROD_PBI = TRUE
    AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    AND  DIM_DATE.Date >= DATE_TRUNC('MONTH', CURRENT_DATE()) 
    AND DIM_DATE.Date < ADD_MONTHS(DATE_TRUNC('MONTH', CURRENT_DATE()), 1) 
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "universe": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN FACT_UNIVERSE.country NOT IN ('ES', 'BE') AND FACT_UNIVERSE.Status = 'Active'  THEN FACT_UNIVERSE.accountidNumHash END) +
    COUNT(DISTINCT CASE WHEN FACT_UNIVERSE.country = 'ES' AND FACT_UNIVERSE.Status = 'Active' THEN FACT_UNIVERSE.sapplanto END) +
    COUNT(DISTINCT CASE WHEN FACT_UNIVERSE.country = 'BE' AND FACT_UNIVERSE.Status = 'Active' THEN FACT_UNIVERSE.ExternalId14 END) AS universe
FROM {namespace}.pbi_views_universe_history FACT_UNIVERSE
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
        ON FACT_UNIVERSE.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
        ON FACT_UNIVERSE.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
        ON FACT_UNIVERSE.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
        ON FACT_UNIVERSE.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
        ON FACT_UNIVERSE.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
WHERE 
    FACT_UNIVERSE.IsON_PROD_PBI = TRUE
    -- AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "account_visited": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN FACT_CALL.country <> 'BE' THEN FACT_CALL.ExecAccountIdNumHash END) +
                COUNT(DISTINCT CASE WHEN FACT_CALL.country = 'BE' THEN FACT_CALL.AccountExternalId14NumHash END) AS account_visited
FROM {namespace}.pbi_views_fact_call_t FACT_CALL
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_CALL.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_CALL.calldatekey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_CALL.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_CALL.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_CALL.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_CALL.IsON_PROD_PBI = TRUE AND FACT_CALL.callstatus = 'Completed'
    -- AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "unique_visits": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN FACT_CALL.country <> 'BE' THEN FACT_CALL.ExecAccountIdNumHash_calldatekey END) +
                COUNT(DISTINCT CASE WHEN FACT_CALL.country = 'BE' THEN FACT_CALL.AccountExternalId14NumHash_calldatekey END) AS unique_visits
FROM {namespace}.pbi_views_fact_call_t FACT_CALL
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
        ON FACT_CALL.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
        ON FACT_CALL.calldatekey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
        ON FACT_CALL.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
        ON FACT_CALL.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
        ON FACT_CALL.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_CALL.IsON_PROD_PBI = TRUE AND FACT_CALL.callstatus = 'Completed'
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "visits_with_orders": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN FACT_CALL.country <> 'BE' THEN FACT_CALL.ExecAccountIdNumHash_calldatekey END) +
    COUNT(DISTINCT CASE WHEN FACT_CALL.country = 'BE' THEN FACT_CALL.AccountExternalId14NumHash_calldatekey END) AS visits_with_orders
FROM {namespace}.pbi_views_fact_call_t FACT_CALL
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_CALL.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_CALL.calldatekey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_CALL.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_CALL.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_CALL.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_CALL.IsON_PROD_PBI = TRUE AND FACT_CALL.callstatus = 'Completed' AND FACT_CALL.order_count > 0
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "orders_net": f"""
SELECT
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    COALESCE(SUM(ItemAmountNet), 0) AS Orders_Net
FROM (
    SELECT
        {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
        {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
        {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
        FACT_SALESORDERITEM.SalesOrderIdNumHash,
        FACT_SALESORDERITEM.ExecProductIdNumHash,
        FACT_SALESORDERITEM.ItemAmountNet,
        FACT_SALESORDERITEM.SalesOrderItemIdNumHash,
        FACT_SALESORDERITEM.ExecProductChildIdNumHash
    FROM {namespace}.pbi_views_salesorderitem_t FACT_SALESORDERITEM
        LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_SALESORDERITEM.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
        LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_SALESORDERITEM.OrderDateKey = DIM_DATE.DateKey
        LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_SALESORDERITEM.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
        LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_SALESORDERITEM.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
        LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_SALESORDERITEM.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
    WHERE 
        FACT_SALESORDERITEM.IsON_PROD_PBI = TRUE AND FACT_SALESORDERITEM.OrderStatus IN ('Approved', 'Completed')
        --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
        AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
        AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
        AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
        AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
        AND DIM_SALESREP.ManualTeamOverride IS NULL
        AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
        -- widget specific filter
        AND DIM_DATE.Year = {year}
        AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
        {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    GROUP BY 
        {",".join(agg_by_cols) + "," if agg_by_cols else ""}
        FACT_SALESORDERITEM.SalesOrderIdNumHash,
        FACT_SALESORDERITEM.ExecProductIdNumHash,
        FACT_SALESORDERITEM.SalesOrderItemIdNumHash,
        FACT_SALESORDERITEM.ExecProductChildIdNumHash,
        FACT_SALESORDERITEM.ItemAmountNet
    ) AS summarized_orders
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "days_in_field": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT FACT_CALL.SalesRepIdNumHash, FACT_CALL.CallDateKey) AS days_in_field
FROM {namespace}.pbi_views_fact_call_t FACT_CALL
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_CALL.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_CALL.calldatekey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_CALL.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_CALL.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_CALL.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_CALL.IsON_PROD_PBI = TRUE AND FACT_CALL.callstatus = 'Completed'
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "detailed_visits": f"""
SELECT
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE 
            WHEN FACT_KEYMESSAGES.country <> 'BE' THEN ExecAccountIdNumHash_calldatekey 
        END) + 
        COUNT(DISTINCT CASE 
            WHEN FACT_KEYMESSAGES.country = 'BE' THEN AccountExternalId14NumHash_calldatekey 
        END) AS Detailed_Visits
FROM {namespace}.pbi_views_keymessages_t FACT_KEYMESSAGES
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_KEYMESSAGES.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_KEYMESSAGES.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_KEYMESSAGES.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_KEYMESSAGES.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_KEYMESSAGES.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_KEYMESSAGES.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "avg_orders_net": f"""
SELECT 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    COALESCE(AVG(OrderTotal), 0) AS Avg_Orders_Net
FROM (
    SELECT 
        {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
        {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
        {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
        Source_Country_OrderSrcIdNumHash,
        SUM(ItemAmountNet) AS OrderTotal
    FROM {namespace}.pbi_views_salesorderitem_t FACT_SALESORDERITEM
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_SALESORDERITEM.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash 
        AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
        --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    LEFT SEMI JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_SALESORDERITEM.OrderDateKey = DIM_DATE.DateKey 
        AND DIM_DATE.Year = {year}
        {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_SALESORDERITEM.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_SALESORDERITEM.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
        AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
        AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
        AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
        AND DIM_SALESREP.ManualTeamOverride IS NULL
        AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_SALESORDERITEM.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
        AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
WHERE 
    FACT_SALESORDERITEM.IsON_PROD_PBI = TRUE 
    AND FACT_SALESORDERITEM.OrderStatus IN ('Approved', 'Completed')
-- widget specific filter
    GROUP BY 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    Source_Country_OrderSrcIdNumHash
) AS AggregatedOrders
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "avg_orders_quantity": f"""
SELECT 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    COALESCE(AVG(QuantityTotal), 0) AS Avg_Orders_Quantity
FROM (
    SELECT 
        {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
        {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
        {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
        Source_Country_OrderSrcIdNumHash,
        SUM(ItemQuantityOrdered) AS QuantityTotal
    FROM {namespace}.pbi_views_salesorderitem_t FACT_SALESORDERITEM
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_SALESORDERITEM.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_SALESORDERITEM.OrderDateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_SALESORDERITEM.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_SALESORDERITEM.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_SALESORDERITEM.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_SALESORDERITEM.IsON_PROD_PBI = TRUE 
    AND FACT_SALESORDERITEM.OrderStatus IN ('Approved', 'Completed')
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    GROUP BY 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    Source_Country_OrderSrcIdNumHash
) AS AggregatedOrders
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "customers_with_orders": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE 
            WHEN FACT_SALESORDERITEM.country <> 'BE' THEN FACT_SALESORDERITEM.accountidNumHash 
        END) + 
        COUNT(DISTINCT CASE 
            WHEN FACT_SALESORDERITEM.country = 'BE' THEN FACT_SALESORDERITEM.AccountExternalId14NumHash 
        END) AS customers_with_orders
FROM {namespace}.pbi_views_salesorderitem_t FACT_SALESORDERITEM
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_SALESORDERITEM.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_SALESORDERITEM.OrderDateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_SALESORDERITEM.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_SALESORDERITEM.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_SALESORDERITEM.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_SALESORDERITEM.IsON_PROD_PBI = TRUE 
    AND FACT_SALESORDERITEM.OrderStatus IN ('Approved', 'Completed')
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "percentage_visible_distribution_msl": f"""
SELECT
{"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
{"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
{"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COALESCE(
        ROUND(
            100.0 * 
            COUNT(DISTINCT CASE 
                WHEN FACT_DISTRIBUTION.IsMSL > 0 
                    AND FACT_DISTRIBUTION.Facings > 0 
                    AND DIM_DATE.Month = {latest_selected_month} 
                THEN CONCAT(FACT_DISTRIBUTION.ExecAccountIdNumHash, '-', FACT_DISTRIBUTION.ExecProductIdNumHash) 
            END) 
            / 
            NULLIF(
                COUNT(DISTINCT CASE 
                    WHEN FACT_DISTRIBUTION.IsMSL > 0 
                        AND DIM_DATE.Month = {latest_selected_month} 
                    THEN CONCAT(FACT_DISTRIBUTION.ExecAccountIdNumHash, '-', FACT_DISTRIBUTION.ExecProductIdNumHash) 
                END), 
                0
            ), 
        2), 
    0) AS Visible_Distribution_MSL_Percentage
FROM {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
        ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
        ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
        ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
        ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
        ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_DISTRIBUTION.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "customers_with_MSL_check": f"""
SELECT
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN DIM_ACCOUNT.country = 'BE' THEN DIM_ACCOUNT.AccountIdNumHash END) +
    COUNT(DISTINCT CASE WHEN DIM_ACCOUNT.country <> 'BE' THEN DIM_ACCOUNT.AccountIdNumHash END) AS Customers_with_MSL_check
FROM
    {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE
    DIM_ACCOUNT.IsON_PROD_PBI = TRUE
     --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    {"GROUP BY ALL" if agg_by_cols else ""}

""",
        "customers_with_detailing": f"""
SELECT
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE 
            WHEN FACT_KEYMESSAGES.country <> 'BE' THEN ExecAccountIdNumHash_calldatekey 
        END) + 
        COUNT(DISTINCT CASE 
            WHEN FACT_KEYMESSAGES.country = 'BE' THEN AccountExternalId14NumHash 
        END) AS customers_with_detailing
FROM {namespace}.pbi_views_keymessages_t FACT_KEYMESSAGES
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_KEYMESSAGES.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_KEYMESSAGES.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_KEYMESSAGES.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_KEYMESSAGES.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_KEYMESSAGES.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_KEYMESSAGES.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "detailings": f"""
SELECT
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE 
            WHEN FACT_KEYMESSAGES.Source <> 'Newspage_PH' THEN CONCAT(FACT_KEYMESSAGES.CallIdNumHash, FACT_KEYMESSAGES.ExecProductIdNumHash)
        END) + 
        COUNT(DISTINCT CASE 
            WHEN FACT_KEYMESSAGES.Source = 'Newspage_PH' THEN FACT_KEYMESSAGES.TxnKey 
        END) AS detailings
FROM {namespace}.pbi_views_keymessages_t FACT_KEYMESSAGES
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_KEYMESSAGES.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_KEYMESSAGES.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_KEYMESSAGES.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_KEYMESSAGES.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_KEYMESSAGES.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_KEYMESSAGES.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "total_detailing_duration_min": f"""
SELECT 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    SUM(Duration)/60 AS total_detailing_duration_min
    FROM (
    SELECT
    DISTINCT
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    FACT_KEYMESSAGES.TxnKey,
    FACT_KEYMESSAGES.Duration
FROM {namespace}.pbi_views_keymessages_t FACT_KEYMESSAGES
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
        ON FACT_KEYMESSAGES.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
        ON FACT_KEYMESSAGES.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
        ON FACT_KEYMESSAGES.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
        ON FACT_KEYMESSAGES.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
        ON FACT_KEYMESSAGES.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_KEYMESSAGES.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""})
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "Orders": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT FACT_SALESORDERITEM.SalesOrderIdNumHash) AS Orders
FROM {namespace}.pbi_views_salesorderitem_t FACT_SALESORDERITEM
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_SALESORDERITEM.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_SALESORDERITEM.OrderDateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_SALESORDERITEM.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_SALESORDERITEM.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_SALESORDERITEM.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_SALESORDERITEM.IsON_PROD_PBI = TRUE 
    AND FACT_SALESORDERITEM.OrderStatus IN ('Approved', 'Completed')
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
""",
        "orders_gross": f"""
SELECT 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    COALESCE(SUM(ItemAmountGross), 0) AS orders_gross
FROM (
    SELECT
        {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
        {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
        {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
        FACT_SALESORDERITEM.SalesOrderIdNumHash,
        FACT_SALESORDERITEM.ExecProductIdNumHash,
        FACT_SALESORDERITEM.ItemAmountGross,
        FACT_SALESORDERITEM.SalesOrderItemIdNumHash,
        FACT_SALESORDERITEM.ExecProductChildIdNumHash
FROM {namespace}.pbi_views_salesorderitem_t FACT_SALESORDERITEM
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_SALESORDERITEM.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_SALESORDERITEM.OrderDateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_SALESORDERITEM.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_SALESORDERITEM.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_SALESORDERITEM.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_SALESORDERITEM.IsON_PROD_PBI = TRUE 
    AND FACT_SALESORDERITEM.OrderStatus IN ('Approved', 'Completed')
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    -- widget specific filter
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
GROUP BY 
    {",".join(agg_by_cols) + "," if agg_by_cols else ""}
    FACT_SALESORDERITEM.SalesOrderIdNumHash,
    FACT_SALESORDERITEM.ExecProductIdNumHash,
    FACT_SALESORDERITEM.ItemAmountGross,
    FACT_SALESORDERITEM.SalesOrderItemIdNumHash,
    FACT_SALESORDERITEM.ExecProductChildIdNumHash
    ) AS summarized_orders
    {"GROUP BY ALL" if agg_by_cols else ""}
""",
        "unique_msl_visits": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN FACT_DISTRIBUTION.country <> 'BE' AND  FACT_DISTRIBUTION.IsMSL = 1 THEN concat(FACT_DISTRIBUTION.ExecAccountIdNumHash, FACT_DISTRIBUTION.DateKey) END) +
                COUNT(DISTINCT CASE WHEN FACT_DISTRIBUTION.country = 'BE' AND  FACT_DISTRIBUTION.IsMSL = 1 THEN concat(FACT_DISTRIBUTION.AccountExternalId14NumHash, FACT_DISTRIBUTION.DateKey) END) AS unique_msl_visits
FROM {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_DISTRIBUTION.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
    """,
        "unique_customer_visits": f"""
SELECT 
    {"DIM_CYCLE.cyclename_ext," if "cyclename_ext" in agg_by_cols else ""}
    {"DIM_ACCOUNT.Classification," if "Classification" in agg_by_cols else ""}
    {"DIM_SALESREP.AreaManager," if "AreaManager" in agg_by_cols else ""}
    COUNT(DISTINCT CASE WHEN FACT_DISTRIBUTION.country <> 'BE' THEN DIM_ACCOUNT.AccountIdNumHash END) +
                COUNT(DISTINCT CASE WHEN FACT_DISTRIBUTION.country = 'BE' THEN DIM_ACCOUNT.AccountIdNumHash END) AS unique_customer_visits
FROM {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
    LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
        ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
    LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
        ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
    LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
        ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
    LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
        ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
    LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
        ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    FACT_DISTRIBUTION.IsON_PROD_PBI = TRUE
    --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
    AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
    AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
    AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
    AND DIM_SALESREP.ManualTeamOverride IS NULL
    AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
    AND DIM_DATE.Year = {year}
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
{"GROUP BY ALL" if agg_by_cols else ""}
    """,
        "sellin_distribution_msl_percentage": f"""
-- Step 1: Aggregate FACT_DISTRIBUTION
WITH Aggregated_Distribution AS (
    SELECT
        FACT_DISTRIBUTION.ExecAccountIdNumHash AS account_id,
        FACT_DISTRIBUTION.ExecProductIdNumHash AS product_id,
        MAX(isMSL) AS MAX_MSL
    FROM {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
        LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
            ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
        LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
            ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
        LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
            ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
        LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
            ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
        LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
            ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
    WHERE 
        FACT_DISTRIBUTION.IsON_PROD_PBI = TRUE
        --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
        AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
        AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
        AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
        AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
        AND DIM_SALESREP.ManualTeamOverride IS NULL
        AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
        AND DIM_DATE.Year = {year}
        AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
        {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    GROUP BY  FACT_DISTRIBUTION.ExecAccountIdNumHash,  FACT_DISTRIBUTION.ExecProductIdNumHash
),

-- Step 2: Aggregate FACT_SALESORDERITEM
Aggregated_Sales AS (
    SELECT
        ExecAccountIdNumHash AS account_id,
        ExecProductIdNumHash AS product_id,
        SUM(ItemAmountNet) AS TotalSales
    FROM {namespace}.pbi_views_salesorderitem_t
    WHERE 
        IsON_PROD_PBI = TRUE
    GROUP BY ExecAccountIdNumHash, ExecProductIdNumHash
),

-- Step 3: Count rows for both conditions
Filtered_Sales AS (
    SELECT COUNT(*) AS a
    FROM 
        Aggregated_Distribution d
    JOIN Aggregated_Sales s 
        ON d.account_id = s.account_id AND d.product_id = s.product_id
    WHERE 
        d.MAX_MSL > 0 AND s.TotalSales > 0
),

Filtered_Distribution AS (
    SELECT COUNT(*) AS b
    FROM 
        Aggregated_Distribution
    WHERE 
        MAX_MSL > 0
)

-- Step 4: Calculate the final percentage
SELECT 
    COALESCE(a, 0) AS numerator,
    COALESCE(b, 1) AS denominator, -- Avoid division by zero
    COALESCE(a * 1.0 / NULLIF(b, 0), 0) AS SellIn_Distribution_MSL_Percentage
FROM Filtered_Sales, Filtered_Distribution
        """,
        "percentage_stock_distribution_MSL": f"""
   WITH FACT AS(
        SELECT 
            FACT_DISTRIBUTION.ExecAccountIdNumHash, 
            FACT_DISTRIBUTION.ExecProductIdNumHash, 
            DIM_DATE.Month, 
            FACT_DISTRIBUTION.IsMSL,
            FACT_DISTRIBUTION.MSLInStock 
        FROM {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
            LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
                ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
            LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
                ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
            LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
                ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
            LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
                ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
            LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
                ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
        WHERE 
            FACT_DISTRIBUTION.IsON_PROD_PBI = TRUE
            --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
            AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
            AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
            AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
            AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
            AND DIM_SALESREP.ManualTeamOverride IS NULL
            AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
            AND DIM_DATE.Year = {year}
            AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
            {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    ),
    Numerator AS (
        SELECT count(*) as num
        FROM FACT
        WHERE
            IsMSL > 0 AND
		    MSLInStock > 0 AND
		    month = {latest_selected_month}
    ),
    Denominator AS (
        SELECT count(*) as den
        FROM FACT
        WHERE
            IsMSL > 0 AND
		    month = {latest_selected_month}
    )
    SELECT 
        Round(((Numerator.num * 1.0) / nullIf(Denominator.den,0)), 2) * 100 as percentage_stock_distribution_MSL
    FROM Numerator, Denominator   
    """,
        "percentage_visible_msl": f"""
   WITH FACT AS(
        SELECT 
            FACT_DISTRIBUTION.ExecAccountIdNumHash, 
            FACT_DISTRIBUTION.ExecProductIdNumHash, 
            DIM_DATE.Month, 
            FACT_DISTRIBUTION.IsMSL,
            FACT_DISTRIBUTION.Facings 

        FROM {namespace}.pbi_views_distributionaudit_t FACT_DISTRIBUTION
            LEFT JOIN {namespace}.pbi_views_dates DIM_DATE 
                ON FACT_DISTRIBUTION.DateKey = DIM_DATE.DateKey
            LEFT JOIN {namespace}.pbi_views_account_t DIM_ACCOUNT 
                ON FACT_DISTRIBUTION.ExecAccountIdNumHash = DIM_ACCOUNT.ExecAccountIdNumHash
            LEFT JOIN {namespace}.pbi_views_cycle_t DIM_CYCLE 
                ON FACT_DISTRIBUTION.CycleIdNumHash = DIM_CYCLE.CycleIdNumHash
            LEFT JOIN {namespace}.pbi_views_salesrep_t DIM_SALESREP 
                ON FACT_DISTRIBUTION.SalesRepIdNumHash = DIM_SALESREP.SalesRepIdNumHash
            LEFT JOIN {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
                ON FACT_DISTRIBUTION.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
        WHERE 
            FACT_DISTRIBUTION.IsON_PROD_PBI = TRUE
            --AND DIM_ACCOUNT.ExternalId1 NOT IN ('IT15240741007') 
            AND DIM_ACCOUNT.IsON_PROD_PBI = TRUE
            AND DIM_SALESREP.Channel = 'Pharmacy' AND DIM_SALESREP.IsON_PROD_PBI = TRUE
            AND DIM_SALESREP.SalesRepProfile = 'Sales Rep'
            AND DIM_SALESREP.lvl_1 NOT IN ('MONICA (SV3) ORIGHI', 'RITA (SV3) BRIANCESCO')
            AND DIM_SALESREP.ManualTeamOverride IS NULL
            AND DIM_SALESREP.SalesRep_Default_ForIT = '1'
            AND DIM_DATE.Year = {year}
            AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
            {"AND DIM_DATE.MonthName IN (" + ",".join([f"'{m}'" for m in months]) + ")" if months else ""}
    ),
    Numerator AS (
        SELECT count(*) as num
        FROM FACT
        WHERE
            IsMSL > 0 AND
		    facings > 0 AND
		    month = {latest_selected_month}
    ),
    Denominator AS (
        SELECT count(*) as den
        FROM FACT
        WHERE
            IsMSL > 0 AND
		    month = {latest_selected_month}
    )
    SELECT 
        Round(((Numerator.num * 1.0) / nullIf(Denominator.den,0)), 2) * 100 as percentage_visible_msl
    FROM Numerator, Denominator   
""",
        "frequency_target": f"""
WITH cycle_days AS (
    SELECT
        cycleId,
        cyclename_ext,
        DATEDIFF(
            COALESCE(EndDate, MAKE_DATE(YEAR(CURRENT_DATE()), 12, 31)),
            COALESCE(StartDate, MAKE_DATE(YEAR(CURRENT_DATE()), 1, 1))
        ) AS CycleDays,
        StartDate,
        EndDate
    FROM
        {namespace}.pbi_views_cycle_t
    WHERE
        (EndDate IS NOT NULL OR StartDate IS NOT NULL)
),
selected_days AS (
    SELECT
        COUNT(*) AS SelectedDays
    FROM
        {namespace}.pbi_views_dates
),
percentage_of_cycle AS (
    SELECT 
        cycle_days.*,  
        LEAST(ROUND((SelectedDays * 1.0) / CycleDays, 2), 1) AS percentage_of_cycle
    FROM 
        cycle_days
    CROSS JOIN 
        selected_days
)
SELECT
    {"FACT_CycleTarget.Segment," if "Classification" in agg_by_cols else ""}
    percentage_of_cycle.cyclename_ext,
    SUM(FACT_CycleTarget.Value * percentage_of_cycle.percentage_of_cycle) AS frequency_target
FROM 
    FACT_CycleTarget
JOIN 
    percentage_of_cycle 
    ON FACT_CycleTarget.cycleId = percentage_of_cycle.cycleId
LEFT JOIN 
    {namespace}.pbi_views_countrypartitions DIM_COUNTRYPARTITIONS 
    ON FACT_CycleTarget.PartitionCode = DIM_COUNTRYPARTITIONS.PartitionCode
WHERE 
    StartDate <= DATE('{year}-12-31')
    AND EndDate >= DATE('{year}-01-01')
    AND DIM_COUNTRYPARTITIONS.CountryName = '{country}'
    AND FACT_CycleTarget.Type = 'Frequency'
GROUP BY 
    {"FACT_CycleTarget.Segment," if "Classification" in agg_by_cols else ""}
    percentage_of_cycle.cyclename_ext
""",
    }

    derived_kpi_queries = {
        "coverage_vs_universe": f"""
    WITH account_visited_definition AS (
        {kpi_definitions["account_visited"]}
    ),
    universe_definition AS (
        {kpi_definitions["universe"]}
    )
    SELECT 
        COALESCE(account_visited / NULLIF(universe, 0), 0) AS coverage_vs_universe
    FROM account_visited_definition, universe_definition
    """,
        "visits_per_day": f"""
    WITH unique_visits_definition AS (
        {kpi_definitions["unique_visits"]}
    ),
    days_in_field_definition AS (
        {kpi_definitions["days_in_field"]}
    )
    SELECT 
        CASE WHEN days_in_field != 0 THEN unique_visits / days_in_field ELSE 0 END AS visits_per_day
    FROM unique_visits_definition, days_in_field_definition
    """,
        "frequency": f"""
    WITH unique_visits_definition AS (
        {kpi_definitions["unique_visits"]}
    ),
    account_visited_definition AS (
        {kpi_definitions["account_visited"]}
    )
    SELECT 
        CASE WHEN account_visited != 0 THEN unique_visits / account_visited ELSE 0 END AS frequency
    FROM unique_visits_definition, account_visited_definition
    """,
        "percentage_detailed_calls": f"""
    WITH detailed_visits_definition AS (
        {kpi_definitions["detailed_visits"]}
    ),
    unique_visits_definition AS (
        {kpi_definitions["unique_visits"]}
    )
    SELECT 
        CASE WHEN unique_visits != 0 THEN 100 * detailed_visits / unique_visits ELSE 0 END AS percentage_detailed_calls
    FROM detailed_visits_definition, unique_visits_definition
    """,
        "percentage_strike_rate": f"""
    WITH visits_with_orders_definition AS (
        {kpi_definitions["visits_with_orders"]}
    ),
    unique_visits_definition AS (
        {kpi_definitions["unique_visits"]}
    )
    SELECT 
        CASE WHEN unique_visits != 0 THEN 100 * visits_with_orders / unique_visits ELSE 0 END AS percentage_strike_rate
    FROM visits_with_orders_definition, unique_visits_definition
    """,
        "percentage_customers_with_orders": f"""
    WITH customers_with_orders_definition AS (
        {kpi_definitions["customers_with_orders"]}
    ),
    account_visited_definition AS (
        {kpi_definitions["account_visited"]}
    )
    SELECT 
        CASE WHEN account_visited != 0 THEN 100 * customers_with_orders / account_visited ELSE 0 END AS percentage_customers_with_orders
    FROM customers_with_orders_definition, account_visited_definition
    """,
        "percentage_detailed_visits": f"""
    WITH detailed_visits_definition AS (
        {kpi_definitions["detailed_visits"]}
    ),
    unique_visits_definition AS (
        {kpi_definitions["unique_visits"]}
    )
    SELECT 
        CASE WHEN unique_visits != 0 THEN 100 * detailed_visits / unique_visits ELSE 0 END AS percentage_detailed_visits
    FROM detailed_visits_definition, unique_visits_definition
    """,
        "percentage_visited_customers_with_orders": f"""
    WITH customers_with_orders_definition AS (
        {kpi_definitions["customers_with_orders"]}
    ),
    account_visited_definition AS (
        {kpi_definitions["account_visited"]}
    )
    SELECT 
        CASE WHEN account_visited != 0 THEN 100 * customers_with_orders / account_visited ELSE 0 END AS percentage_visited_customers_with_orders
    FROM customers_with_orders_definition, account_visited_definition
    """,
        "percentage_customers_with_detailing": f"""
    WITH customers_with_detailing_definition AS (
        {kpi_definitions["customers_with_detailing"]}
    ),
    account_visited_definition AS (
        {kpi_definitions["account_visited"]}
    )
    SELECT 
        CASE WHEN account_visited != 0 THEN 100 * customers_with_detailing / account_visited ELSE 0 END AS percentage_customers_with_detailing
    FROM customers_with_detailing_definition, account_visited_definition
    """,
        "percentage_average_detailing_duration": f"""
    WITH total_detailing_duration_min_definition AS (
        {kpi_definitions["total_detailing_duration_min"]}
    ),
    detailings_definition AS (
        {kpi_definitions["detailings"]}
    )
    SELECT 
        CASE WHEN detailings != 0 THEN 100 * total_detailing_duration_min / detailings ELSE 0 END AS percentage_average_detailing_duration
    FROM total_detailing_duration_min_definition, detailings_definition
    """,
        "percentage_discount": f"""
    WITH orders_net_definition AS (
        {kpi_definitions["orders_net"]}
    ),
    orders_gross_definition AS (
        {kpi_definitions["orders_gross"]}
    )
    SELECT 
        CASE WHEN orders_gross != 0 THEN 100 * (orders_gross - orders_net) / orders_gross ELSE 0 END AS 
        percentage_discount
    FROM orders_net_definition, orders_gross_definition
    """,
        "percentage_visits_with_msl_check": f"""
    WITH unique_visits_definition AS (
        {kpi_definitions["unique_visits"]}
    ),
    unique_msl_visits_definition AS (
        {kpi_definitions["unique_msl_visits"]}
    )
    SELECT 
        CASE WHEN unique_visits != 0 THEN 100 * round ((unique_msl_visits * 1.0) / unique_visits, 2) ELSE 0 END AS 
        percentage_visits_with_msl_check
    FROM unique_visits_definition, unique_msl_visits_definition
    """,
        "percentage_customers_with_msl_check": f"""
    WITH universe_definition AS (
        {kpi_definitions["universe"]}
    ),
    unique_customer_visits_definition AS (
        {kpi_definitions["unique_customer_visits"]}
    )
    SELECT 
        CASE WHEN universe != 0 THEN 100 * round ((unique_customer_visits * 1.0) / universe, 2) ELSE 0 END AS 
        percentage_customers_with_msl_check
    FROM universe_definition, unique_customer_visits_definition
    """,
    }
    kpi_definitions.update(derived_kpi_queries)

    if not user_requested_kpis:
        user_requested_kpis = list(kpi_definitions.keys())

    for kpi in user_requested_kpis:
        query_without_blanks = "\n".join(
            line for line in kpi_definitions[kpi].splitlines() if line.strip()
        )
        required_kpi_definitions[kpi] = query_without_blanks
        print(f"SQL QUERY that can be used to derive kpi: {kpi}\n")
        print(query_without_blanks)
        print("----------------------------------------")

    return required_kpi_definitions
