create or replace temp view dedup_SampleInventory
as
select * from 
(
    select
        row_number() over(partition by Id order by SystemModstamp desc, date_inserted desc) as rn,
        Id as SampleInventorySrcId,
        OwnerId as SalesRepSrcId,
        IsDeleted as IsDeleted,
        CreatedDate as CreatedDate,
        LastModifiedDate as LastModifiedDate,
        Name as InventoryName,
        Audit_vod__c as IsAudit,
        Inventory_Date_Time_vod__c as InventoryDateTime,
        Inventory_For_vod__c as InventoryFor,
        Inventory_From_Date_vod__c as InventoryFromDate,
        Inventory_Type_vod__c as InventoryType,
        Mobile_Created_Datetime_vod__c as MobileCreatedDateTime,
        Mobile_Last_Modified_Datetime_vod__c as MoblieLastModifiedDateTime,
        Previous_Inventory_Date_Time_vod__c as PreviousInventoryDateTime,
        Status_vod__c as Status_LOV,
        Submitted_Date_vod__c as SubmittedDate,
        Submitted_vod__c as IsSubmitted,
        '$source' as Source,
        Source_FileName as SourceFile
    from LAND_SampleInventory
)
where rn = 1;