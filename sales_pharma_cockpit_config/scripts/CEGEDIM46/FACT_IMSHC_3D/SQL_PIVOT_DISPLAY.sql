create or replace temporary view pivot_display as
select 
    3DId as DisplayAuditId,
    3DSrcId DisplayAuditSrcId,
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
    coalesce(max(`PRIMARY_DISPLAY - Brand Block`),0) as PDBrandBlock,
    coalesce(max(`PRIMARY_DISPLAY - Within Category`),0) as PDWithinCategory,
    coalesce(max(`PRIMARY_DISPLAY - Eye Level`),0) as PDEyeLevel,
    coalesce(max(`PRIMARY_DISPLAY - Shelf Tray`),0) as PDShelfTray,
    coalesce(max(`PRIMARY_DISPLAY - Optional Field A`),0) as PDOptionalFieldA,
    coalesce(max(`SECONDARY_DISPLAY - Optional Field A`),0) as SDOptionalFieldA,
    coalesce(max(`SECONDARY_DISPLAY - Optional Field B`),0) as SDOptionalFieldB,
    coalesce(max(`SECONDARY_DISPLAY - Shelf Hang`),0) as SDShelfHang,
    coalesce(max(`SECONDARY_DISPLAY - FSDU`),0) as SDFSDU,
    coalesce(max(`SECONDARY_DISPLAY - CTU`),0) as SDCTU
from (
    select fact.*,CategoryCode, PlacementCode, dim.CategoryCode||' - '||dim.PlacementCode as DISPLAY_MEASURE_NAME from staging_fact_imshc_3d fact
    inner join staging_dim_imshc_3d dim
    on fact.DimSrcId = dim.3DId and dim.CategoryCode in ('PRIMARY_DISPLAY','SECONDARY_DISPLAY'))
pivot (sum(MEASURE_VALUE) s for DISPLAY_MEASURE_NAME in (
    'PRIMARY_DISPLAY - Brand Block',
    'PRIMARY_DISPLAY - Within Category',
    'PRIMARY_DISPLAY - Eye Level',
    'PRIMARY_DISPLAY - Shelf Tray',
    'PRIMARY_DISPLAY - Optional Field A',
    'SECONDARY_DISPLAY - Optional Field A',
    'SECONDARY_DISPLAY - Optional Field B',
    'SECONDARY_DISPLAY - Shelf Hang',
    'SECONDARY_DISPLAY - FSDU',
    'SECONDARY_DISPLAY - CTU'))
group by 3DId, 3DSrcId, CallId, CallSrcId, ActivityDate, 
ActivityDatekey, ExecAccountId, ExecAccountSrcId, SalesRepId, 
SalesRepSrcId, ExecProductId, ExecProductSrcId, Source, 
IsDeleted, CreatedDate, ETLDate, CategoryCode, 
PlacementCode, SalesTerritoryId, SalesTerritorySrcId

