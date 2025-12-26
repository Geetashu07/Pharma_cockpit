MERGE INTO $environment.KeyAccountTactic TGT
USING staging_keyaccounttactic as SRC
ON TGT.KeyAccountTacticSrcId = SRC.KeyAccountTacticSrcId
    and TGT.Source='$source'
    and TGT.Country in $countries
    and TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.KeyAccountTacticId = SRC.KeyAccountTacticId,
TGT.KeyAccountTacticSrcId = SRC.KeyAccountTacticSrcId,
TGT.SalesRepId = SRC.SalesRepId,
TGT.SalesRepSrcId = SRC.SalesRepSrcId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.KeyAccountTacticName = SRC.KeyAccountTacticName,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.ExecAccountId = SRC.ExecAccountId,
TGT.ExecAccountSrcId = SRC.ExecAccountSrcId,
TGT.KeyAccountPlanId = SRC.KeyAccountPlanId,
TGT.KeyAccountPlanSrcId = SRC.KeyAccountPlanSrcId,
TGT.KeyAccountPlanTacticId = SRC.KeyAccountPlanTacticId,
TGT.KeyAccountPlanTacticSrcId = SRC.KeyAccountPlanTacticSrcId,
TGT.CompleteFlag = SRC.CompleteFlag,
TGT.Description = SRC.Description,
TGT.ProductStrategy = SRC.ProductStrategy,
TGT.Type = SRC.Type,
TGT.ProductTactic = SRC.ProductTactic,
TGT.RecordType = SRC.RecordType,
TGT.SourceFile = SRC.SourceFile,
TGT.ETLDate = SRC.ETLDate,
TGT.Source = SRC.Source,
TGT.Country = SRC.Country,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR

WHEN NOT MATCHED THEN
INSERT
(
TGT.KeyAccountTacticId,
TGT.KeyAccountTacticSrcId,
TGT.SalesRepId,
TGT.SalesRepSrcId,
TGT.IsDeleted,
TGT.KeyAccountTacticName,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.ExecAccountId,
TGT.ExecAccountSrcId,
TGT.KeyAccountPlanId,
TGT.KeyAccountPlanSrcId,
TGT.KeyAccountPlanTacticId,
TGT.KeyAccountPlanTacticSrcId,
TGT.CompleteFlag,
TGT.Description,
TGT.ProductStrategy,
TGT.Type,
TGT.ProductTactic,
TGT.RecordType,
TGT.SourceFile,
TGT.ETLDate,
TGT.Source,
TGT.Country,
TGT.DQ,
TGT.DQR
)
VALUES
(
SRC.KeyAccountTacticId,
SRC.KeyAccountTacticSrcId,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.IsDeleted,
SRC.KeyAccountTacticName,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.ExecAccountId,
SRC.ExecAccountSrcId,
SRC.KeyAccountPlanId,
SRC.KeyAccountPlanSrcId,
SRC.KeyAccountPlanTacticId,
SRC.KeyAccountPlanTacticSrcId,
SRC.CompleteFlag,
SRC.Description,
SRC.ProductStrategy,
SRC.Type,
SRC.ProductTactic,
SRC.RecordType,
SRC.SourceFile,
SRC.ETLDate,
SRC.Source,
SRC.Country,
SRC.DQ,
SRC.DQR
)