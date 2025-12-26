
MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CyclePlanTarget as TRG
USING 

staging_cycleplantarget
AS SRC
ON TRG.CyclePlanTargetSrcId= SRC.CyclePlanTargetSrcId and TRG.Source='Veeva' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
ETLDate=SRC.ETLDate,
Source=SRC.Source,
SourceFile=SRC.SourceFile,
CyclePlanTargetId=SRC.CyclePlanTargetId,
CyclePlanTargetSrcId=SRC.CyclePlanTargetSrcId,
CyclePlanId=SRC.CyclePlanId,
CyclePlanSrcId=SRC.CyclePlanSrcId,
ExecAccountId=SRC.ExecAccountId,
ExecAccountSrcId=SRC.ExecAccountSrcId,
IsDeleted=SRC.IsDeleted,
Country=SRC.Country,
Status=SRC.Status,
Segmentation_LOV=SRC.Segmentation_LOV,
Segmentation=SRC.Segmentation,
Address=SRC.Address,
ChannelInteractionsMax=SRC.ChannelInteractionsMax,
ChannelInteractionsGoal=SRC.ChannelInteractionsGoal,
ChannelInteractionsEarned=SRC.ChannelInteractionsEarned,
ChannelInteractionsRemaining=SRC.ChannelInteractionsRemaining,
ChannelInteractionsActual=SRC.ChannelInteractionsActual,
ChannelAttainment=SRC.ChannelAttainment,
ChannelStatus=SRC.ChannelStatus,
ProductInteractionsGoal=SRC.ProductInteractionsGoal,
ProductInteractionsEarned=SRC.ProductInteractionsEarned,
ProductAttainment=SRC.ProductAttainment,
ProductStatus=SRC.ProductStatus,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
DQ=NULL,
DQR=NULL,
ExternalId= SRC.ExternalId

WHEN NOT MATCHED
THEN INSERT 
    (
ETLDate,
Source,
SourceFile,
CyclePlanTargetId,
CyclePlanTargetSrcId,
CyclePlanId,
CyclePlanSrcId,
ExecAccountId,
ExecAccountSrcId,
IsDeleted,
Country,
Status,
Segmentation_LOV,
Segmentation,
Address,
ChannelInteractionsMax,
ChannelInteractionsGoal,
ChannelInteractionsEarned,
ChannelInteractionsRemaining,
ChannelInteractionsActual,
ChannelAttainment,
ChannelStatus,
ProductInteractionsGoal,
ProductInteractionsEarned,
ProductAttainment,
ProductStatus,
CreatedDate,
LastModifiedDate,
DQ,
DQR,
ExternalId
)
VALUES
    (
SRC.ETLDate,
SRC.Source,
SRC.SourceFile,
SRC.CyclePlanTargetId,
SRC.CyclePlanTargetSrcId,
SRC.CyclePlanId,
SRC.CyclePlanSrcId,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.IsDeleted,
SRC.Country,
SRC.Status,
SRC.Segmentation_LOV,
SRC.Segmentation,
SRC.Address,
SRC.ChannelInteractionsMax,
SRC.ChannelInteractionsGoal,
SRC.ChannelInteractionsEarned,
SRC.ChannelInteractionsRemaining,
SRC.ChannelInteractionsActual,
SRC.ChannelAttainment,
SRC.ChannelStatus,
SRC.ProductInteractionsGoal,
SRC.ProductInteractionsEarned,
SRC.ProductAttainment,
SRC.ProductStatus,
SRC.CreatedDate,
SRC.LastModifiedDate,
null,
null,
SRC.ExternalId
)
	














