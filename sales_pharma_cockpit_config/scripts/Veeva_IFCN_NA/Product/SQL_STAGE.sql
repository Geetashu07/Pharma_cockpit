create or replace temporary view staging_product as    
select   
    concat("Veeva_IFCN_NA_",c.Country,"_",ExecProductSrcId) AS ExecProductId,
    ExecProductSrcId,
    concat("Veeva_IFCN_NA_",c.Country,"_",ParentSrcId) AS ParentId,
    ParentSrcId,
    ProductId,
    c.Country,
    cast("Veeva_IFCN_NA" as STRING) AS Source,
    SourceFile,
    IsDeleted,
	ManualMapId,
	IntelligentMapId,
	IntelligentMapLastUpd,
    CreatedDate,
    LastModifiedDate,
    current_timestamp() AS ETLDate,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    OnekeyId,
    ProductDisplayName,
    ProductRBCode,
    EANCode,
    UnitOfMeasure,
    ProductTypeCode_LOV,
    ProductTypeDesc,
    ProductGroup,
    Brand,
    SubBrand,
    Brand_LOV,
    SubBrand_LOV,
    Sector,
    CategoryGroup,
    Category,
    SubCategory,
    SegmentGroup,
    SegmentSubGroup,
    Segment,
    ConversionCases,
    ConversionEaches,
    ProductStatus_LOV,
	ProductStatus,
	ProductTypeCode,
    NoCyclePlans,
    NoDetails, 
    NoMetrics, 
    NoPromoItems,
    ParentProductId,
    SystemModstamp
FROM dedup_product a Left Join  
( 

    Select * From
    (Select  SalesRepSrcId, Source, Country,row_number() OVER (PARTITION BY (SalesRepSrcId) ORDER BY ETLDate DESC) as ROWNUM 
        from $environment.sales_pharma_cockpit_gold.mart_SalesRep_2)  
        Where ROWNUM = 1) 
as c
on a.SalesRepSrcId =  c.SalesRepSrcId
Where c.Source = "Veeva_IFCN_NA" and  c.Country in $countries