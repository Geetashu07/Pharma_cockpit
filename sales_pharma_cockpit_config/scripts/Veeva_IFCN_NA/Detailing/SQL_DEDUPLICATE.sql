create or replace temporary view dedup_detailing AS SELECT * from (
select
	row_number() OVER (PARTITION BY (Id) ORDER BY (SystemModstamp) DESC) as ROWNUM,
	Id, 
	IsDeleted, 
	Name, 
	NULL as CurrencyIsoCode, 
	CreatedDate, 
	CreatedById, 
	LastModifiedDate, 
	LastModifiedById, 
	SystemModstamp, 
	MayEdit, 
	IsLocked, 
	Null as LastViewedDate, 
	Null as LastReferencedDate, 
	Is_Parent_Call_vod__c, 
	Call2_vod__c, 
	Product_vod__c, 
	Detail_Priority_vod__c, 
	Mobile_ID_vod__c, 
	Override_Lock_vod__c, 
	Type_vod__c, 
	Detail_Group_vod__c, 
	NULL as RB_Call_Date__c,  --absent in ifcn
	NULL as RB_Detail_Weighting__c,--absent in ifcn
	Source_Filename
from LAND_detailing)
where rownum = 1