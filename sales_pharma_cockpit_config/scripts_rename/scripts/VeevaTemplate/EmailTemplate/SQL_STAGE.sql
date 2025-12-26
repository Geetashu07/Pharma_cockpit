create or replace temporary view staging_emailtemplate as    
select   

EmailTemplateSrcId,RecordTypeIdEmailTemplate,
Name

FROM dedup_emailtemplate

