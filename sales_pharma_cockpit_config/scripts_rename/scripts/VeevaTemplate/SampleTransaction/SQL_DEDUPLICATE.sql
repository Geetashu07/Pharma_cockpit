create or replace temp view temp_call
as
select Id, Name from (
    select row_number() over (partition by (Id) order by SystemModstamp Desc) as ronwnum,
    Id,
    Name
    from LAND_CALL
)
where ronwnum = 1;

create or replace temp view dedup_SampleTransaction
as
select * from
(
    select
        row_number() over(partition by st.Id order by SystemModstamp Desc, date_inserted Desc) as rn,
        st.Id as SampleTransactionSrcId,
        IsDeleted as IsDeleted,
        CreatedDate as CreatedDate,
        LastModifiedDate as LastModifiedDate,
        Confirmed_Quantity_vod__c as ConfirmedQuantity,
        Quantity_vod__c as Quantity,
        Discrepancy_vod__c as Discrepancy,
        Inventory_Impact_Quantity_vod__c as InventoryImpactQuantity,
        Lot_vod__c as SampleLotSrcId,
        Transfer_To_Name_vod__c as TransferredToName,
        Transfer_To_vod__c as TransferredTo,
        Transferred_Date_vod__c as TransferredDate,
        Transferred_From_Name_vod__c as TransferredFromName,
        Transferred_From_vod__c as TransferredFrom,
        Type_vod__c as TransactionType,
        c.Id as CallAttendeeSrcId,
        Call_Datetime_vod__c as CallDateTime,
        Account_vod__c as ExecAccountSrcId,
        Disbursed_To_vod__c as DisbursedTo,
        Adjust_For_vod__c as AdjustFor,
        Adjusted_Date_vod__c as AdjustedDate,
        Reason_vod__c as AdjustmentReason,
        Receipt_Comments_vod__c as ReceiptComments,
        Return_To_vod__c as ReturnTo,
        U_M_vod__c as UnitofMeasurement,
        Address_Line_1_vod__c as AddressLine1,
        Address_Line_2_vod__c as AddressLine2,
        City_vod__c as City,
        Received_vod__c as IsReceived,
        Ref_Transaction_Id_vod__c as RefSampleTransactionSrcId,
        '$source' as Source,
        Source_FileName as SourceFile
    from LAND_SampleTransaction st
    left join temp_call c on st.Call_Name_vod__c = c.name
)
where rn = 1;