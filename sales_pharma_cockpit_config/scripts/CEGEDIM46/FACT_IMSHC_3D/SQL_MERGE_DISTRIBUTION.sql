create or replace temporary view DistributionAudit_FinalStg as
(select
    pivot.DistAuditId,
    pivot.DistAuditSrcId,
    acc.Country,
    pivot.Source,
    pivot.SourceFile,
    pivot.IsDeleted,
    pivot.CreatedDate,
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
    null as PictureTaken,
    null as ReasonDesc,
    pivot.D3_MSL_FLAG as IsAudited,
    pivot.D3_MSL_IN_STOCK_FLAG as InStock,
    null as UnitsInStock,
    CASE WHEN (D3_MSL_FLAG + D3_MSL_PRIORITY_FLAG) > 1 THEN 1 ELSE 0 END as IsMSL,
    CASE WHEN (D3_MSL_IN_STOCK_FLAG + D3_MSL_PRIORITY_FLAG) > 1 THEN 1 ELSE 0 END as MSLInStock,
    pivot.D3_UNIT_IN_STOCK as MSLUnitsInStock,
    null as IsNPD,
    null as NPDAvailOnShelf,
    null as NPDOrdered,
    null as NPDDetailed,
    null as NPDInStock,
    null as NPDUnitsInStock
  from pivot_distribution pivot

  inner join (
  	select ExecAccountId, Country, Source,
      row_number() over (partition by ExecAccountId order by startdate desc) as rn
  	from $environment.sales_pharma_cockpit_gold.mart_account_2
  	where Source = 'Cegedim 46 File' 
  	) acc
  on 
  	pivot.ExecAccountId = acc.ExecAccountId 
    and acc.Country in $countries
    and acc.rn=1 )
;

merge into $environment.sales_pharma_cockpit_gold.mart_DistributionAudit AS TGT using (
  select * from DistributionAudit_FinalStg
) as SRC
ON
    TGT.DistAuditId = SRC.DistAuditId and
    TGT.ExecAccountSrcId = SRC.ExecAccountSrcId and
    TGT.Source = 'Cegedim 46 File' and 
    SRC.Country = TGT.Country and 
    TGT.Country in $countries

WHEN MATCHED THEN UPDATE SET 
--     TGT.DistAuditId = SRC.DistAuditId,
    TGT.DistAuditSrcId = SRC.DistAuditSrcId,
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
    TGT.ExecAccountId = SRC.ExecAccountId,
    TGT.ExecAccountSrcId = SRC.ExecAccountSrcId,
    TGT.ExecProductId = SRC.ExecProductId,
    TGT.ExecProductSrcId = SRC.ExecProductSrcId,
    TGT.StartDate = SRC.StartDate,
    TGT.EndDate = SRC.EndDate,
    TGT.SalesRepId = SRC.SalesRepId,
    TGT.SalesRepSrcId = SRC.SalesRepSrcId,
    TGT.SalesTerritoryId = SRC.SalesTerritoryId,
    TGT.SalesTerritorySrcId = SRC.SalesTerritorySrcId,
    TGT.PictureTaken = SRC.PictureTaken,
    TGT.ReasonDesc = SRC.ReasonDesc,
    TGT.IsAudited = SRC.IsAudited,
    TGT.InStock = SRC.InStock,
    TGT.UnitsInStock = SRC.UnitsInStock,
    TGT.IsMSL = SRC.IsMSL,
    TGT.MSLInStock = SRC.MSLInStock,
    TGT.MSLUnitsInStock = SRC.MSLUnitsInStock,
    TGT.IsNPD = SRC.IsNPD,
    TGT.NPDAvailOnShelf = SRC.NPDAvailOnShelf,
    TGT.NPDOrdered = SRC.NPDOrdered,
    TGT.NPDDetailed = SRC.NPDDetailed,
    TGT.NPDInStock = SRC.NPDInStock,
    TGT.NPDUnitsInStock = SRC.NPDUnitsInStock
WHEN NOT MATCHED THEN INSERT (
    DistAuditId,
    DistAuditSrcId,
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
    PictureTaken,
    ReasonDesc,
    IsAudited,
    InStock,
    UnitsInStock,
    IsMSL,
    MSLInStock,
    MSLUnitsInStock,
    IsNPD,
    NPDAvailOnShelf,
    NPDOrdered,
    NPDDetailed,
    NPDInStock,
    NPDUnitsInStock,
    DQ,
    DQR)
values (
    SRC.DistAuditId,
    SRC.DistAuditSrcId,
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
    SRC.PictureTaken,
    SRC.ReasonDesc,
    SRC.IsAudited,
    SRC.InStock,
    SRC.UnitsInStock,
    SRC.IsMSL,
    SRC.MSLInStock,
    SRC.MSLUnitsInStock,
    SRC.IsNPD,
    SRC.NPDAvailOnShelf,
    SRC.NPDOrdered,
    SRC.NPDDetailed,
    SRC.NPDInStock,
    SRC.NPDUnitsInStock,
    null,
    null);

    create or replace temporary view DistributionAudit_Deleted AS
    select 
        a.DistAuditId,
        a.ExecAccountSrcId,
        a.Country,
        a.ExecProductId,
        a.source 
    from(
        select 
            DistAuditId,
            ExecAccountSrcId,
            Country,
            ExecProductId,
            source,
            count(ExecAccountId) over(partition by DistAuditId, Country, ExecProductId) as duplicates
        from $environment.sales_pharma_cockpit_gold.mart_DistributionAudit
        )a
        join $environment.sales_pharma_cockpit_gold.mart_account_2 b
        on a.ExecAccountSrcId = b.ExecAccountSrcId
        and a.country = b.country
        and a.source = b.source
        and a.country in $countries
    where 
        duplicates > 1 and (b.Status_LOV = 'N' or b.isCurrent = 'false')
    group by 
        a.DistAuditId,
        a.ExecAccountSrcId,
        a.Country,
        a.ExecProductId,
        a.source;
    
   merge into $environment.sales_pharma_cockpit_gold.mart_DistributionAudit AS TGT using (
    select * from DistributionAudit_Deleted
    ) as SRC
    ON
        TGT.DistAuditId = SRC.DistAuditId and
        TGT.ExecAccountSrcId = SRC.ExecAccountSrcId and
        TGT.ExecProductId = SRC.ExecProductId and
        TGT.Source = 'Cegedim 46 File' and 
        SRC.Country = TGT.Country and 
        TGT.Country in $countries

    WHEN MATCHED THEN UPDATE SET 
        TGT.isDeleted = True;