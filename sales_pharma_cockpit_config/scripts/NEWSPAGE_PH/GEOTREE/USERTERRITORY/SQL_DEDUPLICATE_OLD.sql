CREATE OR REPLACE TEMP VIEW dedup_SALESMAN_TERRITORY_MASTER AS
SELECT
  *
FROM
  (
    SELECT
      CompanyCode,
      PartnerCode,
      PartnerName,
      UPPER(SalesRepCode) AS SalesRepCode,
      SalesRepName,
      null AS PositionCode,
      null AS PositionDesc,
      null AS PositionType,
      TreeId,
      NodeId,
      LevelNo,
      NodeDesc,
      StartDate,
      EndDate,
      VirtualFlag,
      Txt1,
      Txt2,
      Txt3,
      Txt4,
      Txt5,
      Decimal1,
      Decimal2,
      Decimal3,
      Decimal4,
      Decimal5,
      '$source' AS Source,
      'false' As IsDeleted,
      Source_Filename,
      date_id_calc AS date_id,
      ROW_NUMBER() OVER (
          PARTITION BY
            (
              CompanyCode,
              PartnerCode,
              PartnerName,
              UPPER(SalesRepCode),
              TreeId,
              NodeId,
              LevelNo,
              NodeDesc,
              StartDate,
              EndDate,
              VirtualFlag,
              Txt1
            )
          ORDER BY date_id_calc DESC, date_id_time DESC
        ) as ROWNUM
    FROM
      (
        SELECT
          *,
          SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc,
          RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time
        FROM
          LAND_RB01_SLSMAN_TRTY_OLD
      )
  ) AS src
WHERE
  ROWNUM = 1;