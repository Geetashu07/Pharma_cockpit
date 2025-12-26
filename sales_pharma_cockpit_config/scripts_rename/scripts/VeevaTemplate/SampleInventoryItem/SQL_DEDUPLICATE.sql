create or replace temp view dedup_SampleInventoryItem
as
select * from
(
    select
        row_number() over(partition by Id order by SystemModstamp desc, date_inserted desc) as rn,
        Id as SampleInventoryItemSrcId,
        IsDeleted as IsDeleted,
        CreatedDate as CreatedDate,
        LastModifiedDate as LastModifiedDate,
        Count_vod__c as Count,
        Difference_vod__c as Difference,
        Expected_Quantity_vod__c as ExpectedQuantity,
        Expiration_Date_vod__c as ExpirationDate,
        Inventory_Name_vod__c as SampleInventorySrcId,
        Lot_Lookup_vod__c as SampleLotSrcId,
        RB_Reason_for_Difference__c as ReasonForDifference,
        U_M_vod__c as UnitofMeasurement,
        '$source' as Source,
        Source_FileName as SourceFile
    from LAND_SampleInventoryItem
)
where rn = 1;