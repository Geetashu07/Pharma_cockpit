merge into $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory as tgt using
    (select
        fact.TOTId,
        fact.TOTSrcId,
        fact.SalesRepId,
        fact.SalesRepSrcId,
        fact.TimeOffDate,
        fact.TimeOffDateKey,
        fact.Country,
        fact.Source,
        fact.SourceFile,
        fact.IsDeleted,
        fact.CreatedDate,
        fact.LastModifiedDate,
        fact.ETLDate,
        dim.ReasonCode,
        dim.ReasonDesc as ReasonDesc_LOV,
        fact.TimeOffDesc,
        fact.TimeOffDuration,
        fact.HoursOff,
        fact.Comment
    from staging_FACT_IMSHC_PLANNER fact
    left join staging_DIM_IMSHC_PLANNER dim on fact.TOTSrcId = dim.TOTSrcId
    where country is not null
) as src
on 
    tgt.TOTId = src.TOTId and 
    tgt.source = 'Cegedim 46 File' and 
    SRC.Country = TGT.Country and 
    tgt.Country in $countries

when matched then update set
    TGT.TOTId = SRC.TOTId,
    TGT.TOTSrcId = SRC.TOTSrcId,
    TGT.SalesRepId = SRC.SalesRepId,
    TGT.SalesRepSrcId = SRC.SalesRepSrcId,
    TGT.TimeOffDate = SRC.TimeOffDate,
    TGT.TimeOffDateKey = SRC.TimeOffDateKey,
    TGT.Country = SRC.Country,
    TGT.Source = SRC.Source,
    TGT.SourceFile = SRC.SourceFile,
    TGT.IsDeleted = SRC.IsDeleted,
    TGT.CreatedDate = SRC.CreatedDate,
    TGT.LastModifiedDate = SRC.LastModifiedDate,
    TGT.ETLDate = SRC.ETLDate,
    TGT.ReasonCode = SRC.ReasonCode,
    TGT.ReasonDesc_LOV = SRC.ReasonDesc_LOV,
    TGT.TimeOffDesc = SRC.TimeOffDesc,
    TGT.HoursOff = SRC.HoursOff,
    TGT.TimeOffDuration = SRC.TimeOffDuration,
    TGT.Comment = SRC.Comment
when not matched then insert (
    TOTId,
    TOTSrcId,
    SalesRepId,
    SalesRepSrcId,
    TimeOffDate,
    TimeOffDateKey,
    Country,
    Source,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    ReasonCode,
    ReasonDesc_LOV,
    TimeOffDesc,
    TimeOffDuration,
    HoursOff, 
    Comment,
    DQ,
    DQR)
values (
    SRC.TOTId,
    SRC.TOTSrcId,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.TimeOffDate,
    SRC.TimeOffDateKey,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.IsDeleted,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.ReasonCode,
    SRC.ReasonDesc_LOV,
    SRC.TimeOffDesc,
    SRC.TimeOffDuration,
    SRC.HoursOff,
    SRC.Comment,
    null,
    null)
    ;
    
    merge into $environment.sales_pharma_cockpit_gold.mart_TimeOffTerritory as TGT using ( select * from staging_FACT_IMSHC_PLANNER_deleted) SRC
    on 
    TGT.TOTSrcId = SRC.PLANNER_KEY AND 
    TGT.Country IN $countries AND 
    TGT.Source = 'Cegedim 46 File' 
    when matched then update set
    TGT.isDeleted = True