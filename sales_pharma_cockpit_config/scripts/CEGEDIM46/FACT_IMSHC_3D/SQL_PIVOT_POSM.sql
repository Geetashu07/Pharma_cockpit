create or replace temporary view pivot_posm as
select 
    3DId as POSMAuditId,
    3DSrcId as POSMAuditSrcId,
    CallId, 
    CallSrcId, 
    max(ActivityDate) ActivityDate, 
    max(ActivityDatekey) ActivityDatekey, 
    ExecAccountId, 
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId, 
    SalesTerritoryId,
    SalesTerritorySrcId,    
    ExecProductId, 
    ExecProductSrcId, 
    max(CycleId) as CycleId, 
    max(CycleSrcId) as CycleSrcId, 
    Source, 
    max(SourceFile) as SourceFile, 
    IsDeleted, 
    max(CreatedDate) CreatedDate, 
    max(LastModifiedDate) as LastModifiedDate, 
    max(ETLDate) ETLDate,
    CategoryCode,
    PlacementCode,      
    coalesce(max(D3_COUNT),0) as D3_COUNT,
    coalesce(max(D3_POSM),0) as D3_POSM
from (
    select fact.*, CategoryCode, PlacementCode from staging_fact_imshc_3d fact
    inner join staging_dim_imshc_3d dim on fact.DimSrcId = dim.3DId and dim.CategoryCode = 'POSM')
pivot (sum(MEASURE_VALUE) s for  MEASURE_NAME in (
    'D3_COUNT',
    'D3_POSM'))
group by 3DId, 3DSrcId, CallId, CallSrcId, ExecAccountId,
 ExecAccountSrcId, SalesRepId, SalesRepSrcId, 
 ExecProductId, ExecProductSrcId, Source, IsDeleted, 
 CategoryCode, PlacementCode, SalesTerritoryId, SalesTerritorySrcId