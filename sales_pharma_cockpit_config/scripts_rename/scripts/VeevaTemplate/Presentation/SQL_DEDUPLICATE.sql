create or replace temporary view dedup_presentation AS
SELECT * FROM (
Select
row_number() OVER (PARTITION BY (Id) ORDER BY SystemModstamp DESC) as ROWNUM,
Source_Filename as SourceFile,
Id AS PresentationSrcId,
IsDeleted AS IsDeleted,
Name AS PresentationName,
CreatedDate AS CreatedDate,
LastModifiedDate AS LastModifiedDate,
Product_vod__c AS ExecProductSrcId,
Description_vod__c AS Description,
Type_vod__c AS PresentationType,
Status_vod__c AS Status,
End_Date_vod__c AS EndDate,
Start_Date_vod__c AS StartDate,
Vault_Doc_Id_vod__c AS VaultDocId,
Country_Code_QS__c AS Country,
OwnerId AS SalesRepSrcId
	
FROM LAND_presentation ) as x
WHERE ROWNUM = 1