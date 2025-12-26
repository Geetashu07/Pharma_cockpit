create or replace temp view dedup_channelpreference
as
select * from (
select
    row_number() over(partition by ID, DATE_ID order by date_inserted desc) as rn,
    Id as ChannelPreferenceSrcId,
	IsDeleted as IsDeleted,
	'$source' as Source,
	RB_HCP_Account__c as ExecAccountSrcId,
	RB_HCP_Purpose__c as Purpose,
	RB_HCP_Priority_1_Channel__c as PriorityChannel1,
	RB_HCP_Sub_Channel_1__c as SubChannel1,
	RB_HCP_Priority_2_Channel__c as PriorityChannel2,
	RB_HCP_Sub_Channel_2__c as SubChannel2,
	RB_HCP_Priority_3_Channel__c as PriorityChannel3,
	RB_HCP_Sub_Channel_3__c as SubChannel3,
	CreatedDate as CreatedDate,
	CreatedById as CreatedById,
	LastModifiedDate as LastModifiedDate,
	Source_FileName as SourceFile,
	DATE_ID
from LAND_ChannelPreference
)
where rn = 1;