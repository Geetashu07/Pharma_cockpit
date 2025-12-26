MERGE INTO $environment.sales_pharma_cockpit_gold.mart_CyclePlanTargetFrequency AS tgt USING staging_CyclePlanTargetFrequency AS src ON tgt.CyclePlanTarget_HashKey = src.CyclePlanTarget_HashKey
AND tgt.Source = '$source'
AND tgt.Country IN $countries
WHEN MATCHED THEN
UPDATE
SET
    tgt.CycleId = src.CycleId,
    tgt.CycleSrcId = src.CycleSrcId,
    tgt.Country = src.Country,
    tgt.Source = src.Source,
    tgt.SalesTeamName = src.SalesTeamName,
    tgt.AssType = src.AssType,
    tgt.AssCd = src.AssCd,
    tgt.TargetType = src.TargetType,
    tgt.TargetValue = src.TargetValue,
    tgt.date_id = src.date_id,
    tgt.CreatedDate = src.CreatedDate,
    tgt.LastModifiedDate = src.LastModifiedDate,
    tgt.ETLDate = src.ETLDate,
    tgt.SourceFile = src.SourceFile
    WHEN NOT MATCHED THEN
INSERT
    (
        CyclePlanTarget_HashKey,
        CycleId,
        CycleSrcId,
        Country,
        Source,
        SalesTeamName,
        AssType,
        AssCd,
        TargetType,
        TargetValue,
        date_id,
        CreatedDate,
        LastModifiedDate,
        ETLDate,
        SourceFile,
        DQ,
        DQR
    )
VALUES
    (
        src.CyclePlanTarget_HashKey,
        src.CycleId,
        src.CycleSrcId,
        src.Country,
        src.Source,
        src.SalesTeamName,
        src.AssType,
        src.AssCd,
        src.TargetType,
        src.TargetValue,
        src.date_id,
        src.CreatedDate,
        src.LastModifiedDate,
        src.ETLDate,
        src.SourceFile,
        NULL,
        NULL
    )