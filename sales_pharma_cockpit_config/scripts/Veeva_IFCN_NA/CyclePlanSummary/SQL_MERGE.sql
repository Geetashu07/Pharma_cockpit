MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CyclePlanSummary as TRG
USING 
(Select s.*,concat("Veeva_IFCN_NA_",c.Country,"_",s.CyclePlanSummarySrcId) AS CyclePlanSummaryId,concat("Veeva_IFCN_NA_",c.Country,"_",s.CyclePlanSrcId) AS CyclePlanId,concat("Veeva_IFCN_NA_",c.Country,"_",s.CycleChannelSrcId) AS CycleChannelId,concat("Veeva_IFCN_NA_",c.Country,"_",s.DetailGroupSrcId) AS DetailGroupId,concat("Veeva_IFCN_NA_",c.Country,"_",s.ProductSrcId) AS ProductId,c.Country from
staging_cycleplansummary as s join $environment.sales_pharma_cockpit_gold.mart_CyclePlan as c on s.CyclePlanSrcId=c.CyclePlanSrcId and c.Source = 'Veeva_IFCN_NA' and c.Country in $countries)
AS SRC
ON TRG.CyclePlanSummarySrcId= SRC.CyclePlanSummarySrcId and TRG.Source='Veeva_IFCN_NA' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CyclePlanSummaryId=SRC.CyclePlanSummaryId,
CyclePlanSummarySrcId=SRC.CyclePlanSummarySrcId,
CyclePlanId=SRC.CyclePlanId,
CyclePlanSrcId=SRC.CyclePlanSrcId,
CycleChannelId=SRC.CycleChannelId,
CycleChannelSrcId=SRC.CycleChannelSrcId,
IsDeleted=SRC.IsDeleted,
Country=SRC.Country,
DetailGroupId=SRC.DetailGroupId,
DetailGroupSrcId=SRC.DetailGroupSrcId,
ProductId=SRC.ProductId,
ProductSrcId=SRC.ProductSrcId,
SummaryFor=SRC.SummaryFor,
InteractionsGoal=SRC.InteractionsGoal,
InteractionsEarned=SRC.InteractionsEarned,
Attainment=SRC.Attainment,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
Status=SRC.Status,
DQ=NULL,
DQR=NULL

WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CyclePlanSummaryId,
CyclePlanSummarySrcId,
CyclePlanId,
CyclePlanSrcId,
CycleChannelId,
CycleChannelSrcId,
IsDeleted,
Country,
DetailGroupId,
DetailGroupSrcId,
ProductId,
ProductSrcId,
SummaryFor,
InteractionsGoal,
InteractionsEarned,
Attainment,
CreatedDate,
LastModifiedDate,
Status,
DQ,
DQR
)
VALUES
    (
SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CyclePlanSummaryId,
SRC.CyclePlanSummarySrcId,
SRC.CyclePlanId,
SRC.CyclePlanSrcId,
SRC.CycleChannelId,
SRC.CycleChannelSrcId,
SRC.IsDeleted,
SRC.Country,
SRC.DetailGroupId,
SRC.DetailGroupSrcId,
SRC.ProductId,
SRC.ProductSrcId,
SRC.SummaryFor,
SRC.InteractionsGoal,
SRC.InteractionsEarned,
SRC.Attainment,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.Status,
null,
null
)
	














