MERGE INTO $environment.KeyAccountPlanTactic TGT
USING staging_keyaccountplantactic as SRC
ON TGT.KeyAccountPlanTacticSrcId = SRC.KeyAccountPlanTacticSrcId
    and TGT.Source='$source'
    and TGT.Country in $countries
    and TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.KeyAccountPlanTacticId = SRC.KeyAccountPlanTacticId,
TGT.KeyAccountPlanTacticSrcId = SRC.KeyAccountPlanTacticSrcId,
TGT.SalesRepId = SRC.SalesRepId,
TGT.SalesRepSrcId = SRC.SalesRepSrcId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.KeyAccountPlanTacticName = SRC.KeyAccountPlanTacticName,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.LastViewedDate = SRC.LastViewedDate,
TGT.LastReferencedDate = SRC.LastReferencedDate,
TGT.KeyAccountPlanId = SRC.KeyAccountPlanId,
TGT.KeyAccountPlanSrcId = SRC.KeyAccountPlanSrcId,
TGT.AccountTacticProgress = SRC.AccountTacticProgress,
TGT.CompletedAccountTactics = SRC.CompletedAccountTactics,
TGT.ExecProductId = SRC.ExecProductId,
TGT.ExecProductSrcId = SRC.ExecProductSrcId,
TGT.Status = SRC.Status,
TGT.TotalAccountTactics = SRC.TotalAccountTactics,
TGT.SourceFile = SRC.SourceFile,
TGT.ETLDate = SRC.ETLDate,
TGT.Source = SRC.Source,
TGT.Country = SRC.Country,
TGT.DQ = SRC.DQ,
TGT.DQR = SRC.DQR

WHEN NOT MATCHED THEN
INSERT
(
TGT.KeyAccountPlanTacticId,
TGT.KeyAccountPlanTacticSrcId,
TGT.SalesRepId,
TGT.SalesRepSrcId,
TGT.IsDeleted,
TGT.KeyAccountPlanTacticName,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.LastViewedDate,
TGT.LastReferencedDate,
TGT.KeyAccountPlanId,
TGT.KeyAccountPlanSrcId,
TGT.AccountTacticProgress,
TGT.CompletedAccountTactics,
TGT.ExecProductId,
TGT.ExecProductSrcId,
TGT.Status,
TGT.TotalAccountTactics,
TGT.SourceFile,
TGT.ETLDate,
TGT.Source,
TGT.Country,
TGT.DQ,
TGT.DQR
)
VALUES
(
SRC.KeyAccountPlanTacticId,
SRC.KeyAccountPlanTacticSrcId,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.IsDeleted,
SRC.KeyAccountPlanTacticName,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.LastViewedDate,
SRC.LastReferencedDate,
SRC.KeyAccountPlanId,
SRC.KeyAccountPlanSrcId,
SRC.AccountTacticProgress,
SRC.CompletedAccountTactics,
SRC.ExecProductId,
SRC.ExecProductSrcId,
SRC.Status,
SRC.TotalAccountTactics,
SRC.SourceFile,
SRC.ETLDate,
SRC.Source,
SRC.Country,
SRC.DQ,
SRC.DQR
)