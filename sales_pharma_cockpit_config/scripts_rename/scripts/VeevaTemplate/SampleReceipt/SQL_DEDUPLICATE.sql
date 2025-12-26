create or replace temp view dedup_SampleReceipt
as
select * from 
(
    select
        row_number() over(partition by Id order by SystemModstamp desc, date_inserted desc) as rn,
        Id as SampleReceiptSrcId,
        -- as SampleReceiptId,
        IsDeleted as IsDeleted,
        CreatedDate as CreatedDate,
        LastModifiedDate as LastModifiedDate,
        Comments_vod__c as SampleTransactionComments,
        Confirmed_Quantity_vod__c as ConfirmedQuantity,
        Quantity_vod__c as Quantity,
        Lot_vod__c as SampleLotSrcId,
        -- as SampleLotId,
        Receipt_Comments_vod__c as ReceiptComments,
        Received_vod__c as IsReceived,
        Ref_Transaction_Id_vod__c as SampleTransactionSrcId,
        -- as SampleTransactionId,
        Transferred_Date_vod__c as TransferredDate,
        Transferred_From_Name_vod__c as TransferredFromName,
        Transferred_From_vod__c as TransferredFrom,
        U_M_vod__c as UnitofMeasurement,
        '$source' as Source,
        Source_FileName as SourceFile
    from LAND_SampleReceipt
)
where rn = 1;