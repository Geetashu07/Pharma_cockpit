create or replace temporary view staging_multichannel as    
select
concat("Veeva_IFCN_NA_",COALESCE(b.Country,c.Country),"_",MultiChannelSrcId) as MultiChannelId,
MultiChannelSrcId,
concat("Veeva_IFCN_NA_",COALESCE(b.Country,c.Country),"_",SalesRepSrcId) as SalesRepId,
SalesRepSrcId,
a.IsDeleted,
a.CreatedDate,
a.LastModifiedDate,
concat("Veeva_IFCN_NA_",COALESCE(b.Country,c.Country),"_",a.ExecAccountSrcId) as ExecAccountId,
a.ExecAccountSrcId,
concat("Veeva_IFCN_NA_",COALESCE(b.Country,c.Country),"_",CallSrcId) as CallId,
CallSrcId,
ClientName,
ClientOS,
ClientType,
COALESCE(b.Country,c.Country) as Country,
DeviceType,
a.StartDate,
TotalDuration,
TerritoryName,
cast(CLMLatitude as DOUBLE) as CLMLatitude,
cast(CLMLongitude as DOUBLE) as CLMLongitude,
CLMLocationServices,
concat("Veeva_IFCN_NA_",COALESCE(b.Country,c.Country),"_",ExecProductSrcId) as ExecProductId,
ExecProductSrcId,
PitcherAction,
PitcherActivityChannel,
MessageTemplateUsed,
PitcherCustomerChannelUsed,
concat("Veeva_IFCN_NA_",COALESCE(b.Country,c.Country),"_",SentMessageSrcId) as SentMessageId,
SentMessageSrcId,
RecordTypeId,
LineOfBusiness,
VExternalId,
cast("Veeva_IFCN_NA" as STRING) as Source,
current_timestamp() as ETLDate,
a.SourceFile
FROM dedup_multichannel a
left join 
(Select distinct ExecAccountSrcId , Country ,Source
  from $environment.sales_pharma_cockpit_gold.mart_AccountHistory_2 
  where source = 'Veeva_IFCN_NA' and Country in  $countries ) c
 on a.ExecAccountSrcId = c.ExecAccountSrcId 
left join 
(
    Select *  from (
    Select row_number() OVER (PARTITION BY (PersonSrcId) ORDER BY (LastModifiedDate) DESC) as ROWNUM,
            PersonSrcId , Country,source 
  from $environment.sales_pharma_cockpit_gold.mart_PersonHistory 
  where source = 'Veeva_IFCN_NA' and Country in  $countries )
  where ROWNUM = 1
  
  
  ) b
 on a.ExecAccountSrcId = b.PersonSrcId
where COALESCE(b.Country,c.Country) in $countries and COALESCE(b.source,c.source) = 'Veeva_IFCN_NA'