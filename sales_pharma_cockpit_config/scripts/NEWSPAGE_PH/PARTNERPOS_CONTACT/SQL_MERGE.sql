MERGE INTO
  $environment.sales_pharma_cockpit_gold.mart_accountcontacts AS TGT
USING
  stage_RB01_PARTNERPOS_CONTACT AS SRC
ON
  TGT.ExecAccountId = SRC.ExecAccountId
  AND TGT.OwnerName = SRC.OwnerName
  AND TGT.Source = SRC.Source
  AND TGT.Country = SRC.Country
WHEN MATCHED THEN UPDATE SET
  TGT.ExecAccountId = SRC.ExecAccountId,
  TGT.ExecAccountSrcId = SRC.ExecAccountSrcId,
  TGT.AccountId = SRC.AccountId,
  TGT.AccountSrcId = SRC.AccountSrcId,
  TGT.OwnerName = SRC.OwnerName,
  TGT.PhoneNumber = SRC.PhoneNumber,
  TGT.AdditionalTelNo = SRC.AdditionalTelNo,
  TGT.Position = SRC.Position,
  TGT.Extension = SRC.Extension,
  TGT.FaxNo = SRC.FaxNo,
  TGT.Email = SRC.Email,
  TGT.Workday = SRC.Workday,
  TGT.IsPriorAppointmentRequired = SRC.IsPriorAppointmentRequired,
  TGT.WorkShift = SRC.WorkShift,
  TGT.IsOwner = SRC.IsOwner,
  TGT.Country = SRC.Country,
  TGT.Source = SRC.Source,
  TGT.LastModifiedDate = SRC.LastModifiedDate,
  TGT.ETLDate = SRC.ETLDate,
  TGT.SourceFile = SRC.SourceFile,
  TGT.DQ = SRC.DQ,
  TGT.DQR = SRC.DQR
WHEN NOT MATCHED THEN INSERT (
    ExecAccountId,
    ExecAccountSrcId,
    AccountId,
    AccountSrcId,
    OwnerName,
    PhoneNumber,
    AdditionalTelNo,
    Position,
    Extension,
    FaxNo,
    Email,
    Workday,
    IsPriorAppointmentRequired,
    WorkShift,
    IsOwner,
    Country,
    Source,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    SourceFile,
    DQ,
    DQR
  )
  VALUES (
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.AccountId,
    SRC.AccountSrcId,
    SRC.OwnerName,
    SRC.PhoneNumber,
    SRC.AdditionalTelNo,
    SRC.Position,
    SRC.Extension,
    SRC.FaxNo,
    SRC.Email,
    SRC.Workday,
    SRC.IsPriorAppointmentRequired,
    SRC.WorkShift,
    SRC.IsOwner,
    SRC.Country,
    SRC.Source,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.SourceFile,
    SRC.DQ,
    SRC.DQR
  );