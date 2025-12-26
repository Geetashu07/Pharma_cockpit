create or replace temporary view staging_veeva_timeoffterritory as    
select
concat('Veeva_IFCN_NA_',c.Country,'_',TOTSrcId) AS TOTId,
TOTSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
concat('Veeva_IFCN_NA_',c.Country,'_',a.SalesRepSrcId) AS SalesRepId,
a.SalesRepSrcId,
date_format(cast(TimeOffDate as TIMESTAMP), 'yyyy-MM-dd') AS TimeOffDate,
cast(date_format(cast(TimeOffDate as TIMESTAMP), 'yyyyMMdd') as Integer) AS TimeOffDateKey,
Status_LOV,
TimeOffDesc,
-- hardcoded 8, 1 when TimeOffDuration > 1 - task 12369 Hours_vod__c = > Hours_off_vod__c in column TimeOffDuration 
case when (cast(TimeOffDuration as double) / 8 ) > 1 then (cast(TimeOffDuration as double) / 8 ) 
     when (cast(TimeOffDuration as double) / 8 ) < 0 then (cast(TimeOffDuration as double) / 8 )
else cast(TimeOffDuration as double) / 8 
end as TimeOffDuration,
TimeOffDuration as HoursOff,

ReasonDesc_LOV,
TerritoryName,
Comment,
c.Country,
SourceFile,
cast('Veeva_IFCN_NA' as string) as Source

FROM dedup_veeva_timeoffterritory a Left Join  
( 

    Select * From
    (Select  SalesRepSrcId, Source, Country,row_number() OVER (PARTITION BY (SalesRepSrcId) ORDER BY STartDate DESC) as ROWNUM 
        from $environment.sales_pharma_cockpit_gold.mart_salesrep_2)  
        Where ROWNUM = 1) 
as c
on a.SalesRepSrcId =  c.SalesRepSrcId
Where c.Source = 'Veeva_IFCN_NA' and  c.Country in $countries