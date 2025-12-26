create or replace temporary view dedup_veeva_salesorder AS

SELECT * FROM (

SELECT
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC, date_inserted DESC) as ROWNUM,
Source_Filename AS SourceFile,
Id AS SalesOrderSrcId,
IsDeleted AS IsDeleted,
Wholesaler_vod__c AS WholesalerSrcId,
Account_vod__c AS ExecAccountSrcId,
Call2_vod__c AS CallSrcId,
Order_Date_vod__c AS OrderDate,
Delivery_Date_vod__c AS DeliveryDate,
Status_vod__c AS Status,
CurrencyIsoCode AS Currency,
Billing_Address_Line_1_vod__c AS BillingAddressLine1,
Billing_Address_Line_2_vod__c AS BillingAddressLine2,
Billing_City_vod__c AS BillingCity,
Billing_Country_vod__c AS BillingCountry,
Billing_Postal_Code_vod__c AS BillingPostalCode,
Billing_State_vod__c AS BillingState,
Ship_Address_Line_1_vod__c AS ShipAddressLine1,
Ship_Address_Line_2_vod__c AS ShipAddressLine2,
Ship_City_vod__c AS ShipCity,
Ship_Country_vod__c AS ShipCountry,
Ship_Postal_Code_vod__c AS ShipPostalCode,
Ship_State_vod__c AS ShipState,
Total_Discount_vod__c AS TotalDiscount,
List_Amount_vod__c AS ListAmount,
Net_Amount_vod__c AS NetAmount,
Order_Discount_vod__c AS OrderDiscount,
Order_List_Amount_vod__c AS OrderListAmount,
Order_Net_Amount_vod__c AS OrderNetAmount,
Order_Total_Discount_vod__c AS OrderTotalDiscount,
Order_Total_Quantity_vod__c AS OrderTotalQuantity,
RB_Country_Code_c__c AS Country,
RB_Distributor_Discount_Amount__c AS RB_Distributor_Discount_Amount__c,
RB_Distributor_Order_Number__c AS RB_Distributor_Order_Number__c,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
OwnerId as SalesRepSrcId,
RecordTypeId as RecordTypeId,
Invoice_Number__c as InvoiceNumber

FROM LAND_veeva_salesorder
) as x

WHERE ROWNUM =1