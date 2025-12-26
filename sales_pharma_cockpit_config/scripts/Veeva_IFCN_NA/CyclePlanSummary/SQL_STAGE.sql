create or replace temporary view staging_cycleplansummary  as  
select
current_timestamp() AS ETLDate,
cast("Veeva_IFCN_NA" AS STRING) AS Source,
SourceFile,
CyclePlanSummarySrcId,
CyclePlanSrcId,
CycleChannelSrcId,
IsDeleted,
DetailGroupSrcId,
ProductSrcId,
SummaryFor,
cast(InteractionsGoal AS double) AS InteractionsGoal,
cast(InteractionsEarned AS double) AS InteractionsEarned,
cast(Attainment AS double) AS Attainment,
CreatedDate,
LastModifiedDate,
Status
FROM dedup_cycleplansummary

