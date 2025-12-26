create or replace temporary view pivot_distribution as
select 
    3DId as DistAuditId,
    3DSrcId as DistAuditSrcId,    
    CallId, 
    CallSrcId, 
    ActivityDate, 
    ActivityDatekey, 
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
    CreatedDate, 
    max(LastModifiedDate) as LastModifiedDate, 
    ETLDate, 
    CategoryCode,
    PlacementCode,    
    coalesce(max(D3_COUNT),0) as D3_COUNT,
    coalesce(max(D3_MSL_FLAG),0) as D3_MSL_FLAG,
    coalesce(max(D3_MSL_PRIORITY_FLAG),0) as D3_MSL_PRIORITY_FLAG,
    coalesce(max(D3_MSL_IN_STOCK_FLAG),0) as D3_MSL_IN_STOCK_FLAG,    
    coalesce(max(D3_UNIT_IN_STOCK),0) as D3_UNIT_IN_STOCK
from (
    select fact.*,CategoryCode, PlacementCode from staging_fact_imshc_3d fact
    inner join staging_dim_imshc_3d dim on fact.DimSrcId = dim.3DId and dim.CategoryCode = 'MUST_STOCK_LIST')
pivot (sum(MEASURE_VALUE) s for  MEASURE_NAME in (
    'D3_COUNT',
    'D3_MSL_FLAG',
    'D3_MSL_PRIORITY_FLAG',
    'D3_MSL_IN_STOCK_FLAG',
    'D3_UNIT_IN_STOCK'))
group by 3DId, 3DSrcId, CallId, CallSrcId, ActivityDate, 
ActivityDatekey, ExecAccountId, ExecAccountSrcId, 
SalesRepId, SalesRepSrcId, ExecProductId, ExecProductSrcId, 
Source, IsDeleted, CreatedDate, ETLDate, CategoryCode, 
PlacementCode, SalesTerritoryId, SalesTerritorySrcId