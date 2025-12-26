MERGE INTO $environment.KeyAccountTeamMember TGT
USING staging_keyaccountteammember as SRC
ON TGT.KeyAccountTeamMemberSrcId = SRC.KeyAccountTeamMemberSrcId
    and TGT.Source='$source'
    and TGT.Country in $countries
    and TGT.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
TGT.KeyAccountTeamMemberId = SRC.KeyAccountTeamMemberId,
TGT.KeyAccountTeamMemberSrcId = SRC.KeyAccountTeamMemberSrcId,
TGT.SalesRepId = SRC.SalesRepId,
TGT.SalesRepSrcId = SRC.SalesRepSrcId,
TGT.IsDeleted = SRC.IsDeleted,
TGT.KeyAccountTeamMemberBusinessId = SRC.KeyAccountTeamMemberBusinessId,
TGT.CreatedDate = SRC.CreatedDate,
TGT.LastModifiedDate = SRC.LastModifiedDate,
TGT.KeyAccountPlanId = SRC.KeyAccountPlanId,
TGT.KeyAccountPlanSrcId = SRC.KeyAccountPlanSrcId,
TGT.Role = SRC.Role,
TGT.TeamMemberName = SRC.TeamMemberName,
TGT.TeamMember = SRC.TeamMember,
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
TGT.KeyAccountTeamMemberId,
TGT.KeyAccountTeamMemberSrcId,
TGT.SalesRepId,
TGT.SalesRepSrcId,
TGT.IsDeleted,
TGT.KeyAccountTeamMemberBusinessId,
TGT.CreatedDate,
TGT.LastModifiedDate,
TGT.KeyAccountPlanId,
TGT.KeyAccountPlanSrcId,
TGT.Role,
TGT.TeamMemberName,
TGT.TeamMember,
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
SRC.KeyAccountTeamMemberId,
SRC.KeyAccountTeamMemberSrcId,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.IsDeleted,
SRC.KeyAccountTeamMemberBusinessId,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.KeyAccountPlanId,
SRC.KeyAccountPlanSrcId,
SRC.Role,
SRC.TeamMemberName,
SRC.TeamMember,
SRC.RecordType,
SRC.SourceFile,
SRC.ETLDate,
SRC.Source,
SRC.Country,
SRC.DQ,
SRC.DQR
)