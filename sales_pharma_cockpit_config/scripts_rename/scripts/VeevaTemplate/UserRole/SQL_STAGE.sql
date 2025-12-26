create or replace temporary view staging_userrole as    
select   
UserRoleSrcId,
Name

FROM dedup_userrole
