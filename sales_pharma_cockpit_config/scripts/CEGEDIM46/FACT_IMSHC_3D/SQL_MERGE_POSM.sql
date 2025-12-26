create or replace temporary view POSMAudit_FinalStg AS
  (select
    pivot.POSMAuditId,
    pivot.POSMAuditSrcId,
    acc.Country,
    pivot.Source,
    pivot.SourceFile,
    pivot.IsDeleted,
    null as CreatedDate,
    pivot.ActivityDateKey,
    pivot.LastModifiedDate,
    pivot.ETLDate,
    pivot.CallId,
    pivot.CallSrcId,
    pivot.ExecAccountId,
    pivot.ExecAccountSrcId,
    pivot.ExecProductId,
    pivot.ExecProductSrcId,
    null as StartDate,
    null as EndDate,
    pivot.SalesRepId,
    pivot.SalesRepSrcId,
    pivot.SalesTerritoryId,
    pivot.SalesTerritorySrcId, 
    pivot.CycleId,
    pivot.CycleSrcId,
    null as PictureTaken,
    pivot.D3_COUNT as IsAudited,
    pivot.D3_COUNT as IsCompliant   
  from pivot_posm pivot
  inner join (
  	select ExecAccountId, Country, Source,
    row_number() over (partition by ExecAccountId order by startdate desc) as rn
  	from $environment.sales_pharma_cockpit_gold.mart_account_2 
  	where Source = 'Cegedim 46 File'
  	)  acc
  on 
  	pivot.ExecAccountId = acc.ExecAccountId 
    and acc.Country in $countries 
    AND acc.rn=1 );

merge into $environment.sales_pharma_cockpit_gold.mart_POSMAudit AS TGT using (
Select * from POSMAudit_FinalStg
  ) as SRC
ON
    TGT.POSMAuditId = SRC.POSMAuditId and 
    TGT.Source = 'Cegedim 46 File' and 
    SRC.Country = TGT.Country and 
    TGT.Country in $countries


--     TGT.CallId = SRC.CallId AND 
--     TGT.ExecProductId = SRC.ExecProductId AND 
--     TGT.ExecAccountId = SRC.ExecAccountId AND 
--     TGT.SalesRepId = SRC.SalesRepId AND
--     TGT.CycleId = SRC.CycleId
WHEN MATCHED THEN UPDATE SET 
--     TGT.POSMAuditId = SRC.POSMAuditId,
    TGT.POSMAuditSrcId = SRC.POSMAuditSrcId,
    TGT.Country = SRC.Country,
    TGT.Source = SRC.Source,
    TGT.SourceFile = SRC.SourceFile,
    TGT.IsDeleted = SRC.IsDeleted,
    TGT.CreatedDate = SRC.CreatedDate,
    TGT.ActivityDateKey = SRC.ActivityDateKey,
    TGT.LastModifiedDate = SRC.LastModifiedDate,
    TGT.ETLDate = SRC.ETLDate,
    TGT.CallId = SRC.CallId,
    TGT.CallSrcId = SRC.CallSrcId,
    TGT.ExecProductId = SRC.ExecProductId,
    TGT.ExecAccountId = SRC.ExecAccountId,
    TGT.ExecAccountSrcId = SRC.ExecAccountSrcId,
    TGT.ExecProductSrcId = SRC.ExecProductSrcId,
    TGT.StartDate = SRC.StartDate,
    TGT.EndDate = SRC.EndDate,
    TGT.SalesRepId = SRC.SalesRepId,
    TGT.SalesRepSrcId = SRC.SalesRepSrcId,
    TGT.SalesTerritoryId = SRC.SalesTerritoryId,
    TGT.SalesTerritorySrcId = SRC.SalesTerritorySrcId,
    TGT.CycleId = SRC.CycleId,
    TGT.CycleSrcId = SRC.CycleSrcId,
    TGT.PictureTaken = SRC.PictureTaken,
    TGT.IsAudited = SRC.IsAudited,
    TGT.IsCompliant = SRC.IsCompliant
WHEN NOT MATCHED THEN INSERT (
    POSMAuditId,
    POSMAuditSrcId,
    Country,
    Source,
    SourceFile,
    IsDeleted,
    CreatedDate,
    ActivityDateKey,
    LastModifiedDate,
    ETLDate,
    CallId,
    CallSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    StartDate,
    EndDate,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,       
    CycleId,
    CycleSrcId,
    PictureTaken,
    IsAudited,
    IsCompliant,
    DQ,
    DQR)
values (
    SRC.POSMAuditId,
    SRC.POSMAuditSrcId,
    SRC.Country,
    SRC.Source,
    SRC.SourceFile,
    SRC.IsDeleted,
    SRC.CreatedDate,
    SRC.ActivityDateKey,
    SRC.LastModifiedDate,
    SRC.ETLDate,
    SRC.CallId,
    SRC.CallSrcId,
    SRC.ExecAccountId,
    SRC.ExecAccountSrcId,
    SRC.ExecProductId,
    SRC.ExecProductSrcId,
    SRC.StartDate,
    SRC.EndDate,
    SRC.SalesRepId,
    SRC.SalesRepSrcId,
    SRC.SalesTerritoryId,
    SRC.SalesTerritorySrcId,    
    SRC.CycleId,
    SRC.CycleSrcId,
    SRC.PictureTaken,
    SRC.IsAudited,
    SRC.IsCompliant,
    null,
    null)