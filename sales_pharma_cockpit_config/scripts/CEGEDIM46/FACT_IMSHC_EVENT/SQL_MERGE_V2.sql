create or replace temporary view merge_final as 
 select
        FACT.CallId, FACT.CallSrcId, FACT.CallDateKey, FACT.ExecAccountId, FACT.ExecAccountSrcId, FACT.SalesRepId,
        FACT.SalesRepSrcId, FACT.country, FACT.Source, FACT.SourceFile, FACT.IsDeleted, FACT.CreatedDate,
        FACT.LastModifiedDate, FACT.ETLDate, DIM.CallStatus_LOV, DIM.CallStatus, FACT.CallDuration,  EventType_LOV, DIM.EventType,
        DIM.EventSubType, DIM.ActivityType, DIM.CallType_LOV, DIM.CallType,CallAccompanied, DIM.Purpose, DIM.IsSigned, DIM.CallWithOrder, 
        FACT.ParentCallId, FACT.SalesTerritorySrcId, FACT.NumProductDetailed, FACT.IsBlitzCall, FACT.DaysToClose, FACT.IsHCPCall, FACT.IsParentCall,
        FACT.NextCallObjectives, FACT.Latitude, FACT.Longitude, FACT.IsKeyMessage, FACT.IsDetailed, FACT.IsCLM_LOV, FACT.IsCLM, FACT.IsCLMDetail, FACT.IsSampled,
        FACT.NumAttendees, NULL AS AttendeeType, FACT.Address, FACT.RecordTypeId, FACT.SalesTerritoryid, FACT.OriginalParentCallId, FACT.DetailingSeconds, 
        FACT.DetailingType_LOV, FACT.DetailingType, FACT.DetailedProducts
    from staging_FACT_IMSHC_EVENT FACT 
    inner join staging_DIM_IMSHC_EVENT DIM ON FACT.CallSrcId = DIM.CallId
    where FACT.country in $countries ;

merge into $environment.sales_pharma_cockpit_gold.mart_CallAttendee as TGT using merge_final as SRC    
on 
	SRC.CallId = TGT.CallAttendeeId and 
    TGT.Source = 'Cegedim 46 File' and 
    SRC.Country = TGT.Country and 
    TGT.Country IN $countries

when matched then update set
    TGT.CallId = SRC.CallId, TGT.CallSrcId = SRC.CallSrcId,
    TGT.CallAttendeeId = SRC.CallId, TGT.CallAttendeeSrcId = SRC.CallSrcId, TGT.CallDateKey = SRC.CallDateKey, 
    TGT.ExecAccountId = SRC.ExecAccountId,
    TGT.ExecAccountSrcId = SRC.ExecAccountSrcId, TGT.SalesRepId = SRC.SalesRepId, TGT.SalesRepSrcId = SRC.SalesRepSrcId, 
    TGT.Country = SRC.Country, TGT.Source = SRC.Source, 
	TGT.SourceFile = SRC.SourceFile, TGT.IsDeleted = SRC.IsDeleted, TGT.CreatedDate = SRC.CreatedDate, 
    TGT.LastModifiedDate = SRC.LastModifiedDate, TGT.ETLDate = SRC.ETLDate,  TGT.CallStatus_LOV = SRC.CallStatus_LOV, 
    TGT.CallDuration = SRC.CallDuration, TGT.EventType_LOV = SRC.EventType_LOV,
    TGT.EventSubType = SRC.EventSubType,
    TGT.ActivityType = SRC.ActivityType, TGT.CallType_LOV = SRC.CallType_LOV, 
    TGT.CallAccompanied = SRC.CallAccompanied, TGT.Purpose = SRC.Purpose, 
    TGT.IsSigned = SRC.IsSigned, TGT.CallWithOrder = SRC.CallWithOrder, 
	TGT.ParentCallId = SRC.CallId, TGT.SalesTerritorySrcId= SRC.SalesTerritorySrcId, 
    TGT.NumProductDetailed= SRC.NumProductDetailed, 
    TGT.IsBlitzCall= SRC.IsBlitzCall, TGT.DaysToClose= SRC.DaysToClose,
    TGT.IsHCPCall= SRC.IsHCPCall, TGT.IsParentCall= SRC.IsParentCall, 
    TGT.NextCallObjectives= SRC.NextCallObjectives, TGT.Latitude= SRC.Latitude, 
    TGT.Longitude= SRC.Longitude,
    TGT.IsKeyMessage= SRC.IsKeyMessage, TGT.IsDetailed= SRC.IsDetailed, 
    TGT.IsCLM_LOV= SRC.IsCLM_LOV, TGT.IsCLMDetail= SRC.IsCLMDetail, 
    TGT.IsSampled= SRC.IsSampled,
    TGT.NumAttendees= SRC.NumAttendees, TGT.AttendeeType= SRC.AttendeeType, 
    TGT.Address= SRC.Address, TGT.RecordTypeId=SRC.RecordTypeId, 
    TGT.SalesTerritoryid= SRC.SalesTerritoryid, 
    TGT.DetailingType_LOV=SRC.DetailingType_LOV,
    TGT.DetailedProducts=SRC.DetailedProducts
