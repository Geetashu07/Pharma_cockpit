CREATE OR REPLACE TEMPORARY VIEW dedup_RB01_PARTNERPOS_CONTACT AS
SELECT
  CompanyCode,
  PartnerCode,
  POSCode,
  PartnerName,
  ContactPerson,
  Position,
  TelephoneNumber,
  AdditionalTelNo,
  Extension,
  FaxNo,
  Email,
  Workday,
  IsPriorAppointmentRequired,
  WorkShift,
  IsOwner,
  date_id,
  date_id_time,
  Source_Filename
FROM
  (
    SELECT
      CompanyCode,
      PartnerCode,
      POSCode,
      PartnerName,
      ContactPerson,
      Position,
      TelephoneNumber,
      AdditionalTelNo,
      Extension,
      FaxNo,
      Email,
      Workday,
      IsPriorAppointmentRequired,
      WorkShift,
      IsOwner,
      SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id,
      RTRIM('.txt', RIGHT(Source_Filename, 10)) AS date_id_time,
      (
        CASE
          WHEN NULLIF((TelephoneNumber), '') IS NOT NULL THEN 1
          ELSE 0
        END
        + CASE
          WHEN NULLIF((Position), '') IS NOT NULL THEN 1
          ELSE 0
        END
        + CASE
          WHEN NULLIF((Email), '') IS NOT NULL THEN 1
          ELSE 0
        END
      ) AS completeness_score,
      ROW_NUMBER() OVER (
          PARTITION BY POSCode, ContactPerson
          ORDER BY
            (
              CASE
                WHEN NULLIF((TelephoneNumber), '') IS NOT NULL THEN 1
                ELSE 0
              END
              + CASE
                WHEN NULLIF((Position), '') IS NOT NULL THEN 1
                ELSE 0
              END
              + CASE
                WHEN NULLIF((Email), '') IS NOT NULL THEN 1
                ELSE 0
              END
            ) DESC,
            CAST(SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS INT) DESC,
            RTRIM('.txt', RIGHT(Source_Filename, 10)) DESC
        ) AS rn,
      Source_Filename
    FROM
      LAND_RB01_PARTNERPOS_CONTACT
  ) s
WHERE
  rn = 1;