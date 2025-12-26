create or replace temporary view staging_DIM_IMSHC_EVENT_DETAIL_Detailing
AS
select
        FACT.DetailingId,
        FACT.DetailingSrcId,
        FACT.CallAttendeeId,
        FACT.CallAttendeeSrcId,
        FACT.ActivityDate,
        FACT.ActivityDateKey,
        FACT.ExecPersonId,
        FACT.ExecPersonSrcId,
        FACT.ExecProductId,
        FACT.ExecProductSrcId,
        FACT.SalesRepId,
        FACT.SalesRepSrcId,
        FACT.SalesTerritoryId,
        FACT.SalesTerritorySrcId,
        FACT.CycleId,
        FACT.CycleSrcId,
        FACT.Country,
        FACT.Source,
        FACT.SourceFile,
        FACT.IsDeleted,
        FACT.CreatedDate,
        FACT.LastModifiedDate,
        FACT.ETLDate,
        FACT.PresentationId,
        FACT.DetailingCount,
        FACT.DetailingSeconds,
        FACT.PeriodId,
        FACT.PeriodSrcId,
        FACT.NumHCPDetailed,
        FACT.DetailType_LOV,
        FACT.DetailType,
        FACT.DetailPriority_LOV,
        FACT.DetailPriority,
        FACT.IsParentCall,
        FACT.DetailWeighting,
        FACT.ExecProductGroupSrcId
    from staging_FACT_IMSHC_EVENT_DETAIL FACT 
    WHERE FACT.Country IN $countries ;


merge into $environment.sales_pharma_cockpit_gold.mart_detailing as TGT
using
    staging_DIM_IMSHC_EVENT_DETAIL_Detailing AS SRC
ON 
	SRC.DetailingId = TGT.DetailingId and 
    TGT.Source = 'Cegedim 46 File' and 
    SRC.Country = TGT.Country and 
    TGT.Country IN $countries
when matched then update set
    TGT.DetailingId = SRC.DetailingId,
    TGT.DetailingSrcId = SRC.DetailingSrcId,
    TGT.CallAttendeeId = SRC.CallAttendeeId,
    TGT.CallAttendeeSrcId = SRC.CallAttendeeSrcId,
    TGT.ActivityDate = SRC.ActivityDate,
    TGT.ActivityDateKey = SRC.ActivityDateKey,
    TGT.ExecProductId = SRC.ExecProductId,
    TGT.ExecProductSrcId = SRC.ExecProductSrcId,
    TGT.SalesRepId = SRC.SalesRepId,
    TGT.SalesRepSrcId = SRC.SalesRepSrcId,
    TGT.SalesTerritoryId = SRC.SalesTerritoryId,
    TGT.SalesTerritorySrcId = SRC.SalesTerritorySrcId,  
    TGT.Country = SRC.Country,
    TGT.Source = SRC.Source,
    TGT.SourceFile = SRC.SourceFile,
    TGT.IsDeleted = SRC.IsDeleted,
    TGT.CreatedDate = SRC.CreatedDate,
    TGT.LastModifiedDate = SRC.LastModifiedDate,
    TGT.ETLDate = SRC.ETLDate,
    TGT.PresentationId = SRC.PresentationId,
    TGT.DetailingCount = SRC.DetailingCount,
    TGT.DetailingSeconds = SRC.DetailingSeconds,
    TGT.DetailType_LOV= SRC.DetailType_LOV,
    TGT.DetailPriority_LOV= SRC.DetailPriority_LOV,
    TGT.IsParentCall= SRC.IsParentCall,
    TGT.DetailWeighting= SRC.DetailWeighting,
    TGT.ExecProductGroupSrcId= SRC.ExecProductGroupSrcId    
when not matched then insert (
    DetailingId,
    DetailingSrcId,
    Country,
    Source,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    CallAttendeeId,
    CallAttendeeSrcId,
    ActivityDate,
    ActivityDateKey,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    PresentationId,
    DetailingCount,
    DetailingSeconds,
    DetailType_LOV,
    DetailPriority_LOV,
    IsParentCall,
    DetailWeighting,
    ExecProductGroupSrcId,
    ETLDate,
    DetailType,
    DetailPriority,
    DQ,
    DQR
    )