when not matched then insert (
    CallId, CallSrcId,CallAttendeeId, CallAttendeeSrcId, CallDateKey, ExecAccountId, ExecAccountSrcId, SalesRepId, SalesRepSrcId, Country, Source, SourceFile,
    IsDeleted, CreatedDate, LastModifiedDate, ETLDate,  CallStatus_LOV, CallStatus, CallDuration, EventSubType, ActivityType, CallType_LOV, CallType, EventType_LOV, EventType, 
    DetailingSeconds, CallAccompanied, Purpose, IsSigned, CallWithOrder,  ParentCallId, SalesTerritorySrcId, NumProductDetailed, 
	IsBlitzCall, DaysToClose, IsHCPCall, IsParentCall, NextCallObjectives, Latitude, Longitude, IsKeyMessage, IsDetailed, IsCLM_LOV, IsCLM, IsCLMDetail, IsSampled, NumAttendees, AttendeeType, Address, RecordTypeId,
	SalesTerritoryid,  DQ, DQR,DetailingType_LOV,DetailingType, DetailedProducts)
values (
    SRC.CallId, SRC.CallSrcId,SRC.CallId, SRC.CallSrcId, SRC.CallDateKey, SRC.ExecAccountId, SRC.ExecAccountSrcId, SRC.SalesRepId, SRC.SalesRepSrcId, SRC.Country, SRC.Source, SRC.SourceFile, SRC.IsDeleted, 
	SRC.CreatedDate, SRC.LastModifiedDate, SRC.ETLDate,  SRC.CallStatus_LOV, SRC.CallStatus, SRC.CallDuration, SRC.EventSubType, SRC.ActivityType, SRC.CallType_LOV, SRC.CallType, SRC.EventType_LOV, SRC.EventType, 
	SRC.DetailingSeconds, SRC.CallAccompanied, SRC.Purpose, SRC.IsSigned, SRC.CallWithOrder,  SRC.CallId, SRC.SalesTerritorySrcId, SRC.NumProductDetailed, SRC.IsBlitzCall, 
    SRC.DaysToClose, SRC.IsHCPCall, SRC.IsParentCall, SRC.NextCallObjectives, SRC.Latitude, SRC.Longitude, SRC.IsKeyMessage, SRC.IsDetailed, SRC.IsCLM_LOV, SRC.IsCLM, SRC.IsCLMDetail, SRC.IsSampled, 
    SRC.NumAttendees, SRC.AttendeeType, SRC.Address, SRC.RecordTypeId, SRC.SalesTerritoryid,  null, null, SRC.DetailingType_LOV,SRC.DetailingType, SRC.DetailedProducts);
	
    merge into $environment.sales_pharma_cockpit_gold.mart_CallAttendee as TGT using ( select * from staging_FACT_IMSHC_EVENT_deleted) SRC
    on 
    TGT.CallSrcId = SRC.event_id AND 
    TGT.Country IN $countries AND 
    TGT.Source = 'Cegedim 46 File' 
    when matched then update set
    TGT.isDeleted = True