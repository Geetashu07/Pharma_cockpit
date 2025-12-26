create or replace temporary view staging_keymessage as    
select   
    KeyMessageSrcId,
    KeyMessage,
    cast("Veeva" as STRING) as Source,
    Source_Filename AS SourceFile
FROM dedup_keymessage