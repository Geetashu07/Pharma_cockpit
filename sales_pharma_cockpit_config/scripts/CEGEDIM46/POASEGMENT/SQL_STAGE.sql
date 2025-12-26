CREATE OR REPLACE TEMPORARY VIEW staging_cyclePlanTarget AS 
SELECT 
       CURRENT_TIMESTAMP() AS ETLDate,
       "Cegedim 46 File" AS Source,
       t2.Source_Filename AS SourceFile,
       CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country), t1.XREF_FACT_DIM_KEY) AS CyclePlanTargetId,
       t1.XREF_FACT_DIM_KEY AS CyclePlanTargetSrcId,
       CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country), t2.ALIGNMENT_ID, t2.PERIOD_ID) AS CyclePlanId,
       CONCAT_WS("_", t2.ALIGNMENT_ID, t2.PERIOD_ID) AS CyclePlanSrcId,
       CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country), 'HC_OTLT',t1.TENANT_ID, t2.CUSTOMER_ID) AS ExecAccountId,
       CONCAT_WS('_','HC_OTLT',t1.TENANT_ID, t2.CUSTOMER_ID) AS ExecAccountSrcId,
       false AS isDeleted,
       COALESCE(t3.country, t4.country) AS country,
       t2.EXECUTION_STATUS AS Status,
       NULL AS Segmentation,
       COALESCE(t3.city, t4.city) AS Address,
       NULL AS ChannelInteractionsMax,
       MEASURE_VALUE AS ChannelInteractionsGoal,
       NULL AS ChannelInteractionsEarned,
       NULL AS ChannelInteractionsRemaining,
       NULL AS ChannelInteractionsActual,
       NULL AS ChannelAttainment,
       NULL AS ChannelStatus,
      NULL AS ProductInteractionsGoal,
      NULL AS ProductInteractionsEarned,
      NULL AS ProductAttainment,
      NULL AS ProductStatus,
      NULL AS CreatedDate,
      t2.DATE_ID AS LastModifiedDate,
      NULL AS DQ,
      NULL AS DQR,
      COALESCE(t3.Classification_LOV, t4.Classification_LOV) AS Segmentation_LOV
FROM dedup_poasegment t1
JOIN  dedup_XREF_FACT_DIM_POASEGMENT  t2 
  ON t1.XREF_FACT_DIM_KEY = t2.XREF_FACT_DIM_KEY
LEFT JOIN 
      (Select  *, row_number() OVER (PARTITION BY (ExecAccountSrcId) ORDER BY (EndDate) DESC) as ROWNUM
      from $environment.sales_pharma_cockpit_gold.mart_account_2 
      where source = "Cegedim 46 File" and country  in $countries) t3
  ON CONCAT_WS('_','HC_OTLT',t1.TENANT_ID, t2.CUSTOMER_ID) = t3.ExecAccountSrcId
  AND t3.ROWNUM=1

LEFT JOIN (
  
Select PersonSrcId, Classification_LOV, city , country,source from (
  Select  row_number() OVER (PARTITION BY (PersonSrcId) ORDER BY (EndDate) DESC) as ROWNUM, 
  PersonSrcId, Classification_LOV, city , country,source
            from $environment.sales_pharma_cockpit_gold.mart_personhistory where source = "Cegedim 46 File" )
            where ROWNUM = 1 
) t4
  ON CONCAT_WS('_','HC_OTLT',t1.TENANT_ID, t2.CUSTOMER_ID) = t4.PersonSrcId
  AND t4.country in $countries
WHERE COALESCE(t3.country, t4.country) IN $countries

;
CREATE OR REPLACE TEMPORARY VIEW staging_cyclePlan AS 

