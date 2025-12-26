create or replace temporary view staging_dim_imshc_product as select
    concat('Cegedim_',coalesce(CountryCode_with_region,CountryCode_wo_region), '_', PRODUCT_KEY) as ExecProductId,
    PRODUCT_KEY as ExecProductSrcId,
    PARENT_PRODUCT_ID as ParentId,
    null as ProductId,
    null as ManualMapId,
    null as IntelligentMapId,
    null as IntelligentMapLastUpd,
    COALESCE(CountryCode_with_region,CountryCode_wo_region) as Country,
    'Cegedim 46 File' as Source,
    SOURCEFILE as SourceFile,
    False as IsDeleted,
    current_timestamp() as CreatedDate,
    current_timestamp() as LastModifiedDate,
    current_timestamp() as ETLDate,
    main.REGION_ID as ExternalId1,
    IMS_PRODUCT_ID as ExternalId2,
    PRODUCT_SKU as ExternalId3,
    null as ExternalId4,
    null as ExternalId5,
    null as OnekeyId,
    coalesce(DESCRIPTION_TEXT,PRODUCT_SKU) As ProductDisplayName,
    coalesce(DESCRIPTION_TEXT,PRODUCT_SKU) As ProductDesc,
    Case when TENANT_ID = 500097 then EAN_CODE  when TENANT_ID = 500073 then replace(IMS_PRODUCT_ID,'I4','') else  IMS_PRODUCT_ID end as ProductRBCode,
    Case when TENANT_ID = 500097 then IMS_PRODUCT_ID else  EAN_CODE end as EANCode,
    PRODUCT_TYPE as ProductTypeCode_LOV,
    cast(null as string) as ProductTypeCode,
    null as ProductTypeDesc,
    null as UnitOfMeasure,
    STATUS as ProductStatus_LOV,
    cast(null as string) as ProductStatus,
    null as ProductGroup,
    null as Brand,
    case 
      when TENANT_ID in (500022,500014,500072,500071,500070,500069,500016) then CATEGORY
      when TENANT_ID = 500073 and brand = 'RB Products' then CATEGORY
      ELSE BRAND
    END as Brand_LOV,
    null as SubBrand,
     case 
      when TENANT_ID in ( 500113) then Brand
      when TENANT_ID in (500073,500096,500032) and (CATEGORY is null or Category = '') then Brand      
      else CATEGORY
    end as SubBrand_LOV,
    null as Sector,
    null as CategoryGroup,
    case when TENANT_ID in (500016) then Brand else null end  as Category,
    null as SubCategory,
    null as SegmentGroup,
    null as SegmentSubGroup,
    null as Segment,
    null as ConversionCases,
    null as ConversionEaches
from (
  select * from dedup_dim_imshc_product as dedup
  left join (
    select 
      ManagementEntity, 
      CountryCode as CountryCode_with_region,
      region_id as region_id_country
    from $environment.sales_pharma_cockpit_gold.mart_country
    where region_id is not null 
    ) country_region
  on dedup.REGION_ID = country_region.region_id_country
  left join (
    select 
      ManagementEntity, 
      CountryCode as CountryCode_wo_region
    from $environment.sales_pharma_cockpit_gold.mart_country
    where ManagementEntity is not null --and region_id is null
    ) country
  on dedup.TENANT_ID = country.ManagementEntity
  and country_region.region_id_country is null
  ) main
  where rownum = 1
  and COALESCE(CountryCode_with_region,CountryCode_wo_region) in $countries