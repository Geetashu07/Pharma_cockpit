create
or replace temporary view staging_dim_imshc_period as
select
  *
from
(
    select
      row_number() OVER(
        PARTITION BY PERIOD_KEY, CountryCode
        ORDER BY
          PERIOD_KEY
      ) as rownum,
      concat('Cegedim_', CountryCode, '_', PERIOD_KEY) as CycleId,
      PERIOD_KEY as CycleSrcId,
      CountryCode as Country,
      TEAM_NAME as TeamName,
      COALESCE(TEAM_NAME, 'Unknown') as Channel_LOV,
      null as Channel,
      'Cegedim 46 File' as Source,
      SOURCEFILE as SourceFile,
      False as IsDeleted,
      current_timestamp() as CreatedDate,
      current_timestamp() as LastModifiedDate,
      current_timestamp() as ETLDate,
      DESCRIPTION as CycleName,
      DESCRIPTION As CycleDescription,
      'O' AS RouteType,
      Status_LOV,
      EXTERNAL_ID_1 as ExternalId,
      cast(
        concat(
          left(START_DATE, 4),
          "-",
          substring(START_DATE, 5, 2),
          "-",
          right(START_DATE, 2)
        ) as date
      ) As StartDate,
      cast(
        concat(
          left(END_DATE, 4),
          "-",
          substring(END_DATE, 5, 2),
          "-",
          right(END_DATE, 2)
        ) as date
      ) As EndDate,
      0 as EditedByApp,
      null as OverReachedThreshold,
      null as UnderReachedThreshold,
      null as DQ,
      null as DQR
    from
      (
        select
          p.*,
          s.country as CountryCode,
          s.TEAM_NAME
        from
          dedup_dim_imshc_period p
          join (
            select
              distinct TEAM_ID,
              PERIOD_ID,
              TENANT_ID
            from
              DEDUP_PERIOD_SALESFORCE_DIM
          ) ps on p.PERIOD_KEY = ps.PERIOD_ID
          and p.TENANT_ID = ps.TENANT_ID
          join (
            select
              distinct tenant_ID,
              TEAM_ID,
              TEAM_NAME,
              country
            from
              dedup_DIM_IMSHC_SALESFORCE
            where
              REP_EXTERNAL not like '%test%'
          ) s -- australian test rep/terr is assigned to NZ team which creates ambiguity
          on s.TEAM_ID = ps.TEAM_ID
          and s.TENANT_ID = ps.TENANT_ID
        where
          p.rownum = 1
      )
  )
where
  rownum = 1