values (
    SRC.DetailingId,
    SRC.DetailingSrcId,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.IsDeleted,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.CallAttendeeId,
    SRC.CallAttendeeSrcId,
    SRC.ActivityDate,
    SRC.ActivityDateKey,
    SRC.ExecProductId,
    SRC.ExecProductSrcId,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.SalesTerritoryId,
    SRC.SalesTerritorySrcId,
    SRC.PresentationId,
    SRC.DetailingCount,
    SRC.DetailingSeconds,
    SRC.DetailType_LOV,
    SRC.DetailPriority_LOV,
    SRC.IsParentCall,
    SRC.DetailWeighting,
    SRC.ExecProductGroupSrcId,
    SRC.ETLDate,
    SRC.DetailType,
    SRC.DetailPriority,
    null,
    null
);

create or replace temporary view staging_FACT_IMSHC_EVENT_DETAIL_Presentation
AS
select
        DIM.PresentationId,
        DIM.PresentationSrcId,
        FACT.ExecProductId,
        FACT.ExecProductSrcId,
        FACT.SalesRepId,
        FACT.SalesRepSrcId,
        FACT.Country,
        FACT.Source,
        DIM.SourceFile,
        DIM.IsDeleted,
        FACT.CreatedDate,
        FACT.LastModifiedDate,
        FACT.ETLDate,
        DIM.Description,
        DIM.PresentationName,
        DIM.VaultDocId,
        DIM.PresentationType AS PresentationType_LOV,
        DIM.Status,
        DIM.EndDate,
        DIM.StartDate
    from staging_FACT_IMSHC_EVENT_DETAIL FACT 
    inner join staging_DIM_IMSHC_EVENT_DETAIL DIM ON FACT.DetailingId = DIM.DetailingId
    WHERE FACT.Country IN $countries ;




merge into $environment.sales_pharma_cockpit_gold.mart_presentation as TGT
using staging_FACT_IMSHC_EVENT_DETAIL_Presentation AS SRC
ON 
	SRC.PresentationId = TGT.PresentationId and 
    TGT.Source = 'Cegedim 46 File' and 
    SRC.Country = TGT.Country and 
    TGT.Country IN $countries
when matched then update set
    TGT.PresentationId = SRC.PresentationId,
    TGT.PresentationSrcId = SRC.PresentationSrcId,
    TGT.ExecProductId = SRC.ExecProductId,
    TGT.ExecProductSrcId = SRC.ExecProductSrcId,
    TGT.SalesRepId = SRC.SalesRepId,
    TGT.SalesRepSrcId = SRC.SalesRepSrcId,
    TGT.Country = SRC.Country,
    TGT.Source = SRC.Source,
    TGT.SourceFile = SRC.SourceFile,
    TGT.IsDeleted = SRC.IsDeleted,
    TGT.CreatedDate = SRC.CreatedDate,
    TGT.LastModifiedDate = SRC.LastModifiedDate,
    TGT.ETLDate = SRC.ETLDate,
    TGT.PresentationName = SRC.PresentationName,
    TGT.Description = SRC.Description,
    TGT.VaultDocId = SRC.VaultDocId,
    TGT.PresentationType_LOV = SRC.PresentationType_LOV,
    TGT.Status = SRC.Status,
    TGT.EndDate = SRC.EndDate,
    TGT.StartDate = SRC.StartDate
    
when not matched then insert (
    PresentationId,
    PresentationSrcId,
    Country,
    Source,
    SourceFile,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    PresentationName,
    ETLDate,
    Description,
    VaultDocId,
    PresentationType_LOV,
    Status,
    EndDate,
    StartDate,
    DQ,
    DQR
    )
values (
    SRC.PresentationId,
    SRC.PresentationSrcId,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.IsDeleted,
    SRC.CreatedDate,
    SRC.LastModifiedDate,
    SRC.ExecProductId,
    SRC.ExecProductSrcId,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.PresentationName,
    SRC.ETLDate,
    SRC.Description,
    SRC.VaultDocId,
    SRC.PresentationType_LOV,
    SRC.Status,
    SRC.EndDate,
    SRC.StartDate,
    null,
    null
)