SELECT distinct 
       CURRENT_TIMESTAMP() AS ETLDate,
       "Cegedim 46 File" AS Source,
       t2.Source_Filename AS SourceFile,
       CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country), t2.ALIGNMENT_ID, t2.PERIOD_ID) AS CyclePlanId,
       CONCAT_WS("_", t2.ALIGNMENT_ID, t2.PERIOD_ID) AS CyclePlanSrcId,
       CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country),  t2.PERIOD_ID) AS CycleId,
       t2.PERIOD_ID AS CycleSrcId,
       COALESCE(t3.country, t4.country) AS country,
       CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country),  t2.ALIGNMENT_ID) AS SalesTerritoryId,
       t2.ALIGNMENT_ID AS SalesTerritorySrcId,
       false AS isDeleted,
       t5.StartDate AS startDate,
       t5.EndDate AS EndDate,
       CASE WHEN CURRENT_TIMESTAMP()>t5.EndDate THEN 'Completed'
            WHEN CURRENT_TIMESTAMP()<t5.StartDate THEN 'Planned'
            ELSE 'In progress' 
            END AS Status,
      DATEDIFF(t5.EndDate, t5.StartDate) AS DaysTotal,
      CASE  WHEN CURRENT_TIMESTAMP()>t5.EndDate THEN 0
            WHEN CURRENT_TIMESTAMP()<t5.StartDate THEN DATEDIFF(t5.EndDate, t5.StartDate)
            ELSE DATEDIFF(t5.EndDate, CURRENT_TIMESTAMP()) 
            END AS DaysRemaining,
      CASE WHEN CURRENT_TIMESTAMP()>t5.EndDate THEN 100
            WHEN CURRENT_TIMESTAMP()<t5.StartDate THEN 0
            ELSE ROUND(DATEDIFF(t5.EndDate, CURRENT_TIMESTAMP())*100/DATEDIFF(t5.EndDate, t5.StartDate),1)
            END AS PercentCycleCompleted,
            
            NULL AS ChannelInteractionStatus,
      NULL AS ChannelInteractionsGoal,
      NULL AS ChannelInteractionsEarned,
      NULL AS ChannelInteractionAttainment,
      NULL AS ProductInteractionsGoal,
      NULL AS ProductInteractionsEarned,
      NULL AS ProductInteractionAttainment,
      NULL AS ProductInteractionStatus,
      NULL AS CreatedDate,
      t2.date_inserted AS LastModifiedDate,
      t6.SalesRepId,
      t6.SalesRepSrcId,
      NULL AS ActualCalls,
      NULL AS  TargetedCalls,
      NULL AS  TotalTargets,
      NULL AS  DQ,
      NULL AS  DQR
 
FROM 
      (SELECT ALIGNMENT_ID, 
              PERIOD_ID, 
              --Only one dim key is needed to identify the tenant_id for a given cycle plan
              MIN(XREF_FACT_DIM_KEY) AS XREF_FACT_DIM_KEY,
              --Only one customer id is needed to identify the country column of a given cycle plan
              MIN(CUSTOMER_ID) AS CUSTOMER_ID,
              MIN(tenant_id) AS tenant_id,
              MIN(DATE_ID) AS date_inserted, 
              MIN(Source_Filename) AS Source_Filename
      FROM dedup_XREF_FACT_DIM_POASEGMENT   
      GROUP BY 1,2) t2

LEFT JOIN (--use group by to prevent duplicates in query
            SELECT execaccountsrcid,
                  country
           FROM $environment.sales_pharma_cockpit_gold.mart_account_2
            WHERE country in $countries
                  AND source = "Cegedim 46 File"
           GROUP BY 1,2
           ) t3
  ON CONCAT_WS('_','HC_OTLT',t2.TENANT_ID, t2.CUSTOMER_ID) = t3.execAccountSrcId

LEFT JOIN (--use group by to prevent duplicates in query
            SELECT personsrcid,
                  country
           FROM $environment.sales_pharma_cockpit_gold.mart_person
           WHERE country in $countries
                AND source = "Cegedim 46 File"
           GROUP BY 1,2
           ) t4
  ON CONCAT_WS('_','HC_OTLT',t2.TENANT_ID, t2.CUSTOMER_ID) = t4.PersonSrcId
 
-- LEFT JOIN BELOW SHOWED 100% ref integrity when first testing script
LEFT JOIN  $environment.sales_pharma_cockpit_gold.mart_cycle t5
  ON CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country),  t2.PERIOD_ID) = t5.CycleId
  AND t5.country in $countries
  AND t5.source = "Cegedim 46 File"

-- --LEFT JOIN below did not show 100% ref integrity when developing scripts
-- --join will not be made if dq value of user_territory_history for given salesterritorysrcid that is null or 0
LEFT JOIN $environment.sales_pharma_cockpit_gold.mart_userterritory_2 t6
  ON CONCAT_WS("_","Cegedim", COALESCE(t3.country, t4.country),  t2.ALIGNMENT_ID) = t6.SalesTerritoryId
  AND DATE_FORMAT(t5.StartDate, 'yyyyMMdd') >= t6.StartDate 
  AND DATE_FORMAT(t5.StartDate, 'yyyyMMdd') <= t6.EndDate
  AND t6.source = "Cegedim 46 File"
  AND t6.country in $countries
  AND t6.EndDate > DATE_FORMAT(current_timestamp(), 'yyyyMMdd')

WHERE COALESCE(t3.country, t4.country) IN $countries