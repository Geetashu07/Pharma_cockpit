MERGE INTO $environment.sales_pharma_cockpit_gold.mart_veeva_timeoffterritory as TRG
USING 
staging_veeva_timeoffterritory
AS SRC
ON TRG.TOTSrcId  = SRC.TOTSrcId and TRG.Source='Universal' and TRG.Country in $countries and TRG.Country = SRC.Country
WHEN MATCHED THEN
UPDATE SET
 TOTId=SRC.TOTId,
TOTSrcId=SRC.TOTSrcId,
IsDeleted=SRC.IsDeleted,
CreatedDate=SRC.CreatedDate,
LastModifiedDate=SRC.LastModifiedDate,
SalesRepId=SRC.SalesRepId,
SalesRepSrcId=SRC.SalesRepSrcId,
TimeOffDateKey=SRC.TimeOffDateKey,
TimeOffDate=SRC.TimeOffDate,
--Status=SRC.Status,
TimeOffDesc=SRC.TimeOffDesc,
TimeOffDuration=SRC.TimeOffDuration,
ReasonDesc_LOV=SRC.ReasonDesc_LOV,
--TerritoryName=SRC.TerritoryName,
Comment=SRC.Comment,
Country=SRC.Country,
SourceFile=SRC.Source_Filename,
Source = SRC.Source

WHEN NOT MATCHED
THEN INSERT 
    (TOTId,
TOTSrcId,
IsDeleted,
CreatedDate,
LastModifiedDate,
SalesRepId,
SalesRepSrcId,
TimeOffDateKey,
TimeOffDate,
--Status,
TimeOffDesc,
TimeOffDuration,
ReasonDesc_LOV,
--TerritoryName,
Comment,
Country,
SourceFile,
Source
)

VALUES
    (SRC.TOTId,
SRC.TOTSrcId,
SRC.IsDeleted,
SRC.CreatedDate,
SRC.LastModifiedDate,
SRC.SalesRepId,
SRC.SalesRepSrcId,
SRC.TimeOffDateKey,
SRC.TimeOffDate,
--SRC.Status,
SRC.TimeOffDesc,
SRC.TimeOffDuration,
SRC.ReasonDesc_LOV,
--SRC.TerritoryName,
SRC.Comment,
SRC.Country,
SRC.Source_Filename,
SRC.Source

)
	
	














