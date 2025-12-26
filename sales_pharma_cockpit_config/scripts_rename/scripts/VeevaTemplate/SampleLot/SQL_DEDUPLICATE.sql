create or replace temp view dudup_SampleLot
as
select * from
(
    select
        row_number() over(Partition by Id order by SystemModstamp desc, date_inserted desc) as rn,
        Id as SampleLotSrcId,
        OwnerId as SalesRepSrcID,
        IsDeleted,
        Active_vod__c as IsActive,
        Calculated_Quantity_vod__c as CalculatedQuantity,
        Expiration_Date_vod__c as ExpirationDate,
        Product_vod__c as ExecProductSrcID,
        Sample_vod__c as SampleName,
        Name as SampleLotName,
        U_M_vod__c as UnitOfMeasurement,
        CreatedDate,
        LastModifiedDate,
        '$source' as Source,
        current_timestamp as ETLDate,
        Source_FileName as SourceFile
    from LAND_SampleLot
)
where rn =1;