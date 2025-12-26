merge into $environment.sales_pharma_cockpit_gold.mart_cycle as tgt
using (
  select CycleId
         , CycleSrcId
         , EndDate
         , StartDate
         , Country
         , Source
         , Channel
         , Channel_LOV
         , CreatedDate
         , CycleDescription
         , RouteType
         , CycleName
         , ExternalId
         , OverReachedThreshold
         , Status
         , Status_LOV
         , UnderReachedThreshold
         , ETLDate
         , IsDeleted
         , EditedByApp
         , LastModifiedDate
         , SourceFile
         , DQ
         , DQR
  from staging_cycle
  where Country in $countries
  ) as src
on tgt.CycleId  =  src.CycleId
and tgt.Source  =  'Newspage_PH'
and tgt.Country in $countries
and tgt.Country = src.Country
when matched then update set
    TGT.CycleId = SRC.CycleId,
    TGT.CycleSrcId = SRC.CycleSrcId,
    TGT.Country = SRC.Country,
	--TGT.Channel = SRC.Channel,
    TGT.RouteType = SRC.RouteType,
	TGT.Channel_LOV = SRC.Channel_LOV,
    TGT.Source = SRC.Source,
    TGT.SourceFile = SRC.SourceFile,
    TGT.IsDeleted = SRC.IsDeleted,
    TGT.CreatedDate = SRC.CreatedDate,
    TGT.LastModifiedDate = SRC.LastModifiedDate,
    TGT.ETLDate = SRC.ETLDate,
    TGT.CycleName = SRC.CycleName,
    TGT.CycleDescription = SRC.CycleDescription,
    TGT.Status_LOV = SRC.Status_LOV,
    TGT.ExternalId = SRC.ExternalId,
    TGT.StartDate = SRC.StartDate,
    TGT.EndDate = SRC.EndDate,
    TGT.OverReachedThreshold = SRC.OverReachedThreshold,
    TGT.UnderReachedThreshold = SRC.UnderReachedThreshold,
    TGT.EditedByApp = SRC.EditedByApp
when not matched then insert (
    CycleId,
    CycleSrcId,
    Country,
	Channel,
	Channel_LOV,
    Source,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    CycleName,
    CycleDescription,
    RouteType,
    Status_LOV,
    ExternalId,
    StartDate,
    EndDate,
    OverReachedThreshold,
    UnderReachedThreshold,
    EditedByApp,
    DQ,
    DQR)
values (
    SRC.CycleId,
    SRC.CycleSrcId,
    SRC.Country,
	SRC.Channel,
	SRC.Channel_LOV,
    SRC.Source,
    SRC.SourceFile,
    SRC.IsDeleted,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CycleName,
    SRC.CycleDescription,
    SRC.RouteType,
    SRC.Status_LOV,
    SRC.ExternalId,
    SRC.StartDate,
    SRC.EndDate,
    SRC.OverReachedThreshold,
    SRC.UnderReachedThreshold,
    SRC.EditedByApp,
	SRC.DQ,
	SRC.DQR)
