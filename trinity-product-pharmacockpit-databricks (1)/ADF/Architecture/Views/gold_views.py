# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

from pharmacy.config import Catalog
from pharmacy.utils import create_view, get_view_definition

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

SALES_CATALOG = f"{Catalog.sales_catalog.name}"

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_account_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_account_2"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            AccountId,
            AccountSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            StartDate,
            EndDate,
            IsLatest,
            IsCurrent,
            ManualMapId,
            intelligentMapId,
            intelligentMapLastUpd,
            StraightThroughMapId,
            CurrentAccountId,
            CurrentAccountSrcId,
            ExternalId1,
            ExternalId2,
            ExternalId3,
            ExternalId4,
            ExternalId5,
            ExternalId14,
            SoldTo,
            VisitTo,
            DegreeOfFreedom,
            DegreeOfFreedom_LOV,
            OnekeyId,
            AccountType,
            AccountType_LOV,
            AccountSubType,
            TotalBirthsAnnually,
            TotalPretermBirthsAnnually,
            TotalTermBirthsAnnually,
            PercentBFforTotalBirth,
            PercentFFforTotalBirth,
            Classification,
            Classification_LOV,
            SAPPlanTo,
            Status,
            Status_LOV,
            Name,
            ChainName,
            BuildingName,
            AddressLine1,
            AddressLine2,
            AddressLine3,
            City,
            Brick,
            PostalCode,
            CoverageMethod,
            OrderProcedure,
            CatalogueAttribute,
            Channel,
            IMSLandscape,
            LandscapeName,
            Mailing,
            EmpID,
            DebitMandate,
            Wholesale,
            SampleTrack,
            CareService,
            ContractPY,
            ContractTY,
            GoodsPurchase,
            OnlinePlatform,
            CrdtLimitExceeded,
            TradeType,
            VisitFeedback,
            Subclassification,
            LargePurchasingCoop,
            SmallPurchasingCoop,
            WholesaleCoop,
            MarketingCoop,
            RegionalCoop,
            Apochannel,
            AdvtShowcase,
            CounterDisplay,
            State,
            Region,
            Longitude,
            Latitude,
            Website,
            Phone,
            Contract,
            ContractStartDate,
            ContractStatus,
            Banner,
            ContractedCust,
            BuyingGroup,
            ChainStoreType,
            LocalArea,
            RBDistrict,
            EmailAddress,
            OwnerName,
            PhoneNumber,
            FaxNumber,
            Country,
            Source,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            ETLDate,
            SourceFile,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_account_2
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_accountrating

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_accountrating"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            AccountId,
            TenantId,
            SIZE_AREA,
            CURRENT_CATEGORY_2,
            TRADE_TYPE_RU,
            PARTICIPATION_IN_THE_SELL_IN,
            PARTICIPATION_IN_THE_PDP,
            NKA_CHAIN,
            STANDARD_CONTRACT,
            NUMBER_OF_OFFICES,
            Country,
            Source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_accountrating
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_accountterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_accountterritory_2"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            AccountTerritoryId,
            SalesTerritoryId,
            ExecAccountId,
            RBTarget,
            Source,
            ETLDate,
            AccountTerritorySrcId,
            RowCause,
            OwnerId,
            OwnerSrcId,
            IsDeleted,
            StartDate,
            EndDate,
            IsLatest,
            IsCurrent,
            CreatedDate,
            CreatedById,
            LastModifiedDate,
            LastModifiedById,
            ExecAccountSrcId,
            SalesTerritorySrcId,
            Country,
            SourceFile,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_accountterritory_2
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_activitymaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_activitymaster"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            datasource,
            individual_id,
            country,
            brand_org_code,
            region,
            platform,
            event_name,
            brand,
            send_event_date,
            open_event_date,
            click_event_date,
            activity_date,
            activity_timestamp,
            event_type,
            rec_create_timestamp,
            rec_create_user_name,
            rbid,
            channel,
            source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_activitymaster
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_address

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_address"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            AddressId,
            AddressSrcId,
            Country,
            Source,
            AccountId,
            AccountSrcId,
            AddressLine1,
            AddressLine2,
            AddressType,
            BestTimes,
            Brick,
            City,
            CreatedDate,
            ExternalId1,
            Fax,
            IsApptRequired,
            IsBilling,
            IsPrimary,
            IsShipping,
            Latitude,
            Longitude,
            Phone,
            PostalCode,
            State,
            Status,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_address
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_bom

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_bom"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            ProductCode,
            ChildProductCode,
            Quantity,
            AllocPerc,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            Country,
            Source,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_bom
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_brandequity

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_brandequity"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            hashkey,
            country,
            type,
            quarter,
            year,
            brand_attributes,
            category,
            stage,
            products,
            response,
            source,
            dateModified
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_brandequity
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_calendarmonth

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_calendarmonth"
view_definition = f""" 
SELECT
    calendar_month,
    calendar_year,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CalendarMonth
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_call

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_call"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            CallId,
            CallSrcId,
            CallAttendeeId,
            CallAttendeeSrcId,
            CallDateKey,
            ExecAccountId,
            ExecAccountSrcId,
            SalesRepId,
            SalesRepSrcId,
            Country,
            Source,
            CallStatus_LOV,
            CallDuration,
            Platform,
            RecordTypeId,
            EventType_LOV,
            EventSubType,
            ActivityType,
            CallType_LOV,
            CallType,
            DetailingSeconds,
            CallAccompanied,
            Purpose,
            IsSigned,
            CallWithOrder,
            ParentCallId,
            TerritoryName,
            SalesTerritoryId,
            SalesTerritorySrcId,
            NumProductDetailed,
            IsBlitzCall,
            DaysToClose,
            IsHCPCall,
            IsParentCall,
            NextCallObjectives,
            Latitude,
            Longitude,
            IsKeyMessage,
            IsDetailed,
            IsCLM,
            IsCLM_LOV,
            IsCLMDetail,
            IsSampled,
            NumAttendees,
            AttendeeType,
            Address,
            EventType,
            CallStatus,
            DetailingType_LOV,
            DetailingType,
            DetailedProducts,
            NextCallNotes,
            CreatedDate,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_call
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_callattendee

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_callattendee"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CallAttendeeId,
            CallAttendeeSrcId,
            CallId,
            CallSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            Country,
            Source,
            ActivityType,
            Address,
            AttendeeType,
            CallAccompanied,
            CallDateKey,
            CallDuration,
            CallStatus,
            CallStatus_LOV,
            CallType,
            CallType_LOV,
            CallWithOrder,
            CreatedDate,
            DaysToClose,
            DetailedProducts,
            DetailingSeconds,
            DetailingType,
            DetailingType_LOV,
            EventSubType,
            EventType,
            EventType_LOV,
            IsBlitzCall,
            IsCLM,
            IsCLM_LOV,
            IsCLMDetail,
            IsDetailed,
            IsHCPCall,
            IsKeyMessage,
            IsParentCall,
            IsSampled,
            IsSigned,
            Latitude,
            Longitude,
            NextCallNotes,
            NextCallObjectives,
            NumAttendees,
            NumProductDetailed,
            ParentCallId,
            Platform,
            Purpose,
            RecordTypeId,
            TerritoryName,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_callattendee
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_callgrid

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_callgrid"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CallGridSrcID,
            CallGridID,
            SalesRepSrcId,
            SalesRepId,
            IsDeleted,
            CallGridName,
            StartDate,
            cast(EndDate as string),
            IsLatest,
            IsCurrent,
            CurrencyIsoCode,
            CreatedDate,
            CreatedBySrcId,
            CreatedById,
            LastModifiedDate,
            AccountType,
            ParentRecordType,
            SecondaryMedicalSpeciality,
            PrimaryMedicalSpeciality,
            Country,
            Department,
            Priority,
            ProductSrcId,
            ProductId,
            RecordType,
            Visit,
            CycleTeam,
            Source,
            ETLDate,
            SourceFile,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CallGrid
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC ## gold_views_cycleplantargetfrequency

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleplantargetfrequency"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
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
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CyclePlanTargetFrequency
        WHERE
            DQ = 1
    ) t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_carefunnel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_carefunnel"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            country,
            period,
            metric,
            value,
            numerator,
            source,
            babyage,
            bu,
            brand,
            denominator,
            currency,
            source_name
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_carefunnel
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source_name
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_channel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_channel"
view_definition = f""" 
(
    select
        *
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_channel
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_channelpreference

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_channelpreference"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            ChannelPreferenceId,
            ChannelPreferenceSrcId,
            StartDate,
            EndDate,
            IsLatest,
            IsDeleted,
            Source,
            Country,
            ExecAccountSrcId,
            ExecAccountId,
            Purpose,
            PriorityChannel1,
            SubChannel1,
            PriorityChannel2,
            SubChannel2,
            PriorityChannel3,
            SubChannel3,
            CreatedDate,
            CreatedBySrcId,
            CreatedById,
            LastModifiedDate,
            HashKey,
            SemanticHashKey,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ChannelPreference
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_country

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_country"
view_definition = f""" 
(
    (
        SELECT
            o.*,
            p.PartitionCode
        FROM
            (
                SELECT
                    CountryId,
                    CountrySrcId,
                    CountryName,
                    CountryCode,
                    CockpitCode,
                    Source,
                    SourceFile,
                    IsDeleted,
                    CreatedDate,
                    LastModifiedDate,
                    ETLDate,
                    CurrencyCode,
                    LegalEntityGroup,
                    ManagementEntity,
                    ManagementEntityCode,
                    MRACode,
                    BusinessAreaCode,
                    BusinessAreaName,
                    BusinessRegionCode,
                    BusinessRegionName,
                    GeographicalRegionCode,
                    GeographicalRegionName,
                    Region,
                    MedicalCode
                FROM
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_country --where DQ = 1
            ) as o
            join { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions as p on p.PartitionColumn1 = o.CountryCode
    )
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_customer

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_customer"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CustomerId,
            CustomerSrcId,
            Country,
            Source,
            CustomerFunctionalType,
            IsMasterRecord,
            CustomerCode,
            CustomerName,
            CustomerDescription,
            CustomerSearchType,
            TradeType,
            IntlAcctGrpCode,
            IntlBuyGrpCode,
            CompanyCode,
            GroupCompanyCode,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Customer
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_customermaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_customermaster"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            individual_id,
            brand_org_code,
            child_id,
            region,
            country,
            postal_contact_id,
            origination_date,
            last_child_enroll_date,
            last_child_enroll_create_dt,
            opt_status,
            birth_due_date,
            child_enroll_date,
            child_status_code,
            child_enroll_status,
            has_ckp_flag,
            has_current_year_ckp_flag,
            last_purchase_order_date,
            first_purchase_order_date,
            history_purchase_order_date,
            history_purchase_order_timestamp,
            has_order_purchased_flag,
            has_d2c_flag,
            has_current_year_d2c_flag,
            total_order_count,
            total_order_value,
            last_voucher_redeemed_date,
            last_voucher_received_date,
            first_voucher_redeemed_date,
            first_voucher_received_date,
            history_voucher_redeemed_date,
            history_voucher_received_date,
            history_voucher_redeemed_timestamp,
            history_voucher_received_timestamp,
            has_redemption_purchased_flag,
            total_voucher_count,
            last_loyalty_purchase_date,
            first_loyalty_purchase_date,
            last_survey_response_date,
            first_survey_response_date,
            history_loyalty_purchase_date,
            history_loyalty_purchase_timestamp,
            has_loyalty_flag,
            total_loyalty_count,
            history_survey_response_date,
            history_survey_response_timestamp,
            has_survey_flag,
            total_survey_count,
            has_premium_flag,
            last_premium_order_date,
            first_premium_order_date,
            history_premium_order_date,
            has_current_year_premium_flag,
            nuclear_optout_flag,
            mail_opt_flag,
            email_opt_flag,
            phone_opt_flag,
            responder_flag,
            self_enroll_src_flag,
            mjn_source_flag,
            user_flag,
            engager_flag,
            behavioral_seg_decile,
            acct_src_code,
            acct_src_code_desc,
            origin_acct_src_code,
            origin_acct_src_code_desc,
            has_loyalty_exclude_flag,
            last_loyalty_exclude_purchase_date,
            first_loyalty_exclude_purchase_date,
            history_loyalty_exclude_purchase_date,
            total_loyalty_exclude_count,
            history_loyalty_exclude_purchase_timestamp,
            has_telesales_order_flag,
            last_telesales_order_date,
            first_telesales_order_date,
            history_telesales_order_date,
            history_telesales_order_timestamp,
            rec_create_timestamp,
            rec_create_user_name,
            brand,
            data_source,
            rb_id,
            is_member_flag,
            month_date,
            monthly_age,
            child_monthly_age_bucket,
            has_current_year_cke_flag,
            has_cke_flag,
            source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_customermaster
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycle

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycle"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            CycleId,
            CycleSrcId,
            EndDate,
            StartDate,
            Country,
            Source,
            Channel,
            Channel_LOV,
            CreatedDate,
            CycleDescription,
            RouteType,
            CycleName,
            ExternalId,
            OverReachedThreshold,
            Status,
            Status_LOV,
            UnderReachedThreshold,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycle
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cyclechannel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cyclechannel"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CycleChannelId,
            CycleChannelSrcId,
            CycleId,
            CycleSrcId,
            Country,
            Source,
            BlitzCall,
            ChannelCritera,
            ChannelLabel,
            ChannelLabel_LOV,
            ChannelObject,
            ChannelWeight,
            CreatedDate,
            CycleChannelName,
            ExternalId,
            Status,
            VExternalId,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cyclechannel
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycleplan

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleplan"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CyclePlanId,
            CyclePlanSrcId,
            CycleId,
            CycleSrcId,
            EndDate,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            StartDate,
            Country,
            Source,
            ActualCalls,
            ChannelInteractionAttainment,
            ChannelInteractionsEarned,
            ChannelInteractionsGoal,
            ChannelInteractionStatus,
            CreatedDate,
            DaysRemaining,
            DaysTotal,
            PercentCycleCompleted,
            ProductInteractionAttainment,
            ProductInteractionsEarned,
            ProductInteractionsGoal,
            ProductInteractionStatus,
            Status,
            TargetedCalls,
            TotalTargets,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile,
            ExternalId
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycleplan
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycleplanchannel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleplanchannel"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CyclePlanChannelId,
            CyclePlanChannelSrcId,
            CycleChannelId,
            CycleChannelSrcId,
            CyclePlanId,
            CyclePlanSrcId,
            CyclePlanTargetId,
            CyclePlanTargetSrcId,
            Country,
            Source,
            ActivityGoalEdit,
            Channel,
            Channel_LOV,
            ChannelActivityActual,
            ChannelActivityGoal,
            ChannelActivityMax,
            ChannelActivityRemaining,
            ChannelAttainment,
            ChannelInteractionsActual,
            ChannelInteractionsEarned,
            ChannelInteractionsGoal,
            ChannelStatus,
            CreatedDate,
            CyclePlanChannelName,
            ExternalId,
            LastCalculated,
            ProductAttainment,
            ProductInteractionsEarned,
            ProductInteractionsGoal,
            TeamChannelActivityActual,
            TeamChannelActivityGoal,
            TeamChannelActivityMax,
            TeamChannelActivityRemaining,
            TeamChannelAttainment,
            TeamChannelInteractionsActual,
            TeamChannelInteractionsEarned,
            TeamChannelInteractionsGoal,
            TeamChannelStatus,
            VExternalId,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycleplanchannel
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycleplanproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleplanproduct"
view_definition = f""" 
SELECT
  t1.*,
  p.PartitionCode
FROM
  (
    SELECT
      cyclePlanProductId,
      cyclePlanProductSrcId,
      Country,
      Source,
      ActivityGoalEdit,
      Channel,
      CreatedDate,
      CyclePlanSrcId,
      CyclePlanId,
      CyclePlanChannel,
      CyclePlanProductName,
      CycleProduct,
      DetailGroupName,
      DetailPriority,
      ExternalId,
      LastCalculated,
      ProductActivityGoal,
      ProductActivityMax,
      ProductActivityRemaining,
      ProductActualActivity,
      ProductAttainment,
      ProductInteractionsActual,
      ProductInteractionsEarned,
      ProductInteractionsGoal,
      ProductName,
      ProductStatus,
      TeamActivityGoalEdit,
      TeamProductActivityGoal,
      TeamProductActivityMax,
      TeamProductActivityRemaining,
      TeamProductActualActivity,
      TeamProductAttainment,
      TeamProductInteractionsActual,
      TeamProductInteractionsEarned,
      TeamProductInteractionsGoal,
      TeamProductStatus,
      VExternalId,
      ETLDate,
      IsDeleted,
      LastModifiedDate,
      SourceFile,
      AccountSrcId,
      AccountId
    FROM
      { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycleplanproduct
    WHERE
      DQ = 1
  ) AS t1
  JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON
    p.PartitionColumn1 = t1.Country AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycleplansummary

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleplansummary"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CyclePlanSummaryId,
            CyclePlanSummarySrcId,
            CycleChannelId,
            CycleChannelSrcId,
            CyclePlanId,
            CyclePlanSrcId,
            Country,
            Source,
            Attainment,
            CreatedDate,
            DetailGroupId,
            DetailGroupSrcId,
            InteractionsEarned,
            InteractionsGoal,
            ProductId,
            ProductSrcId,
            Status,
            SummaryFor,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycleplansummary
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycleplantarget

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleplantarget"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CyclePlanTargetId,
            CyclePlanTargetSrcId,
            CyclePlanId,
            CyclePlanSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            Country,
            Source,
            Address,
            ChannelAttainment,
            ChannelInteractionsActual,
            ChannelInteractionsEarned,
            ChannelInteractionsGoal,
            ChannelInteractionsMax,
            ChannelInteractionsRemaining,
            ChannelStatus,
            CreatedDate,
            ProductAttainment,
            ProductInteractionsEarned,
            ProductInteractionsGoal,
            ProductStatus,
            Segmentation,
            Segmentation_LOV,
            Status,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile,
            ExternalId
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycleplantarget
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_cycleproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_cycleproduct"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            CycleProductId,
            CycleProductSrcId,
            CycleChannelId,
            CycleChannelSrcId,
            Country,
            Source,
            Channel,
            CreatedDate,
            CycleName,
            DetailGroupSrcId,
            ProductId,
            ProductSrcId,
            ProductWeight,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile,
            ExternalId
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_cycleproduct
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_dates

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_dates"
view_definition = f""" 
select
    DateKey,
    Date as DateTime,
    to_Date(Date) as Date,
    Year,
    YearMonth,
    Quarter,
    QuarterName,
    Month,
    WeekName,
    MonthName,
    Week,
    WeekDay,
    DayOfWeek,
    DayOfMonth,
    DayOfYear,
    DaysAgo,
    MonthsAgo,
    Workday,
    CurrentYear,
    CurrentMonth,
    MTD,
    YTD,
    IsDeleted
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Dates
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_detailing

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_detailing"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            DetailingId,
            DetailingSrcId,
            CallAttendeeId,
            CallAttendeeSrcId,
            ExecProductId,
            ExecProductSrcId,
            PresentationId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            Country,
            Source,
            ActivityDate,
            ActivityDateKey,
            CreatedDate,
            DetailingCount,
            DetailingSeconds,
            DetailPriority,
            DetailPriority_LOV,
            DetailType,
            DetailType_LOV,
            DetailWeighting,
            ExecProductGroupSrcId,
            IsParentCall,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_detailing
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_displayaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_displayaudit"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            DisplayAuditId,
            DisplayAuditSrcId,
            CallId,
            CallSrcId,
            CycleId,
            CycleSrcId,
            EndDate,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            StartDate,
            UserTerritoryId,
            Country,
            Source,
            ActivityDateKey,
            CLMPresentationId,
            CLMPresentationName,
            CreatedDate,
            IsPrimaryDisplay,
            IsSecondaryDisplay,
            Location,
            Location_LOV,
            PDBrandBlock,
            PDEyeLevel,
            PDOptionalFieldA,
            PDShelfTray,
            PDWithinCategory,
            PictureTaken,
            ReasonDesc,
            SDCTU,
            SDFSDU,
            SDOptionalFieldA,
            SDOptionalFieldB,
            SDShelfHang,
            DisplayType,
            ShareOfShelf,
            IsCompetitor,
            FacingValueByCategory,
            TotalSizeOfShelf,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_displayaudit
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_distribution

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_distribution"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            country,
            source,
            ProductGroupId,
            Type,
            Period,
            activityDateKey,
            ExecProductId,
            ismsl,
            ExecAccountId,
            SalesRepId,
            SalesTerritoryId,
            instock,
            facings,
            Picturetaken,
            Updateddate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_distribution
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_distributionaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_distributionaudit"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            DistAuditId,
            DistAuditSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            CallId,
            CallSrcId,
            EndDate,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            StartDate,
            UserTerritoryId,
            Country,
            Source,
            ActivityDateKey,
            CreatedDate,
            FacingsSimple,
            InStock,
            IsAudited,
            IsMSL,
            IsNPD,
            MSLInStock,
            MSLUnitsInStock,
            NPDAvailOnShelf,
            NPDDetailed,
            NPDInStock,
            NPDOrdered,
            NPDUnitsInStock,
            PictureTaken,
            ReasonDesc,
            UnitsInStock,
            IsOrdered,
            LocationName,
            LocationName_LOV,
            MSLType,
            Brand,
            Segment,
            HierarchyType,
            InStockQuantity,
            FacingQuantity,
            FacingCount,
            CategoryFacingCount,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_distributionaudit
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_distributor

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_distributor"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            DistributorId,
            DistributorSrcId,
            Country,
            Source,
            CreatedDate,
            DistributorCode,
            DistributorName,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_distributor
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_engagementrate

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_engagementrate"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            brand_org_code,
            country,
            child_stage,
            Month_Nm,
            Enolled_Member_Count,
            Engaged_Member_Count,
            Engagement_Rate,
            source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_engagementrate
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_event

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_event"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            EventId,
            EventSrcId,
            CreatorId,
            CreatorSrcId,
            CurrencyIsoCode,
            Country,
            Source,
            ActualAttendance,
            ActualCost,
            ActualMealCostPerAttendee,
            AdditionalItems,
            ApproverSnapshotId,
            AttendeesRequestingMeals,
            AttendeesWithMeals,
            AttendeeGeography,
            City,
            CommittedCost,
            CreatedDate,
            Description,
            DocumentationRequired,
            EstimatedAttendance,
            EstimatedCost,
            EventEndDate,
            EventEndDateKey,
            EventName,
            EventPlatform,
            EventStartDate,
            EventStartDateKey,
            EventType,
            EventType_LOV,
            EventSubType,
            EventSubType_LOV,
            ExplainAttendeeVariance,
            ExplainBudgetVariance,
            HCPsWithMeals,
            InvitedAttendees,
            LegitimateNeed,
            LocalEvent,
            Location,
            LocationAddressLine1,
            LocationAddressLine2,
            PostalCode,
            ProcessForHCPSelection,
            Purpose,
            RecordType,
            RecordType_LOV,
            State,
            Status,
            Status_LOV,
            TotalCostPerAttendee,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_event
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_enrollmentscorrectdaily

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_enrollmentscorrectdaily"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            region,
            country,
            sub_region,
            global_enroll_age_range_months,
            enrollment_year_month,
            enrollment_campaign_content,
            net_enrolled,
            utm_name,
            wic_status,
            enrollment_type,
            enrollment_type_reporting,
            media_channel,
            media_type,
            enrollment_campaign_source,
            utm_source,
            enrollment_campaign_medium,
            source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_EnrollmentsCorrectDaily
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_eventattendee

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_eventattendee"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            EventAttendeeId,
            EventAttendeeSrcId,
            EventId,
            EventSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            Country,
            Source,
            AttendeeName,
            AttendeeType,
            AttendanceType,
            CreatedDate,
            Currency,
            IsSigned,
            MealPreference,
            NumofAttended3rdInternationEvents,
            NumofAttended3rdpartyLocalEvents,
            NumofAttendedLocalEvents,
            NumofHospitalityEvents,
            Organisation,
            SignatureDate,
            Signee,
            Specialty,
            Status,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_eventattendee
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_eventbudget

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_eventbudget"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            EventBudgetId,
            EventBudgetSrcId,
            EventId,
            EventSrcId,
            Country,
            Source,
            Actual,
            Budget,
            BudgetName,
            Committed,
            CreatedDate,
            Currency,
            Estimate,
            EstimatedRemaining,
            EventCanceled,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_eventbudget
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_eventspeaker

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_eventspeaker"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            EventSpeakerSrcId,
            EventSpeakerId,
            SalesRepSrcId,
            SalesRepId,
            IsDeleted,
            EntryName,
            CreatedDate,
            LastModifiedDate,
            SystemModstamp,
            AccountSrcId,
            AccountId,
            ContractSrcId,
            ContractId,
            EndTime,
            EventSrcId,
            EventId,
            ExternalID,
            SignatureDatetime,
            SignatureId,
            SpeakerName,
            SpeakerSrcId,
            SpeakerId,
            StartTime,
            Status,
            Credentials,
            Attended3rdInternationalEvents,
            Attended3rdPartyLocalEcents,
            AttendedLocalEvents,
            NumberOfAttendedEvents,
            FairMarketValueRate,
            SpeakerFrequencyCheck,
            OverallAttendance,
            IsRetired,
            SpeakerMaxAvaibleTimeYTD,
            SpeakerLevel,
            SpeakerUsedTimeYTD,
            VendorCode,
            Country,
            Source,
            ETLDate,
            HashKey,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_eventspeaker
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_eventteammember

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_eventteammember"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            EventTeamMemberId,
            EventTeamMemberSrcId,
            EventId,
            EventSrcId,
            SalesRepId,
            SalesRepSrcId,
            Country,
            Source,
            CreatedDate,
            Name,
            Role,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_eventteammember
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_execproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_execproduct"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            ExecProductId,
            ExecProductSrcId,
            RecordTypeSrcID,
            RecordTypeId,
            RecordTypeName,
            Country,
            Source,
            Stage,
            Brand,
            Brand_LOV,
            BrandSegment,
            HandheldDesc,
            Category,
            CategoryGroup,
            ConversionCases,
            ConversionEaches,
            CreatedDate,
            EANCode,
            ExternalId1,
            ExternalId2,
            ExternalId3,
            ExternalId4,
            ExternalId5,
            IntelligentMapId,
            IntelligentMapLastUpd,
            isPrimaryDisplay,
            isSecondaryDisplay,
            ManualMapId,
            OnekeyId,
            ParentId,
            ProductDisplayName,
            ProductDesc,
            ProductGroup,
            ProductId,
            ProductRBCode,
            ProductStatus,
            ProductStatus_LOV,
            ProductTypeCode,
            ProductTypeCode_LOV,
            ProductTypeDesc,
            Sector,
            Segment,
            SegmentGroup,
            SegmentSubGroup,
            SubBrand,
            SubBrand_LOV,
            SubCategory,
            UnitOfMeasure,
            NoCyclePlans,
            NoDetails,
            NoMetrics,
            NoPromoItems,
            ParentProductId,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_execproduct
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_factmonthly

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_factmonthly"
view_definition = f""" 
SELECT
    f_source_time_stamp,
    f_inserted_time_stamp,
    d_customer_code,
    d_country_id,
    d_global_reason_code,
    d_primary_location_id,
    d_secondary_location_id,
    d_order_type,
    d_order_current_status_code,
    d_order_next_status_code,
    d_product_sku_code,
    d_invoice_type,
    d_gbs_customer,
    pfr_1_percent,
    pfr_2_percent,
    quantity_ordered_pfr_1,
    quantity_cancelled_pfr_1,
    quantity_open_pfr_1,
    quantity_ordered_pfr_2_cp,
    quantity_cancelled_pfr_2_cp,
    quantity_open_pfr_2_cp,
    quantity_ordered_pfr_2_po,
    quantity_cancelled_pfr_2_po,
    quantity_open_pfr_2_po,
    pfr_gap,
    quantity_open_ca,
    quantity_ordered_ca,
    quantity_cancelled_ca,
    quantity_shipped_ca,
    unit_price,
    extended_price,
    customer_code,
    customer_ship_to_code,
    customer_plan_to_code,
    customer_bill_to_code,
    customer_sold_to_code,
    country_id,
    pfr_week,
    global_reason_code,
    global_reason_code_desc,
    local_reason_code,
    local_reason_desc,
    secondary_location_id,
    primary_location_id,
    primary_supply_factory,
    secondary_supply_factory,
    order_number,
    order_type,
    order_type_desc,
    order_line_number,
    order_current_status_code,
    order_next_status_code,
    product_sku_code,
    product_sku_code_description,
    brand_code,
    brand_code_description,
    invoice_number,
    invoice_type,
    invoice_type_desc,
    f_pfr_year,
    f_pfr_month,
    f_country_id,
    cancel_date,
    actual_ship_to_date,
    supply_factory,
    order_date,
    requested_date,
    actual_ship_to_month,
    Order_Company_CC,
    Ship_Date,
    Actual_GI_Date,
    Planned_GI_Date,
    DC_Plant,
    DC_Plant_Desc,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_FactMonthly
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_hcpquestionnaire

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_hcpquestionnaire"
view_definition = f""" 
(
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                SurveyId,
                QuestionKey,
                Description,
                DateKey,
                Country,
                Source,
                ETLDate
            FROM
                { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_HCPQuestionnaire
            where
                DQ = 1
        ) as t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_hcpquestionnaireresponse

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_hcpquestionnaireresponse"
view_definition = f""" 
(
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                SurveyId,
                QuestionKey,
                ResponseCode,
                Description,
                DateKey,
                Country,
                Source,
                ETLDate
            FROM
                { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_HCPQuestionnaireResponse
            where
                DQ = 1
        ) as t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_hcptracker

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_hcptracker"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            FieldworkQuarter,
            StudyName,
            Brand,
            Granularity1,
            Granularity2,
            SampleSize,
            RecoShare,
            NPS,
            Notes,
            Type,
            Country,
            Source,
            SourceFile,
            ETLDate,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_hcptracker
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_hcptrackerindividual

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_hcptrackerindividual"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            FieldworkQuarter,
            StudyName,
            Brand,
            Granularity1,
            Granularity2,
            SampleSize,
            RecoShare,
            NPS,
            Notes,
            Type,
            Country,
            Source,
            SourceFile,
            ETLDate,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_hcptracker
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keyaccountplan

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keyaccountplan"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            KeyAccountPlanId,
            KeyAccountPlanSrcId,
            SalesRepId,
            SalesRepSrcId,
            IsDeleted,
            KeyAccountPlanName,
            StartDate,
            EndDate,
            CreatedDate,
            LastModifiedDate,
            LastActivityDate,
            LastViewedDate,
            LastReferencedDate,
            Strengths,
            Weaknesses,
            Opportunities,
            Threats,
            ExecAccountId,
            ExecAccountSrcId,
            Type,
            Description,
            Status,
            IsActive,
            PercentComplete,
            RecordType,
            SourceFile,
            ETLDate,
            Source,
            Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_KeyAccountPlan
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keyaccountplantactic

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keyaccountplantactic"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            KeyAccountPlanTacticId,
            KeyAccountPlanTacticSrcId,
            SalesRepId,
            SalesRepSrcId,
            IsDeleted,
            KeyAccountPlanTacticName,
            CreatedDate,
            LastModifiedDate,
            LastViewedDate,
            LastReferencedDate,
            KeyAccountPlanId,
            KeyAccountPlanSrcId,
            AccountTacticProgress,
            CompletedAccountTactics,
            ExecProductId,
            ExecProductSrcId,
            Status,
            TotalAccountTactics,
            SourceFile,
            ETLDate,
            Source,
            Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_keyaccountplantactic
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keyaccounttactic

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keyaccounttactic"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            KeyAccountTacticId,
            KeyAccountTacticSrcId,
            SalesRepId,
            SalesRepSrcId,
            IsDeleted,
            KeyAccountTacticName,
            CreatedDate,
            LastModifiedDate,
            ExecAccountId,
            ExecAccountSrcId,
            KeyAccountPlanId,
            KeyAccountPlanSrcId,
            KeyAccountPlanTacticId,
            KeyAccountPlanTacticSrcId,
            CompleteFlag,
            Description,
            ProductStrategy,
            Type,
            ProductTactic,
            RecordType,
            SourceFile,
            ETLDate,
            Source,
            Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_keyaccounttactic
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keyaccountteammember

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keyaccountteammember"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            KeyAccountTeamMemberId,
            KeyAccountTeamMemberSrcId,
            SalesRepId,
            SalesRepSrcId,
            IsDeleted,
            KeyAccountTeamMemberBusinessId,
            CreatedDate,
            LastModifiedDate,
            KeyAccountPlanId,
            KeyAccountPlanSrcId,
            Role,
            TeamMemberName,
            TeamMember,
            RecordType,
            SourceFile,
            ETLDate,
            Source,
            Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_keyaccountteammember
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keyactionitem

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keyactionitem"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            KeyActionItemId,
            KeyActionItemSrcId,
            SalesRepId,
            SalesRepSrcId,
            IsDeleted,
            KeyActionItemName,
            CreatedDate,
            LastModifiedDate,
            KeyAccountPlanId,
            KeyAccountPlanSrcId,
            KeyAccountTacticId,
            KeyAccountTacticSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            Assignee,
            CompletedBy,
            CompletedDate,
            Description,
            DueDate,
            KeyAccountPlanTacticSrcId,
            ShareWith,
            StartDate,
            Status,
            RecordType,
            SourceFile,
            ETLDate,
            Source,
            Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_keyactionitem
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keymessages

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keymessages"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            KeyMessagesId,
            KeyMessagesSrcId,
            CallId,
            CallSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            PresentationId,
            PresentationSrcId,
            ContentId,
            ContentDesc,
            ContentType,
            TxnKey,
            Country,
            Source,
            AttendeeType,
            CallDate,
            CreatedDate,
            DisplayOrder,
            Duration,
            ExecProductGroupId,
            ExecProductGroupSrcId,
            KeyMessage,
            KeyMessageSrcId,
            Reaction,
            Reaction_LOV,
            Segment,
            StartTime,
            SystemModstamp,
            Response1,
            Response2,
            Response3,
            Response4,
            Response5,
            Response6,
            PowerDetailing,
            DetailingType,
            AttendeePresence,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_keymessages
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_keymessagesdetails

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_keymessagesdetails"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            KeyMessagesDetailsId,
            KeyMessagesDetailsSrcId,
            KeyMessagesId,
            KeyMessagesSrcId,
            Country,
            Source,
            PageReaction,
            PageReaction_LOV,
            PageReactionRemark,
            PageDuration,
            ETLDate,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_keymessagesdetails
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_landglobaluniversekpi

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_landglobaluniversekpi"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            LastdayMonth,
            Specialty,
            KPI,
            KPIName,
            KPIValue,
            Source,
            Country,
            SourceFile,
            ETLDate,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_LandGlobalUniverseKpi
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_medicalcountry

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_medicalcountry"
view_definition = f""" 
(
    Select
        *
    FROM
        { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_MedicalCountry
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_multichannel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_multichannel"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            MultiChannelId,
            MultiChannelSrcId,
            CallId,
            CallSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            SentMessageId,
            SentMessageSrcId,
            StartDate,
            Country,
            Source,
            ClientName,
            ClientOS,
            ClientType,
            CLMLatitude,
            CLMLocationServices,
            CLMLongitude,
            CreatedDate,
            DeviceType,
            LineOfBusiness,
            MessageTemplateUsed,
            PitcherAction,
            PitcherActivityChannel,
            PitcherCustomerChannelUsed,
            RecordType,
            RecordType_LOV,
            TerritoryName,
            TotalDuration,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            VExternalId,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_MultiChannel
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_multichannelactivityline

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_multichannelactivityline"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            MultiChannelActivityLineId,
            MultiChannelActivityLineSrcId,
            ExecProductSrcId,
            PresentationSrcId,
            Country,
            Source,
            ActivityDateKey,
            CreatedDate,
            DetailGroupSrcId,
            Duration,
            EventSubType,
            EventType,
            KeyMessageSrcId,
            MultiChannelActivityId,
            MultiChannelActivitySrcId,
            Reaction,
            RecordType,
            RecordTypeId,
            ViewOrder,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            PitcherContentId,
            PitcherContentName,
            PitcherContentCategory,
            PitcherContentSubCategory,
            PitcherContentTopic,
            PitcherContentLanguage,
            PitcherContentKeyword,
            PitcherContentURL,
            PitcherSurveyQuestion,
            PitcherSurveyAnswer,
            PitcherContentGroup,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_MultiChannelActivityLine
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_multichannelconsent

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_multichannelconsent"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            MultiChannelConsentId,
            MultiChannelConsentSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            Country,
            Source,
            CaptureDate,
            CaptureDateKey,
            ChannelSource,
            ChannelSource_LOV,
            ChannelValue,
            CreatedDate,
            DetailGroupId,
            DetailGroupSrcId,
            OptExpirationDate,
            OptExpirationDateKey,
            OptOutEventType,
            OptType,
            SignatureDate,
            SignatureDateKey,
            SignatureId,
            SubChannel,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_multichannelconsent
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_myrbcompetencyscores

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_myrbcompetencyscores"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            UserId,
            UserSrcId,
            UserName,
            ItemTypeID,
            ItemID,
            ItemRevisionDate,
            ItemRevisionDateKey,
            ItemRevisionNumber,
            IterationLocale,
            QuizName,
            Iteration,
            InitialAccessDate,
            InitialAccessDateKey,
            LastAccessDate,
            LastAccessDateKey,
            Finished,
            Completed,
            CompletionDate,
            CompletionDateKey,
            QuestionsAsked,
            QuestionsAnswered,
            QuestionsCorrect,
            PassingPercentage,
            ScorePercent,
            Evaluation,
            QuestionNumber,
            Answered,
            AnsweredCorrectly,
            QuestionText,
            CorrectAnswer,
            UserChoice,
            Country,
            CountryName,
            UserSecurityDomain,
            UserEmailId,
            UserActive,
            EmployeeStatus,
            UserJobFunction,
            UserJobSubFunction,
            UserJobCode,
            UserJobTitle,
            UserBand,
            UserManagementLevel,
            JobLocation,
            ManagerFirstName,
            ManagerLastName,
            ManagerEmailId,
            AssignmentDateKey,
            AssignmentDate,
            HashKey,
            Source,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_MyRBCompetencyScores
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_ordermaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_ordermaster"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            country,
            shopify_order_id,
            order_name,
            order_number,
            txn_type_code,
            txn_subtype_code,
            fulfillment_status,
            fulfillments_id,
            source_name,
            txn_channel_code,
            updated_at,
            order_date,
            cancel_reason,
            cancelled_at,
            confirmed,
            currency,
            tax_amt,
            total_price,
            total_discount,
            shipping_amt,
            net_amt,
            gross_amt,
            shopify_customer_id,
            discount_applications_target_type,
            discount_applications_type,
            discount_applications_value,
            discount_applications_value_type,
            discount_codes_type,
            discount_code,
            note,
            processing_method,
            tags,
            total_weight,
            language,
            billing_address_city,
            billing_address_company,
            billing_address_country,
            billing_address_country_code,
            billing_address_province,
            billing_address_province_code,
            billing_address_zip,
            shipping_address_city,
            shipping_address_company,
            shipping_address_country,
            shipping_address_country_code,
            shipping_address_province,
            shipping_address_province_code,
            shipping_address_zip,
            hash_email,
            hash_billing_address1,
            hash_billing_address2,
            hash_shipping_address1,
            hash_shipping_address2,
            hash_phone,
            brand,
            order_type,
            has_premium_flag,
            brand_org_code,
            region,
            rec_create_timestamp,
            rec_create_user_name,
            data_source,
            cdp_order_num,
            bill_individual_id,
            bill_hh_id,
            txn_source_code,
            customer_orders_count,
            customer_accept_marketing,
            customer_total_spent,
            tender,
            master_order_id,
            snipp_member_id,
            transaction_id,
            ct_user_id,
            ct_receipt_id,
            yotpo_customer_id,
            loyalty_idn_customer_id,
            master_order_index,
            rb_id,
            purchase_type,
            source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ordermaster
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_person

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_person"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            PersonId,
            PersonSrcId,
            StartDate,
            EndDate,
            IsLatest,
            IsCurrent,
            ParentAccountId,
            ParentAccountSrcId,
            PersonType_LOV,
            PrimaryMedicalSpecialty_LOV,
            SecondaryMedicalSpecialty_LOV,
            Status_LOV,
            Classification_LOV,
            ReportingSpecialty_LOV,
            ReportingSpecialty,
            PhysicianRegistrationCode,
            SourceFile,
            IsDeleted,
            LastName,
            Firstname,
            Salutation,
            FormattedName,
            PersonType,
            PersonSubType,
            HCPPersona,
            Classification,
            Status,
            SuffixName,
            AddressLine2,
            AddressLine3,
            Brick,
            Region,
            PrimaryMedicalSpecialty,
            SecondaryMedicalSpecialty,
            AddressLine1,
            City,
            State,
            PostalCode,
            Country,
            Latitude,
            ThirdPartyKeyID,
            Longitude,
            Phone,
            MobilePhone,
            Email,
            SocialMediaID,
            HasOptedOutOfEmail,
            HasOptedOutOfFax,
            DoNotCall,
            CreatedDate,
            LastModifiedDate,
            Source,
            ETLDate,
            ExternalId1,
            ExternalId2,
            PreferredCommunicationChannel,
            SecondaryEmail,
            HealthClassification,
            HealthSegmentation,
            NutritionSegmentation,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_person
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_personrating

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_personrating"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            PersonId,
            TenantId,
            SPECIALITY_RB,
            NUMBER_OF_RECOMMENDATIONS,
            CATEGORY,
            Country,
            Source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_personrating
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_posmaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_posmaudit"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            POSMAuditId,
            POSMAuditSrcId,
            CallId,
            CallSrcId,
            CycleId,
            CycleSrcId,
            EndDate,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            StartDate,
            UserTerritoryId,
            Country,
            Source,
            ActivityDateKey,
            CreatedDate,
            IsAudited,
            IsCompliant,
            PictureTaken,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_posmaudit
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_presentation

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_presentation"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            PresentationId,
            PresentationSrcId,
            EndDate,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            StartDate,
            Country,
            Source,
            CreatedDate,
            Description,
            PresentationName,
            PresentationType,
            PresentationType_LOV,
            Status,
            VaultDocId,
            Brand,
            Brand_LOV,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_presentation
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_productknowledge

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_productknowledge"
view_definition = f""" 
SELECT
    userid,
    user_details,
    username,
    email,
    user_groups,
    first_name,
    last_name,
    courseid,
    course,
    language,
    training_mode,
    due_date,
    date_completed,
    time_completed,
    completion_date,
    required_lessons_completed,
    required_lessons,
    time_spent,
    time_spent_h_mm,
    average_score,
    progress,
    progress_percent_number,
    progress_percent,
    full_name,
    time_spent_minutes,
    user_status,
    assigned_status,
    secondary_display_name,
    month_id,
    date_id,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ProductKnowledge
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_productlisting

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_productlisting"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            `Hashkey`,
            `ProductListingId`,
            `ProductListingSrcId`,
            `Country`,
            `Currency`,
            `CreatedDate`,
            `CreatedById`,
            `AccountId`,
            `AccountSrcId`,
            `startDate`,
            `EndDate`,
            `IsLatest`,
            `Comments`,
            `DeListedReason`,
            `ProductId`,
            `ProductSrcId`,
            `Status`,
            `Source`,
            `IsDeleted`,
            `CreatedBySrcId`,
            `LastModifiedDate`,
            `ETLDate`,
            `SourceFile`
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ProductListing
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON LOWER(p.PartitionColumn1) = LOWER(t1.Country)
    AND LOWER(p.PartitionColumn2) = LOWER(t1.Source)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_productmetrics

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_productmetrics"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            ProdMetricsId,
            ProdMetricsSrcId,
            StartDate,
            EndDate,
            IsLatest,
            IsCurrent,
            HashKey,
            IsDeleted,
            Name,
            CurrencyIsoCode,
            CreatedDate,
            CreatedById,
            LastModifiedDate,
            LastModifiedById,
            ExecPersonId,
            ExecPersonSrcId,
            ProductGroupId,
            ProductGroupSrcId,
            External_ID,
            Detail_Group,
            BrandPotential,
            RB_Brand_Advocacy,
            Stage1_BrandAdvocacy,
            Stage2_BrandAdvocacy,
            Stage3_BrandAdvocacy,
            Stage4_BrandAdvocacy,
            BTR1,
            BTR2,
            BTR3,
            Source_Filename,
            ETLDate,
            Source,
            Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_productmetrics
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_productmetricshistory

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_productmetricshistory"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            ProdMetricsId,
            ProdMetricsSrcId,
            StartDate,
            EndDate,
            IsLatest,
            IsDeleted,
            Name,
            CurrencyIsoCode,
            ExecPersonId,
            ExecPersonSrcId,
            ProductGroupId,
            ProductGroupSrcId,
            External_ID,
            Detail_Group,
            BrandPotential,
            RB_Brand_Advocacy,
            Stage1_BrandAdvocacy,
            Stage2_BrandAdvocacy,
            Stage3_BrandAdvocacy,
            Stage4_BrandAdvocacy,
            BTR1,
            BTR2,
            BTR3,
            Source,
            Country,
            CreatedDate,
            CreatedById,
            LastModifiedDate,
            LastModifiedById,
            Source_Filename,
            ETLDate,
            HashKey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_productmetrics
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_questionresponse

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_questionresponse"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            QuestionResponseId,
            QuestionResponseSrcId,
            SurveyQuestionId,
            SurveyQuestionSrcId,
            SurveyTargetId,
            SurveyTargetSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            CallId,
            CallSrcId,
            AccountId,
            AccountSrcId,
            Country,
            Source,
            AdditionalComment,
            CreatedById,
            CreatedDate,
            CurrencyIsoCode,
            Date,
            ExternalId,
            InactiveCondition,
            IsLocked,
            LastModifiedById,
            MaxScore,
            MayEdit,
            RecordTypeId,
            Required,
            Score,
            SurveyResponseCode,
            SurveyResponse,
            SystemModstamp,
            Type,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_questionresponse
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_rbgifts

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_rbgifts"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            RBGiftsId,
            RBGiftsSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            SalesRepId,
            SalesRepSrcId,
            Country,
            Source,
            CreatedDate,
            FrequencyCheckCultural,
            FrequencyCheckPractice,
            NumberofCulturalGiftsSent,
            NumberOfPracticeRelatedGiftsSent,
            SystemDate,
            TotalValueOfGiftsSent,
            Year,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_rbgifts
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_rbgiftsline

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_rbgiftsline"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            RBGiftsLineId,
            RBGiftsLineSrcId,
            RBGiftsId,
            RBGiftsSrcId,
            Country,
            Source,
            ApprovalStatus,
            ConvertedCurrencyAmount,
            CreatedDate,
            CurrencyIsoCode,
            DescriptionOfGift,
            EstimatedCostOfGift,
            GiftType,
            Occasion,
            OccasionSubType,
            PurposeOfGift,
            ReasonForGift,
            Remark,
            ValueOfGift,
            WhyGiftIsAppropriate,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_rbgiftsline
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_route

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_route"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            RouteId,
            RouteSrcId,
            RouteName,
            Source,
            Country,
            SalesRepId,
            SalesRepSrcId,
            RouteType,
            RouteType_LOV,
            Channel,
            Channel_LOV,
            Status,
            Status_LOV,
            IsDeleted,
            ETLDate,
            CreatedDate,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_route
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_routeplan

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_routeplan"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            RoutePlanId,
            RoutePlanSrcId,
            RouteId,
            RouteSrcId,
            VisitDate,
            VisitDateKey,
            VisitConfirmationStatus,
            Source,
            Country,
            SalesRepId,
            SalesRepSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            isDeleted,
            ETLDate,
            CreatedDate,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_routeplan
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesorder

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesorder"
view_definition = f"""
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            SalesOrderId,
            SalesOrderSrcId,
            CallId,
            CallSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            InvoiceNumber,
            Country,
            Source,
            BillingAddressLine1,
            BillingAddressLine2,
            BillingCity,
            BillingCountry,
            BillingPostalCode,
            BillingState,
            CreatedDate,
            Currency,
            CustPONumber,
            DeliveryDateKey,
            DeliveryStatus,
            DeliveryStatus_LOV,
            DeliverySrcId,
            OrderSrcId,
            ExternalDeliveryId,
            ExternalOrderId,
            SalesOrderHeaderId,
            OrderAmountDiscount,
            OrderAmountGross,
            OrderAmountNet,
            OrderDateKey,
            OrderQuantityDelivered,
            OrderQuantityFree,
            OrderQuantityOrdered,
            OrderStatus,
            OrderStatus_LOV,
            OrderType,
            OrderType_LOV,
            RB_Distributor_Discount_Amount__c,
            ShipAddressLine1,
            ShipAddressLine2,
            ShipCity,
            ShipCountry,
            ShipPostalCode,
            ShipState,
            WholesalerId,
            WholesalerSrcId,
            PaymentTerm,
            ActualDeliveryValue,
            ProductCatalogue,
            Pricelist,
            WholesalerAccountId,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_salesorder
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesorderitem

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesorderitem"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            SalesOrderItemId,
            SalesOrderItemSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesOrderId,
            SalesOrderSrcId,
            Country,
            Source,
            CreatedDate,
            Currency,
            DeliveryStatus,
            OrderStatus_LOV,
            OrderStatus,
            DeliveryStatus_LOV,
            IsDiscounted,
            IsFreeGoods,
            ItemAmountDiscount,
            ItemAmountGross,
            ItemAmountNet,
            ItemQuantityDelivered,
            ItemQuantityFree,
            ItemQuantityOrdered,
            OrderDateKey,
            ProductType,
            ProductType_LOV,
            ActualDeliveryValue,
            ItemDistributorStatus,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_salesorderitem
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesrep_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesrep_2"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            SalesRepId,
            SalesRepSrcId,
            TerritoryType,
            StartDate,
            EndDate,
            IsLatest,
            IsCurrent,
            Country,
            Source,
            Channel,
            Channel_LOV,
            CreatedDate,
            DisplayName,
            Email,
            Address,
            City,
            State,
            PostalCode,
            ExternalId,
            ExternalId2,
            FirstName,
            LastName,
            ManagerId,
            ManagerSrcId,
            ManualTeamOverride,
            SalesRepProfile,
            SalesRepProfile_LOV,
            CASE 
                WHEN Source = 'Newspage_PH' THEN 
                    CASE 
                        WHEN LEFT(SalesRepProfile_LOV, 1) = 'S' THEN 'O'
                        ELSE LEFT(SalesRepProfile_LOV, 1)
                    END
                ELSE 'O'
            END
            AS RouteType,
            SalesRepStatus,
            SalesRepStatus_LOV,
            SalesTeamName,
            SalesTeamName_LOV,
            Username,
            HashKey,
            ETLDate,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_salesrep_2
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesrep_hierarchy_newspage_ph

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesrep_hierarchy_newspage_ph"
view_definition = f""" 
(
    with cte_salesrep_newspage_ph_hierarchy as (
        SELECT
            root_lvl_1.SalesRepId as lvl_1_salesrepid,
            root_lvl_2.SalesRepId as lvl_2_salesrepid,
            root_lvl_3.SalesRepId as lvl_3_salesrepid,
            root_lvl_4.SalesRepId as lvl_4_salesrepid,
            root_lvl_5.SalesRepId as lvl_5_salesrepid,
            root_lvl_6.SalesRepId as lvl_6_salesrepid,
            root_lvl_7.SalesRepId as lvl_7_salesrepid,
            root_lvl_8.SalesRepId as lvl_8_salesrepid,
            root_lvl_1.DisplayName AS lvl_1_salesrep,
            root_lvl_2.DisplayName AS lvl_2_salesrep,
            root_lvl_3.DisplayName AS lvl_3_salesrep,
            root_lvl_4.DisplayName AS lvl_4_salesrep,
            root_lvl_5.DisplayName AS lvl_5_salesrep,
            root_lvl_6.DisplayName AS lvl_6_salesrep,
            root_lvl_7.DisplayName AS lvl_7_salesrep,
            root_lvl_8.DisplayName AS lvl_8_salesrep,
            root_lvl_1.source,
            root_lvl_1.Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_1
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_2 ON root_lvl_1.SalesRepId = root_lvl_2.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_3 ON root_lvl_2.SalesRepId = root_lvl_3.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_4 ON root_lvl_3.SalesRepId = root_lvl_4.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_5 ON root_lvl_4.SalesRepId = root_lvl_5.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_6 ON root_lvl_5.SalesRepId = root_lvl_6.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_7 ON root_lvl_6.SalesRepId = root_lvl_7.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_8 ON root_lvl_7.SalesRepId = root_lvl_8.ManagerId
        WHERE
            root_lvl_1.IsLatest = 'true'
            AND (
                root_lvl_2.IsLatest = 'true'
                OR root_lvl_2.IsLatest IS NULL
            )
            AND (
                root_lvl_3.IsLatest = 'true'
                OR root_lvl_3.IsLatest IS NULL
            )
            AND (
                root_lvl_4.IsLatest = 'true'
                OR root_lvl_4.IsLatest IS NULL
            )
            AND (
                root_lvl_5.IsLatest = 'true'
                OR root_lvl_5.IsLatest IS NULL
            )
            AND (
                root_lvl_6.IsLatest = 'true'
                OR root_lvl_6.IsLatest IS NULL
            )
            AND (
                root_lvl_7.IsLatest = 'true'
                OR root_lvl_7.IsLatest IS NULL
            )
            AND (
                root_lvl_8.IsLatest = 'true'
                OR root_lvl_8.IsLatest IS NULL
            )
            AND root_lvl_1.ManagerId IS NULL
            AND root_lvl_1.source IN ('Newspage_PH')
    )
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                distinct lvl_1_salesrepid AS salesrepid,
                lvl_1_salesrep,
                NULL AS lvl_2_salesrep,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_1_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_2_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_2_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_3_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_3_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_4_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_4_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_5_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_5_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_6_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_6_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_7_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                lvl_6_salesrep,
                lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_7_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_8_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                lvl_6_salesrep,
                lvl_7_salesrep,
                lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_newspage_ph_hierarchy
            WHERE
                lvl_8_salesrepid IS NOT NULL
        ) AS t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesrep_hierarchy_veeva

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesrep_hierarchy_veeva"
view_definition = f""" 
(
    with cte_salesrep_veeva_hierarchy as (
        SELECT
            root_lvl_1.SalesRepId as lvl_1_salesrepid,
            root_lvl_2.SalesRepId as lvl_2_salesrepid,
            root_lvl_3.SalesRepId as lvl_3_salesrepid,
            root_lvl_4.SalesRepId as lvl_4_salesrepid,
            root_lvl_5.SalesRepId as lvl_5_salesrepid,
            root_lvl_6.SalesRepId as lvl_6_salesrepid,
            root_lvl_7.SalesRepId as lvl_7_salesrepid,
            root_lvl_8.SalesRepId as lvl_8_salesrepid,
            root_lvl_1.DisplayName AS lvl_1_salesrep,
            root_lvl_2.DisplayName AS lvl_2_salesrep,
            root_lvl_3.DisplayName AS lvl_3_salesrep,
            root_lvl_4.DisplayName AS lvl_4_salesrep,
            root_lvl_5.DisplayName AS lvl_5_salesrep,
            root_lvl_6.DisplayName AS lvl_6_salesrep,
            root_lvl_7.DisplayName AS lvl_7_salesrep,
            root_lvl_8.DisplayName AS lvl_8_salesrep,
            root_lvl_1.source,
            root_lvl_1.Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_1
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_2 ON root_lvl_1.SalesRepId = root_lvl_2.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_3 ON root_lvl_2.SalesRepId = root_lvl_3.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_4 ON root_lvl_3.SalesRepId = root_lvl_4.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_5 ON root_lvl_4.SalesRepId = root_lvl_5.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_6 ON root_lvl_5.SalesRepId = root_lvl_6.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_7 ON root_lvl_6.SalesRepId = root_lvl_7.ManagerId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 root_lvl_8 ON root_lvl_7.SalesRepId = root_lvl_8.ManagerId
        WHERE
            root_lvl_1.IsLatest = 'true'
            AND (
                root_lvl_2.IsLatest = 'true'
                OR root_lvl_2.IsLatest IS NULL
            )
            AND (
                root_lvl_3.IsLatest = 'true'
                OR root_lvl_3.IsLatest IS NULL
            )
            AND (
                root_lvl_4.IsLatest = 'true'
                OR root_lvl_4.IsLatest IS NULL
            )
            AND (
                root_lvl_5.IsLatest = 'true'
                OR root_lvl_5.IsLatest IS NULL
            )
            AND (
                root_lvl_6.IsLatest = 'true'
                OR root_lvl_6.IsLatest IS NULL
            )
            AND (
                root_lvl_7.IsLatest = 'true'
                OR root_lvl_7.IsLatest IS NULL
            )
            AND (
                root_lvl_8.IsLatest = 'true'
                OR root_lvl_8.IsLatest IS NULL
            )
            AND root_lvl_1.ManagerId IS NULL
            AND root_lvl_1.source IN (
                'Veeva_IFCN_LATAM',
                'Veeva_IFCN_NA',
                'Veeva',
                'Universal'
            )
    )
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                distinct lvl_1_salesrepid AS salesrepid,
                lvl_1_salesrep,
                NULL AS lvl_2_salesrep,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_1_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_2_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_2_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_3_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_3_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_4_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_4_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_5_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_5_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_6_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                lvl_6_salesrep,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_6_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_7_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                lvl_6_salesrep,
                lvl_7_salesrep,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_7_salesrepid IS NOT NULL
            UNION
            select
                distinct lvl_8_salesrepid AS salesrepid,
                lvl_1_salesrep,
                lvl_2_salesrep,
                lvl_3_salesrep,
                lvl_4_salesrep,
                lvl_5_salesrep,
                lvl_6_salesrep,
                lvl_7_salesrep,
                lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_veeva_hierarchy
            WHERE
                lvl_8_salesrepid IS NOT NULL
        ) AS t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_userterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_userterritory_2"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            UserTerritoryId,
            UserTerritorySrcId,
            U.SalesRepId,
            U.SalesRepSrcId,
            S.TerritoryType,
            SalesTerritoryId,
            SalesTerritorySrcId,
            IsActive,
            CAST(U.StartDate as INT),
            U.EndDate,
            U.IsLatest,
            U.IsCurrent,
            U.LastModifiedDate,
            U.LastModifiedById,
            U.SystemModstamp,
            U.Source_Filename,
            U.hashKey,
            U.ETLDate,
            U.source,
            U.Country
        FROM
            (
                SELECT
                    *
                FROM
                    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_userterritory_2
                WHERE
                    DQ = 1
            ) AS U
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 AS S ON S.SalesRepId = U.SalesRepId
            AND S.IsLatest = 'true'
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesterritory_2"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            SalesTerritoryId,
            SalesTerritorySrcId,
            StartDate,
            EndDate,
            IsLatest,
            IsCurrent,
            TerritoryCategory,
            GeotreeLevel,
            TerritoryName,
            IsParent,
            ParentTerritoryId,
            ParentTerritorySrcId,
            TerritoryCycleTeam,
            Description,
            ExternalId,
            Country,
            source,
            LastModifiedDate,
            LastModifiedById,
            SourceFile,
            hashKey,
            ETLDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_salesterritory_2
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesrep_territory_hierarchy

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy"
view_definition = f""" 
(
    with cte_territiory_hierarchy as (
        SELECT
            root_lvl_1.salesterritoryid as lvl1id_salesterritoryid,
            root_lvl_2.salesterritoryid as lvl2id_salesterritoryid,
            root_lvl_3.salesterritoryid as lvl3id_salesterritoryid,
            root_lvl_4.salesterritoryid as lvl4id_salesterritoryid,
            root_lvl_5.salesterritoryid as lvl5id_salesterritoryid,
            root_lvl_6.salesterritoryid as lvl6id_salesterritoryid,
            root_lvl_7.salesterritoryid as lvl7id_salesterritoryid,
            root_lvl_8.salesterritoryid as lvl8id_salesterritoryid,
            root_lvl_1.TerritoryName AS lvl_1_territory,
            root_lvl_2.TerritoryName AS lvl_2_territory,
            root_lvl_3.TerritoryName AS lvl_3_territory,
            root_lvl_4.TerritoryName AS lvl_4_territory,
            root_lvl_5.TerritoryName AS lvl_5_territory,
            root_lvl_6.TerritoryName AS lvl_6_territory,
            root_lvl_7.TerritoryName AS lvl_7_territory,
            root_lvl_8.TerritoryName AS lvl_8_territory,
            root_lvl_1.source,
            root_lvl_1.Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_1
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_2 ON root_lvl_1.SalesTerritoryId = root_lvl_2.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_3 ON root_lvl_2.SalesTerritoryId = root_lvl_3.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_4 ON root_lvl_3.SalesTerritoryId = root_lvl_4.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_5 ON root_lvl_4.SalesTerritoryId = root_lvl_5.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_6 ON root_lvl_5.SalesTerritoryId = root_lvl_6.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_7 ON root_lvl_6.SalesTerritoryId = root_lvl_7.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_8 ON root_lvl_7.SalesTerritoryId = root_lvl_8.ParentTerritoryId
        WHERE
            root_lvl_1.IsLatest = 'true'
            AND (
                root_lvl_2.IsLatest = 'true'
                OR root_lvl_2.IsLatest IS NULL
            )
            AND (
                root_lvl_3.IsLatest = 'true'
                OR root_lvl_3.IsLatest IS NULL
            )
            AND (
                root_lvl_4.IsLatest = 'true'
                OR root_lvl_4.IsLatest IS NULL
            )
            AND (
                root_lvl_5.IsLatest = 'true'
                OR root_lvl_5.IsLatest IS NULL
            )
            AND (
                root_lvl_6.IsLatest = 'true'
                OR root_lvl_6.IsLatest IS NULL
            )
            AND (
                root_lvl_7.IsLatest = 'true'
                OR root_lvl_7.IsLatest IS NULL
            )
            AND (
                root_lvl_8.IsLatest = 'true'
                OR root_lvl_8.IsLatest IS NULL
            )
            AND root_lvl_1.parentterritoryid IS NULL --  AND (root_lvl_1.source != 'Universal' AND root_lvl_1.Country != 'FR')
    ),
    cte_salesrep_hierarchy AS (
        SELECT
            lvl1id_salesterritoryid,
            lvl2id_salesterritoryid,
            lvl3id_salesterritoryid,
            lvl4id_salesterritoryid,
            lvl5id_salesterritoryid,
            lvl6id_salesterritoryid,
            lvl7id_salesterritoryid,
            lvl8id_salesterritoryid,
            lvl_1_territory,
            lvl_2_territory,
            lvl_3_territory,
            lvl_4_territory,
            lvl_5_territory,
            lvl_6_territory,
            lvl_7_territory,
            lvl_8_territory,
            SR_root_lvl_1.SalesRepId AS lvl_1_salesrepid,
            SR_root_lvl_2.SalesRepId AS lvl_2_salesrepid,
            SR_root_lvl_3.SalesRepId AS lvl_3_salesrepid,
            SR_root_lvl_4.SalesRepId AS lvl_4_salesrepid,
            SR_root_lvl_5.SalesRepId AS lvl_5_salesrepid,
            SR_root_lvl_6.SalesRepId AS lvl_6_salesrepid,
            SR_root_lvl_7.SalesRepId AS lvl_7_salesrepid,
            SR_root_lvl_8.SalesRepId AS lvl_8_salesrepid,
            SR_root_lvl_1.DisplayName AS lvl_1_salesrep,
            SR_root_lvl_2.DisplayName AS lvl_2_salesrep,
            SR_root_lvl_3.DisplayName AS lvl_3_salesrep,
            SR_root_lvl_4.DisplayName AS lvl_4_salesrep,
            SR_root_lvl_5.DisplayName AS lvl_5_salesrep,
            SR_root_lvl_6.DisplayName AS lvl_6_salesrep,
            SR_root_lvl_7.DisplayName AS lvl_7_salesrep,
            SR_root_lvl_8.DisplayName AS lvl_8_salesrep,
            cte.source,
            cte.Country
        FROM
            cte_territiory_hierarchy cte
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_1 ON cte.lvl1id_salesterritoryid = UT_root_lvl_1.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_1 ON UT_root_lvl_1.SalesRepId = SR_root_lvl_1.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_2 ON cte.lvl2id_salesterritoryid = UT_root_lvl_2.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_2 ON UT_root_lvl_2.SalesRepId = SR_root_lvl_2.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_3 ON cte.lvl3id_salesterritoryid = UT_root_lvl_3.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_3 ON UT_root_lvl_3.SalesRepId = SR_root_lvl_3.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_4 ON cte.lvl4id_salesterritoryid = UT_root_lvl_4.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_4 ON UT_root_lvl_4.SalesRepId = SR_root_lvl_4.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_5 ON cte.lvl5id_salesterritoryid = UT_root_lvl_5.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_5 ON UT_root_lvl_5.SalesRepId = SR_root_lvl_5.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_6 ON cte.lvl6id_salesterritoryid = UT_root_lvl_6.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_6 ON UT_root_lvl_6.SalesRepId = SR_root_lvl_6.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_7 ON cte.lvl7id_salesterritoryid = UT_root_lvl_7.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_7 ON UT_root_lvl_7.SalesRepId = SR_root_lvl_7.SalesRepId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2 UT_root_lvl_8 ON cte.lvl8id_salesterritoryid = UT_root_lvl_8.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_8 ON UT_root_lvl_8.SalesRepId = SR_root_lvl_8.SalesRepId
        WHERE
            SR_root_lvl_1.ManagerId IS NULL
            AND (
                SR_root_lvl_1.IsLatest = 'true'
                OR SR_root_lvl_1.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_2.IsLatest = 'true'
                OR SR_root_lvl_2.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_3.IsLatest = 'true'
                OR SR_root_lvl_3.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_4.IsLatest = 'true'
                OR SR_root_lvl_4.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_5.IsLatest = 'true'
                OR SR_root_lvl_5.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_6.IsLatest = 'true'
                OR SR_root_lvl_6.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_7.IsLatest = 'true'
                OR SR_root_lvl_7.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_8.IsLatest = 'true'
                OR SR_root_lvl_8.IsLatest IS NULL
            )
            AND (
                UT_root_lvl_1.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_1.EndDate IS NULL
            )
            AND (
                UT_root_lvl_2.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_2.EndDate IS NULL
            )
            AND (
                UT_root_lvl_3.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_3.EndDate IS NULL
            )
            AND (
                UT_root_lvl_4.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_4.EndDate IS NULL
            )
            AND (
                UT_root_lvl_5.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_5.EndDate IS NULL
            )
            AND (
                UT_root_lvl_6.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_6.EndDate IS NULL
            )
            AND (
                UT_root_lvl_7.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_7.EndDate IS NULL
            )
            AND (
                UT_root_lvl_8.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_8.EndDate IS NULL
            )
            AND cte.source IN ('Cegedim 46 File', 'Newspage_PH', 'Universal')
    )
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                distinct lvl1id_salesterritoryid as salesterritoryid,
                lvl_1_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                NULL AS lvl_2_territory,
                NULL AS lvl_2_salesrep,
                NULL AS lvl_3_territory,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_territory,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl1id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl2id_salesterritoryid as salesterritoryid,
                lvl_2_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                NULL AS lvl_3_territory,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_territory,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl2id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl3id_salesterritoryid as salesterritoryid,
                lvl_3_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                NULL AS lvl_4_territory,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl3id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl4id_salesterritoryid as salesterritoryid,
                lvl_4_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl4id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl5id_salesterritoryid as salesterritoryid,
                lvl_5_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl5id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl6id_salesterritoryid as salesterritoryid,
                lvl_6_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                lvl_6_territory,
                lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl6id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl7id_salesterritoryid as salesterritoryid,
                lvl_7_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                lvl_6_territory,
                lvl_6_salesrep,
                lvl_7_territory,
                lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl7id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl8id_salesterritoryid as salesterritoryid,
                lvl_8_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                lvl_6_territory,
                lvl_6_salesrep,
                lvl_7_territory,
                lvl_7_salesrep,
                lvl_8_territory,
                lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl8id_salesterritoryid IS NOT NULL
        ) AS t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesrep_territory_hierarchy_knitted

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy_knitted"
view_definition = f""" 
SELECT
    s.salesterritoryid,
    s.salesrepid,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_1_territory
        ELSE s.lvl_1_territory
    END AS lvl_1_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_2_territory
        ELSE s.lvl_2_territory
    END AS lvl_2_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_3_territory
        ELSE s.lvl_3_territory
    END AS lvl_3_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_4_territory
        ELSE s.lvl_4_territory
    END AS lvl_4_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_5_territory
        ELSE s.lvl_5_territory
    END AS lvl_5_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_6_territory
        ELSE s.lvl_6_territory
    END AS lvl_6_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_7_territory
        ELSE s.lvl_7_territory
    END AS lvl_7_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_8_territory
        ELSE s.lvl_8_territory
    END AS lvl_8_territory,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_1_salesrep
        ELSE s.lvl_1_salesrep
    END AS lvl_1_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_2_salesrep
        ELSE s.lvl_2_salesrep
    END AS lvl_2_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_3_salesrep
        ELSE s.lvl_3_salesrep
    END AS lvl_3_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_4_salesrep
        ELSE s.lvl_4_salesrep
    END AS lvl_4_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_5_salesrep
        ELSE s.lvl_5_salesrep
    END AS lvl_5_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_6_salesrep
        ELSE s.lvl_6_salesrep
    END AS lvl_6_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_7_salesrep
        ELSE s.lvl_7_salesrep
    END AS lvl_7_salesrep,
    CASE
        WHEN s2.salesterritoryid IS NOT NULL THEN s2.lvl_8_salesrep
        ELSE s.lvl_8_salesrep
    END AS lvl_8_salesrep,
    s.Country,
    s.source,
    s.PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy s
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_relatedsalesterritory rs ON s.SalesTerritoryId = rs.SalesTerritoryId
    and s.source != 'Veeva'
    LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy s2 ON rs.RelatedSalesTerritoryId = s2.salesterritoryid
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesrep_territory_hierarchy_ru

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesrep_territory_hierarchy_ru"
view_definition = f""" 
(
    with cte_territiory_hierarchy as (
        SELECT
            root_lvl_1.salesterritoryid as lvl1id_salesterritoryid,
            root_lvl_2.salesterritoryid as lvl2id_salesterritoryid,
            root_lvl_3.salesterritoryid as lvl3id_salesterritoryid,
            root_lvl_4.salesterritoryid as lvl4id_salesterritoryid,
            root_lvl_5.salesterritoryid as lvl5id_salesterritoryid,
            root_lvl_6.salesterritoryid as lvl6id_salesterritoryid,
            root_lvl_7.salesterritoryid as lvl7id_salesterritoryid,
            root_lvl_8.salesterritoryid as lvl8id_salesterritoryid,
            root_lvl_1.TerritoryName AS lvl_1_territory,
            root_lvl_2.TerritoryName AS lvl_2_territory,
            root_lvl_3.TerritoryName AS lvl_3_territory,
            root_lvl_4.TerritoryName AS lvl_4_territory,
            root_lvl_5.TerritoryName AS lvl_5_territory,
            root_lvl_6.TerritoryName AS lvl_6_territory,
            root_lvl_7.TerritoryName AS lvl_7_territory,
            root_lvl_8.TerritoryName AS lvl_8_territory,
            root_lvl_1.source,
            root_lvl_1.Country
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_1
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_2 ON root_lvl_1.SalesTerritoryId = root_lvl_2.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_3 ON root_lvl_2.SalesTerritoryId = root_lvl_3.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_4 ON root_lvl_3.SalesTerritoryId = root_lvl_4.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_5 ON root_lvl_4.SalesTerritoryId = root_lvl_5.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_6 ON root_lvl_5.SalesTerritoryId = root_lvl_6.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_7 ON root_lvl_6.SalesTerritoryId = root_lvl_7.ParentTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesterritory_2 root_lvl_8 ON root_lvl_7.SalesTerritoryId = root_lvl_8.ParentTerritoryId
        WHERE
            root_lvl_1.IsLatest = 'true'
            AND (
                root_lvl_2.IsLatest = 'true'
                OR root_lvl_2.IsLatest IS NULL
            )
            AND (
                root_lvl_3.IsLatest = 'true'
                OR root_lvl_3.IsLatest IS NULL
            )
            AND (
                root_lvl_4.IsLatest = 'true'
                OR root_lvl_4.IsLatest IS NULL
            )
            AND (
                root_lvl_5.IsLatest = 'true'
                OR root_lvl_5.IsLatest IS NULL
            )
            AND (
                root_lvl_6.IsLatest = 'true'
                OR root_lvl_6.IsLatest IS NULL
            )
            AND (
                root_lvl_7.IsLatest = 'true'
                OR root_lvl_7.IsLatest IS NULL
            )
            AND (
                root_lvl_8.IsLatest = 'true'
                OR root_lvl_8.IsLatest IS NULL
            )
            AND root_lvl_1.parentterritoryid IS NULL
            AND root_lvl_1.source != 'Universal'
            AND root_lvl_1.country = 'RU'
    ),
    userterritory AS (
        select
            UserTerritoryId,
            UserTerritorySrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            IsActive,
            StartDate,
            CASE
                WHEN (
                    EndDate BETWEEN 20231001
                    AND 20231031
                ) THEN DATE_FORMAT(
                    DATE_ADD(
                        to_timestamp(CAST(EndDate AS STRING), 'yyyyMMdd'),
                        730
                    ),
                    'yyyyMMdd'
                )
                ELSE EndDate
            END AS EndDate,
            IsLatest,
            IsCurrent,
            LastModifiedDate,
            LastModifiedById,
            SystemModstamp,
            Source_Filename,
            hashKey,
            ETLDate,
            source,
            Country,
            PartitionCode
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_userterritory_2
        where
            country = 'RU'
    ),
    cte_salesrep_hierarchy AS (
        SELECT
            lvl1id_salesterritoryid,
            lvl2id_salesterritoryid,
            lvl3id_salesterritoryid,
            lvl4id_salesterritoryid,
            lvl5id_salesterritoryid,
            lvl6id_salesterritoryid,
            lvl7id_salesterritoryid,
            lvl8id_salesterritoryid,
            lvl_1_territory,
            lvl_2_territory,
            lvl_3_territory,
            lvl_4_territory,
            lvl_5_territory,
            lvl_6_territory,
            lvl_7_territory,
            lvl_8_territory,
            SR_root_lvl_1.SalesRepId AS lvl_1_salesrepid,
            SR_root_lvl_2.SalesRepId AS lvl_2_salesrepid,
            SR_root_lvl_3.SalesRepId AS lvl_3_salesrepid,
            SR_root_lvl_4.SalesRepId AS lvl_4_salesrepid,
            SR_root_lvl_5.SalesRepId AS lvl_5_salesrepid,
            SR_root_lvl_6.SalesRepId AS lvl_6_salesrepid,
            SR_root_lvl_7.SalesRepId AS lvl_7_salesrepid,
            SR_root_lvl_8.SalesRepId AS lvl_8_salesrepid,
            SR_root_lvl_1.DisplayName AS lvl_1_salesrep,
            SR_root_lvl_2.DisplayName AS lvl_2_salesrep,
            SR_root_lvl_3.DisplayName AS lvl_3_salesrep,
            SR_root_lvl_4.DisplayName AS lvl_4_salesrep,
            SR_root_lvl_5.DisplayName AS lvl_5_salesrep,
            SR_root_lvl_6.DisplayName AS lvl_6_salesrep,
            SR_root_lvl_7.DisplayName AS lvl_7_salesrep,
            SR_root_lvl_8.DisplayName AS lvl_8_salesrep,
            cte.source,
            cte.Country
        FROM
            cte_territiory_hierarchy cte
            LEFT JOIN userterritory UT_root_lvl_1 ON cte.lvl1id_salesterritoryid = UT_root_lvl_1.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_1 ON UT_root_lvl_1.SalesRepId = SR_root_lvl_1.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_2 ON cte.lvl2id_salesterritoryid = UT_root_lvl_2.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_2 ON UT_root_lvl_2.SalesRepId = SR_root_lvl_2.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_3 ON cte.lvl3id_salesterritoryid = UT_root_lvl_3.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_3 ON UT_root_lvl_3.SalesRepId = SR_root_lvl_3.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_4 ON cte.lvl4id_salesterritoryid = UT_root_lvl_4.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_4 ON UT_root_lvl_4.SalesRepId = SR_root_lvl_4.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_5 ON cte.lvl5id_salesterritoryid = UT_root_lvl_5.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_5 ON UT_root_lvl_5.SalesRepId = SR_root_lvl_5.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_6 ON cte.lvl6id_salesterritoryid = UT_root_lvl_6.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_6 ON UT_root_lvl_6.SalesRepId = SR_root_lvl_6.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_7 ON cte.lvl7id_salesterritoryid = UT_root_lvl_7.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_7 ON UT_root_lvl_7.SalesRepId = SR_root_lvl_7.SalesRepId
            LEFT JOIN userterritory UT_root_lvl_8 ON cte.lvl8id_salesterritoryid = UT_root_lvl_8.SalesTerritoryId
            LEFT JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_salesrep_2 SR_root_lvl_8 ON UT_root_lvl_8.SalesRepId = SR_root_lvl_8.SalesRepId
        WHERE
            SR_root_lvl_1.ManagerId IS NULL
            AND (
                SR_root_lvl_1.IsLatest = 'true'
                OR SR_root_lvl_1.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_2.IsLatest = 'true'
                OR SR_root_lvl_2.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_3.IsLatest = 'true'
                OR SR_root_lvl_3.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_4.IsLatest = 'true'
                OR SR_root_lvl_4.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_5.IsLatest = 'true'
                OR SR_root_lvl_5.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_6.IsLatest = 'true'
                OR SR_root_lvl_6.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_7.IsLatest = 'true'
                OR SR_root_lvl_7.IsLatest IS NULL
            )
            AND (
                SR_root_lvl_8.IsLatest = 'true'
                OR SR_root_lvl_8.IsLatest IS NULL
            )
            AND (
                UT_root_lvl_1.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_1.EndDate IS NULL
            )
            AND (
                UT_root_lvl_2.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_2.EndDate IS NULL
            )
            AND (
                UT_root_lvl_3.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_3.EndDate IS NULL
            )
            AND (
                UT_root_lvl_4.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_4.EndDate IS NULL
            )
            AND (
                UT_root_lvl_5.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_5.EndDate IS NULL
            )
            AND (
                UT_root_lvl_6.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_6.EndDate IS NULL
            )
            AND (
                UT_root_lvl_7.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_7.EndDate IS NULL
            )
            AND (
                UT_root_lvl_8.EndDate >= date_format(current_date(), 'yMMdd')
                OR UT_root_lvl_8.EndDate IS NULL
            )
            AND cte.source IN ('Cegedim 46 File', 'Newspage_PH')
    )
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                distinct lvl1id_salesterritoryid as salesterritoryid,
                lvl_1_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                NULL AS lvl_2_territory,
                NULL AS lvl_2_salesrep,
                NULL AS lvl_3_territory,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_territory,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl1id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl2id_salesterritoryid as salesterritoryid,
                lvl_2_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                NULL AS lvl_3_territory,
                NULL AS lvl_3_salesrep,
                NULL AS lvl_4_territory,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl2id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl3id_salesterritoryid as salesterritoryid,
                lvl_3_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                NULL AS lvl_4_territory,
                NULL AS lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl3id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl4id_salesterritoryid as salesterritoryid,
                lvl_4_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                NULL AS lvl_5_territory,
                NULL AS lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl4id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl5id_salesterritoryid as salesterritoryid,
                lvl_5_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                NULL AS lvl_6_territory,
                NULL AS lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl5id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl6id_salesterritoryid as salesterritoryid,
                lvl_6_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                lvl_6_territory,
                lvl_6_salesrep,
                NULL AS lvl_7_territory,
                NULL AS lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl6id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl7id_salesterritoryid as salesterritoryid,
                lvl_7_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                lvl_6_territory,
                lvl_6_salesrep,
                lvl_7_territory,
                lvl_7_salesrep,
                NULL AS lvl_8_territory,
                NULL AS lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl7id_salesterritoryid IS NOT NULL
            UNION
            select
                distinct lvl8id_salesterritoryid as salesterritoryid,
                lvl_8_salesrepid AS salesrepid,
                lvl_1_territory,
                lvl_1_salesrep,
                lvl_2_territory,
                lvl_2_salesrep,
                lvl_3_territory,
                lvl_3_salesrep,
                lvl_4_territory,
                lvl_4_salesrep,
                lvl_5_territory,
                lvl_5_salesrep,
                lvl_6_territory,
                lvl_6_salesrep,
                lvl_7_territory,
                lvl_7_salesrep,
                lvl_8_territory,
                lvl_8_salesrep,
                Country,
                Source
            FROM
                cte_salesrep_hierarchy
            WHERE
                lvl8id_salesterritoryid IS NOT NULL
        ) AS t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_salesreproster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_salesreproster"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            RepRosterSrcId,
            OwnerSrcId,
            IsDeleted,
            Name,
            Currency,
            CreatedDate,
            CreatedById,
            LastModifiedDate,
            LastModifiedById,
            SystemModStampKey,
            MayEdit,
            IsLocked,
            LastViewedDate,
            LastReferencedDate,
            AddressLine1,
            AddressLine2,
            country,
            RBHomeAddressLine1,
            RBHomeAddressLine2,
            City,
            ComputerAssetTag,
            Fax,
            HomePhone,
            MobileNumber,
            OrganizationId,
            State,
            Territory,
            UsernameExternalId,
            VIN,
            Zip,
            RBHomeCity,
            RBHomeState,
            RBHomeZipCode,
            RBiPadCellPlanNumber,
            RBiPadICCID,
            RBiPadIMEI,
            RBiPadModelNumber,
            date_inserted,
            Source,
            ETLDate,
            Source_Filename
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_salesreproster
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_samplecall

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_samplecall"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SampleCallID,
            SampleCallSrcId,
            IsDeleted,
            Name,
            CurrencyIsoCode,
            country,
            CreatedDate,
            CreatedById,
            LastModifiedDate,
            LastModifiedById,
            SystemModstamp,
            LastActivityDate,
            AccountId,
            AccountSrcId,
            CallDate,
            IsParentCall,
            QuantityId,
            LotId,
            CallId,
            CallSrcId,
            ProductId,
            ProductSrcId,
            ManufacturerId,
            DeliveryType,
            ProductCost,
            CostofSample,
            Cases,
            RetailUnitsmjn,
            RetailPricemjn,
            SourceFile,
            ETLDate,
            source,
            hashkey
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_samplecall
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_sampleinventory

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_sampleinventory"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SampleInventorySrcId,
            SampleInventoryId,
            SalesRepSrcId,
            SalesRepId,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            InventoryName,
            IsAudit,
            InventoryDateTime,
            InventoryFor,
            InventoryFromDate,
            InventoryType,
            MobileCreatedDateTime,
            MoblieLastModifiedDateTime,
            PreviousInventoryDateTime,
            Status_LOV,
            SubmittedDate,
            IsSubmitted,
            Source,
            Country,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SampleInventory
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_sampleinventoryitem

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_sampleinventoryitem"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SampleInventoryItemSrcId,
            SampleInventoryItemId,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            Count,
            Difference,
            ExpectedQuantity,
            ExpirationDate,
            SampleInventorySrcId,
            SampleInventoryId,
            SampleLotSrcId,
            SampleLotId,
            ReasonForDifference,
            UnitofMeasurement,
            Source,
            Country,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SampleInventoryItem
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_samplelot

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_samplelot"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SampleLotSrcId,
            SampleLotId,
            SalesRepSrcID,
            SalesRepId,
            IsDeleted,
            IsActive,
            CalculatedQuantity,
            ExpirationDate,
            ExecProductSrcID,
            ExecProductID,
            SampleName,
            SampleLotName,
            UnitOfMeasurement,
            CreatedDate,
            LastModifiedDate,
            Source,
            Country,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SampleLot
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_samplereceipt

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_samplereceipt"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SampleReceiptSrcId,
            SampleReceiptId,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            SampleTransactionComments,
            ConfirmedQuantity,
            Quantity,
            SampleLotSrcId,
            SampleLotId,
            ReceiptComments,
            IsReceived,
            SampleTransactionSrcId,
            SampleTransactionId,
            TransferredDate,
            TransferredFromName,
            TransferredFrom,
            UnitofMeasurement,
            Source,
            Country,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SampleReceipt
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_sampletransaction

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_sampletransaction"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SampleTransactionSrcId,
            SampleTransactionId,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            ConfirmedQuantity,
            Quantity,
            Discrepancy,
            InventoryImpactQuantity,
            SampleLotSrcId,
            SampleLotId,
            TransferredToName,
            TransferredTo,
            TransferredDate,
            TransferredFromName,
            TransferredFrom,
            TransactionType,
            CallAttendeeSrcId,
            CallAttendeeId,
            CallDateTime,
            ExecAccountSrcId,
            ExecAccountId,
            DisbursedTo,
            AdjustFor,
            AdjustedDate,
            AdjustmentReason,
            ReceiptComments,
            ReturnTo,
            UnitofMeasurement,
            AddressLine1,
            AddressLine2,
            City,
            IsReceived,
            RefSampleTransactionSrcId,
            Source,
            Country,
            ETLDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SampleTransaction
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_sentemail

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_sentemail"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SendEmailId,
            SendEmailSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            Country,
            Source,
            Clicked,
            CreatedDate,
            CurrencyIsoCode,
            EmailSentDateKey,
            EmailTemplateName,
            ExecProductGroupId,
            ExecProductGroupSrcId,
            LastOpenDate,
            Name,
            Open_Count_vod__c,
            Opened,
            PersonEmailAddress,
            Product_Display_vod__c,
            SenderEmailAddress,
            Status,
            ValidConsentExists,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile,
            RecordTypeSentEmail,
            RecordTypeTemplateEmail
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_sentemail
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_sentmessage

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_sentmessage"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SentMessageId,
            SentMessageSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            Country,
            Source,
            ApprovedDocumentId,
            ApprovedDocumentSrcId,
            CaptureDate,
            ContentTypeId,
            ContentTypeSrcId,
            CreatedDate,
            DeliveredDate,
            LastOpenDate,
            MultiChannelContentId,
            MultiChannelContentSrcId,
            OpenFlag,
            PitcherMessage,
            PitcherMessageId,
            RecordType_LOV,
            PitcherStatus,
            SentDate,
            Status,
            TotalClickThrough,
            TotalDuration,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_sentmessage
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_supplycountry

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_supplycountry"
view_definition = f""" 
SELECT
    d_country_id,
    country_id,
    area,
    market,
    region,
    country,
    Country_Attribute_1,
    Country_Attribute_2,
    Country_Attribute_3,
    Country_Attribute_4,
    Country_Attribute_5,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SupplyCountry
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_supplyproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_supplyproduct"
view_definition = f""" 
SELECT
    d_product_sku_code,
    product_sku_code,
    sku_description,
    secondary_item_number,
    brand_code,
    brand_description,
    segment,
    category,
    uom,
    variant,
    product_attribute_1,
    product_attribute_2,
    product_attribute_3,
    source,
    product_attribute_4,
    product_attribute_5,
    product_attribute_6,
    product_attribute_7,
    sourceName
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SupplyProduct
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_survey

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_survey"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            SurveyId,
            SurveySrcId,
            EndDate,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            StartDate,
            Country,
            Source,
            AccountTypes,
            AssignmentType,
            Autotarget,
            CalculateCustomScore,
            Channels,
            CreatedById,
            CreatedDate,
            CurrencyIsoCode,
            dateInserted,
            EnableEmployeeComment,
            ExternalID,
            IsExpired,
            IsLocked,
            Language,
            LastModifiedById,
            LastReferencedDate,
            LastViewedDate,
            Lock,
            MaxScore,
            MayEdit,
            MinScore,
            Opened,
            ProfilingSurvey,
            RecordTypeId,
            Status,
            SurveyName,
            SystemModstamp,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_survey
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_surveyqanda

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_surveyqanda"
view_definition = f""" 
(
    SELECT
        t1.*,
        p.PartitionCode
    FROM
        (
            select
                SurveyQandAId,
                SurveyId,
                HCPTrackerId,
                Serial,
                QuestionKey,
                Response,
                DateKey,
                Country,
                Source,
                ETLDate
            FROM
                { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SurveyQandA
            where
                DQ = 1
        ) as t1
        JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
        AND p.PartitionColumn2 = t1.Source
)
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_surveyquestion

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_surveyquestion"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SurveyQuestionId,
            SurveyQuestionSrcId,
            SurveyId,
            SurveySrcId,
            country,
            Source,
            CalculationField,
            CreatedById,
            CreatedDate,
            CurrencyIsoCode,
            ExternalID,
            HCPLevel,
            IsCoachingObjectiveQuestion,
            IsLocked,
            LastModifiedById,
            MaxScore,
            MayEdit,
            MinScore,
            Name,
            ParentSurveyQuestionId,
            ParentSurveyQuestionSrcId,
            Question,
            QuestionOrder,
            QuestionType,
            QuestionTypeDesc,
            QuestionGroupCode,
            QuestionGroupDesc,
            RecordTypeId,
            Required,
            ResponseChoice,
            SourceID,
            SurveyQuestionCode,
            SurveyQuestion,
            SystemModstamp,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_surveyquestion
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_surveytarget

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_surveytarget"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            SurveyTargetId,
            SurveyTargetSrcId,
            EndDate,
            SalesRepId,
            SalesRepSrcId,
            StartDate,
            SurveyId,
            SurveySrcId,
            Country,
            Source,
            1stColorEnergy,
            2ndColorEnergy,
            AccountId,
            AccountSrcId,
            CoachId,
            CoachSrcId,
            CompletedDatetime,
            CreatedById,
            CreatedDate,
            CurrencyIsoCode,
            EmployeeId,
            EmployeeSrcId,
            ExternalID,
            IsLocked,
            Language,
            LastCoachingId,
            LastModifiedById,
            LastReferencedDate,
            LastViewedDate,
            ManagerComment,
            NotCompleted,
            RecalledDatetime,
            ReviewDate2,
            ReviewDate3,
            Score,
            SentToEmployeeDatetime,
            Status,
            SubmittedDateTime,
            SurveyName,
            SystemModstamp,
            UserId,
            UserSrcId,
            ETLDate,
            IsDeleted,
            LastModifiedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_surveytarget
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_targets

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_targets"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            country,
            total_births,
            dse_target,
            pdr_target,
            year,
            source
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Targets
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_territoryalignment

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_territoryalignment"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            ExecAccountId,
            ExecAccountSrcId,
            TerritoryId,
            TerritorySrcId,
            SalesTeamName,
            Classification,
            Country,
            end_date,
            start_date,
            SalesRepId,
            Source,
            SourceFile,
            ETLDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_territoryalignment
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_timeoffterritory

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_timeoffterritory"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            TOTId,
            TOTSrcId,
            SalesRepId,
            SalesRepSrcId,
            Country,
            Source,
            Comment,
            CreatedDate,
            ReasonCode,
            ReasonDesc,
            ReasonDesc_LOV,
            Status,
            Status_LOV,
            TimeOffDate,
            TimeOffDateKey,
            TimeOffDesc,
            TimeOffDuration,
            HoursOff,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_TimeOffTerritory
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_universe

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_universe"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            HashKey,
            Source,
            Country,
            Specialty,
            BusinessUnit,
            KPIName,
            KPIValue,
            StartDate,
            EndDate,
            UpdatedDate,
            SourceFile,
            ETLDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Universe
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_veeva_kpi_report_data

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_veeva_kpi_report_data"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            Veeva_KPI_Report_DataId,
            Source,
            ETLDate,
            VeevaKPIReportDataSrcId,
            Country,
            SourceFile,
            IsDeleted,
            CreatedDate,
            LastModifiedDate,
            Year,
            Segmentation,
            StartDate,
            EndDate,
            CycleName,
            TargettedCalls,
            ActualCalls,
            FrequencyTarget,
            FrequencyActual,
            ReachTarget,
            ReachActual,
            LineOfBusiness,
            Channel_LOV,
            Channel,
            Segmentation_LOV
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_veeva_kpi_report_data
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_visionstoreaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_visionstoreaudit"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode,
    IsON_PROD_PBI,
    IsON_QA_PBI
FROM
    (
        SELECT
            AuditId,
            AuditSrcId,
            CallId,
            CallSrcId,
            CycleId,
            CycleSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            ExecProductId,
            ExecProductSrcId,
            SalesRepId,
            SalesRepSrcId,
            SalesTerritoryId,
            SalesTerritorySrcId,
            Country,
            Source,
            AuditDate,
            AuditDateKey,
            CreatedDate,
            CriteriaAchieved,
            CriteriaAudited,
            IsMSLKPI,
            IsVisionStoreKPI,
            MSLInStock,
            Question,
            QuestionClass,
            QuestionId,
            QuestionSequence,
            QuestionSrcId,
            Response,
            ResponseId,
            ResponseSrcId,
            ResponseWeight,
            ScorecardEndDate,
            ScorecardId,
            ScorecardName,
            ScorecardSrcId,
            ScorecardStartDate,
            ScorecardStatus,
            ScorecardType,
            VisionCategory,
            VisionCategorySort,
            VisionRepCheck,
            VisionScore,
            VisionType,
            VisionTypeSort,
            VisionWeight,
            Brand,
            Brand_LOV,
            Measurement,
            TargetScore,
            AchievedScore,
            AchievedPercentage,
            VisionKey,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_visionstoreaudit
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_account

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_account"
view_definition = f""" 
SELECT
    AccountId,
    AccountSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ManualMapId,
    IntelligentMapId,
    IntelligentMapLastUpd,
    StraightThroughMapId,
    AccountHistoryId,
    StartDate,
    EndDate,
    IsLatest,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    OnekeyId,
    AccountType,
    AccountType_LOV,
    AccountFormat,
    TradeType,
    TradeType_LOV,
    TotalBirthsAnnually,
    TotalPretermBirthsAnnually,
    TotalTermBirthsAnnually,
    PercentBFforTotalBirth,
    PercentFFforTotalBirth,
    CoverageMethod,
    Classification,
    Classification_LOV,
    DegreeOfFreedom,
    Status,
    Status_LOV,
    Name,
    ChainName,
    BuildingName,
    AddressLine1,
    AddressLine2,
    AddressLine3,
    City,
    Brick,
    PostalCode,
    State,
    Region,
    Longitude,
    Latitude,
    Website,
    Phone,
    VisionStoreTarget,
    VisionStoreCategory,
    IsVisionStore,
    Channel,
    Channel_LOV,
    VisitFrequency,
    NielsenClassification,
    Contract,
    ContractStartDate,
    ContractEndDate,
    ContractStatus,
    OrderProcedure,
    RBPreferredChannelName,
    SAPPlanTo,
    Country,
    Source,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_account
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_account_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_account_2"
view_definition = f""" 
SELECT
    AccountId,
    AccountSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    ManualMapId,
    intelligentMapId,
    intelligentMapLastUpd,
    StraightThroughMapId,
    CurrentAccountId,
    CurrentAccountSrcId,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    ExternalId14,
    SoldTo,
    VisitTo,
    DegreeOfFreedom,
    OnekeyId,
    AccountType,
    AccountType_LOV,
    AccountSubType,
    TotalBirthsAnnually,
    TotalPretermBirthsAnnually,
    TotalTermBirthsAnnually,
    PercentBFforTotalBirth,
    PercentFFforTotalBirth,
    Classification,
    Classification_LOV,
    SAPPlanTo,
    Status,
    Status_LOV,
    Name,
    ChainName,
    BuildingName,
    AddressLine1,
    AddressLine2,
    AddressLine3,
    City,
    Brick,
    PostalCode,
    CoverageMethod,
    OrderProcedure,
    CatalogueAttribute,
    State,
    Region,
    Longitude,
    Latitude,
    Website,
    Phone,
    Contract,
    ContractStartDate,
    ContractStatus,
    Country,
    Source,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_account_2
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_accountrating

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_accountrating"
view_definition = f""" 
SELECT
    AccountId,
    TenantId,
    SIZE_AREA,
    CURRENT_CATEGORY_2,
    TRADE_TYPE_RU,
    PARTICIPATION_IN_THE_SELL_IN,
    PARTICIPATION_IN_THE_PDP,
    NKA_CHAIN,
    STANDARD_CONTRACT,
    NUMBER_OF_OFFICES,
    Country,
    Source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_accountrating
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_accountterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_accountterritory_2"
view_definition = f""" 
SELECT
    AccountTerritoryId,
    SalesTerritoryId,
    ExecAccountId,
    RBTarget,
    Source,
    ETLDate,
    AccountTerritorySrcId,
    RowCause,
    OwnerId,
    OwnerSrcId,
    IsDeleted,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    ExecAccountSrcId,
    SalesTerritorySrcId,
    Country,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_accountterritory_2
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_activitymaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_activitymaster"
view_definition = f""" 
SELECT
    datasource,
    individual_id,
    country,
    brand_org_code,
    region,
    platform,
    event_name,
    brand,
    send_event_date,
    open_event_date,
    click_event_date,
    activity_date,
    activity_timestamp,
    event_type,
    rec_create_timestamp,
    rec_create_user_name,
    rbid,
    channel,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_activitymaster
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_address

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_address"
view_definition = f""" 
SELECT
    AddressId,
    AddressSrcId,
    Country,
    Source,
    AccountId,
    AccountSrcId,
    AddressLine1,
    AddressLine2,
    AddressType,
    BestTimes,
    Brick,
    City,
    CreatedDate,
    ExternalId1,
    Fax,
    IsApptRequired,
    IsBilling,
    IsPrimary,
    IsShipping,
    Latitude,
    Longitude,
    Phone,
    PostalCode,
    State,
    Status,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_address
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_approveddocument

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_approveddocument"
view_definition = f""" 
SELECT
    ApprovedDocumentSrcId,
    ApprovedDocumentOwnerSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    Country,
    Source,
    Name,
    CurrencyIsoCode,
    RecordTypeId,
    CreatedDate,
    CreatedById,
    LastModifiedById,
    SystemModstamp,
    LastActivityDate,
    MayEdit,
    IsLocked,
    LastViewedDate,
    LastReferencedDate,
    DetailGroupSrcId,
    ConnectionReceivedId,
    ConnectionSentId,
    DocumentDescription,
    DocumentHostURL,
    DocumentID,
    DocumentLastModDateTime,
    EmailAllowsDocuments,
    EmailDomain,
    EmailSubject,
    EmailTemplateFragmentDocumentID,
    EmailTemplateFragmentHTML,
    ISIDocumentID,
    Language,
    OtherDocumentID,
    PIDocumentID,
    PieceDocumentID,
    ProductSrcId,
    Status,
    VaultInstanceID,
    AllowAnyProductFragment,
    AllowedDocumentIDs,
    EngageDocumentId,
    VaultDocumentID,
    KeyMessage,
    EventsManagementSubtype,
    Survey,
    ContentType,
    Bcc,
    Audience1,
    CCRMSSharingCode,
    LineofBusiness,
    AudienceCustomValue,
    Audience2,
    BusinessUnitCustomValue,
    BusinessUnit,
    Campaign,
    HCPAdvocacyCustomValue,
    HCPAdvocacy,
    HCPPersonaColorCustomValue,
    HCPPersonaColor,
    StageCustomValue,
    Stage,
    HCPContentType,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_approveddocument
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_atv_sales

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_atv_sales"
view_definition = f""" 
SELECT
    BrickId,
    SKU_Id,
    ProductName,
    SKU,
    ATVMarket,
    Period,
    SalesVolume,
    SalesValue,
    Currency,
    Country,
    Source,
    ETLDate
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_atv_sales
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_bom

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_bom"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            ProductCode,
            ChildProductCode,
            Quantity,
            AllocPerc,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            Country,
            Source,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_bom
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_brandequity

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_brandequity"
view_definition = f""" 
SELECT
    hashkey,
    country,
    type,
    quarter,
    year,
    brand_attributes,
    category,
    stage,
    products,
    response,
    source,
    dateModified,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_brandequity
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_calendarmonth

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_calendarmonth"
view_definition = f""" 
SELECT
    calendar_month,
    calendar_year,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_calendarmonth
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_call

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_call"
view_definition = f""" 
SELECT
    CallId,
    CallSrcId,
    CallAttendeeId,
    CallAttendeeSrcId,
    CallDateKey,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    Country,
    Source,
    CallStatus_LOV,
    CallDuration,
    Platform,
    RecordTypeId,
    EventType_LOV,
    EventSubType,
    ActivityType,
    CallType_LOV,
    CallType,
    DetailingSeconds,
    CallAccompanied,
    Purpose,
    IsSigned,
    CallWithOrder,
    ParentCallId,
    TerritoryName,
    SalesTerritoryId,
    SalesTerritorySrcId,
    NumProductDetailed,
    IsBlitzCall,
    DaysToClose,
    IsHCPCall,
    IsParentCall,
    NextCallObjectives,
    Latitude,
    Longitude,
    IsKeyMessage,
    IsDetailed,
    IsCLM,
    IsCLM_LOV,
    IsCLMDetail,
    IsSampled,
    NumAttendees,
    AttendeeType,
    Address,
    EventType,
    CallStatus,
    DetailingType_LOV,
    DetailingType,
    DetailedProducts,
    NextCallNotes,
    CreatedDate,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_call
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_callattendee

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_callattendee"
view_definition = f""" 
SELECT
    CallAttendeeId,
    CallAttendeeSrcId,
    CallId,
    CallSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    Country,
    Source,
    ActivityType,
    Address,
    AttendeeType,
    CallAccompanied,
    CallDateKey,
    CallDuration,
    CallStatus,
    CallStatus_LOV,
    CallType,
    CallType_LOV,
    CallWithOrder,
    CreatedDate,
    DaysToClose,
    DetailedProducts,
    DetailingSeconds,
    DetailingType,
    DetailingType_LOV,
    EventSubType,
    EventType,
    EventType_LOV,
    IsBlitzCall,
    IsCLM,
    IsCLM_LOV,
    IsCLMDetail,
    IsDetailed,
    IsHCPCall,
    IsKeyMessage,
    IsParentCall,
    IsSampled,
    IsSigned,
    Latitude,
    Longitude,
    NextCallNotes,
    NextCallObjectives,
    NumAttendees,
    NumProductDetailed,
    ParentCallId,
    Platform,
    Purpose,
    RecordTypeId,
    TerritoryName,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_callattendee
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_callgrid

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_callgrid"
view_definition = f""" 
SELECT
    CallGridSrcID,
    CallGridID,
    SalesRepSrcId,
    SalesRepId,
    IsDeleted,
    CallGridName,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    CurrencyIsoCode,
    CreatedDate,
    CreatedBySrcId,
    CreatedById,
    LastModifiedDate,
    AccountType,
    ParentRecordType,
    SecondaryMedicalSpeciality,
    PrimaryMedicalSpeciality,
    Country,
    Department,
    Priority,
    ProductSrcId,
    ProductId,
    RecordType,
    Visit,
    CycleTeam,
    Source,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_callgrid
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_carefunnel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_carefunnel"
view_definition = f""" 
SELECT
    country,
    period,
    metric,
    value,
    numerator,
    source,
    babyage,
    bu,
    brand,
    denominator,
    currency,
    source_name,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_carefunnel
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_channel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_channel"
view_definition = f""" 
SELECT
    channel_key,
    channel,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_channel
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_channelpreference

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_channelpreference"
view_definition = f""" 
SELECT
    ChannelPreferenceId,
    ChannelPreferenceSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsDeleted,
    Source,
    Country,
    ExecAccountSrcId,
    ExecAccountId,
    Purpose,
    PriorityChannel1,
    SubChannel1,
    PriorityChannel2,
    SubChannel2,
    PriorityChannel3,
    SubChannel3,
    CreatedDate,
    CreatedBySrcId,
    CreatedById,
    LastModifiedDate,
    HashKey,
    SemanticHashKey,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_channelpreference
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_country

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_country"
view_definition = f""" 
SELECT
    CountryId,
    CountrySrcId,
    CountryName,
    CountryCode,
    CockpitCode,
    Source,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    CurrencyCode,
    LegalEntityGroup,
    ManagementEntity,
    ManagementEntityCode,
    MRACode,
    BusinessAreaCode,
    BusinessAreaName,
    BusinessRegionCode,
    BusinessRegionName,
    GeographicalRegionCode,
    GeographicalRegionName,
    Region,
    MedicalCode,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_country
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_customer

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_customer"
view_definition = f""" 
SELECT
    CustomerId,
    CustomerSrcId,
    Country,
    Source,
    CustomerFunctionalType,
    IsMasterRecord,
    CustomerCode,
    CustomerName,
    CustomerDescription,
    CustomerSearchType,
    TradeType,
    IntlAcctGrpCode,
    IntlBuyGrpCode,
    CompanyCode,
    GroupCompanyCode,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_customer
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_customer_old

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_customer_old"
view_definition = f""" 
SELECT
    CustomerId,
    CustomerSrcId,
    Country,
    Source,
    IsMasterCustomer,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_customer_old
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_customermaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_customermaster"
view_definition = f""" 
SELECT
    individual_id,
    brand_org_code,
    child_id,
    region,
    country,
    postal_contact_id,
    origination_date,
    last_child_enroll_date,
    last_child_enroll_create_dt,
    opt_status,
    birth_due_date,
    child_enroll_date,
    child_status_code,
    child_enroll_status,
    has_ckp_flag,
    has_current_year_ckp_flag,
    last_purchase_order_date,
    first_purchase_order_date,
    history_purchase_order_date,
    history_purchase_order_timestamp,
    has_order_purchased_flag,
    has_d2c_flag,
    has_current_year_d2c_flag,
    total_order_count,
    total_order_value,
    last_voucher_redeemed_date,
    last_voucher_received_date,
    first_voucher_redeemed_date,
    first_voucher_received_date,
    history_voucher_redeemed_date,
    history_voucher_received_date,
    history_voucher_redeemed_timestamp,
    history_voucher_received_timestamp,
    has_redemption_purchased_flag,
    total_voucher_count,
    last_loyalty_purchase_date,
    first_loyalty_purchase_date,
    last_survey_response_date,
    first_survey_response_date,
    history_loyalty_purchase_date,
    history_loyalty_purchase_timestamp,
    has_loyalty_flag,
    total_loyalty_count,
    history_survey_response_date,
    history_survey_response_timestamp,
    has_survey_flag,
    total_survey_count,
    has_premium_flag,
    last_premium_order_date,
    first_premium_order_date,
    history_premium_order_date,
    has_current_year_premium_flag,
    nuclear_optout_flag,
    mail_opt_flag,
    email_opt_flag,
    phone_opt_flag,
    responder_flag,
    self_enroll_src_flag,
    mjn_source_flag,
    user_flag,
    engager_flag,
    behavioral_seg_decile,
    acct_src_code,
    acct_src_code_desc,
    origin_acct_src_code,
    origin_acct_src_code_desc,
    has_loyalty_exclude_flag,
    last_loyalty_exclude_purchase_date,
    first_loyalty_exclude_purchase_date,
    history_loyalty_exclude_purchase_date,
    total_loyalty_exclude_count,
    history_loyalty_exclude_purchase_timestamp,
    has_telesales_order_flag,
    last_telesales_order_date,
    first_telesales_order_date,
    history_telesales_order_date,
    history_telesales_order_timestamp,
    rec_create_timestamp,
    rec_create_user_name,
    brand,
    data_source,
    rb_id,
    is_member_flag,
    month_date,
    monthly_age,
    child_monthly_age_bucket,
    has_current_year_cke_flag,
    has_cke_flag,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_customermaster
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycle

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycle"
view_definition = f""" 
SELECT
    CycleId,
    CycleSrcId,
    EndDate,
    StartDate,
    Country,
    Source,
    Channel,
    Channel_LOV,
    CreatedDate,
    CycleDescription,
    CycleName,
    ExternalId,
    OverReachedThreshold,
    Status,
    Status_LOV,
    UnderReachedThreshold,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycle
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_hcptrackerindividual

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_hcptrackerindividual"
view_definition = f""" 
SELECT
    HCPTrackerId,
    SurveyId,
    Serial,
    OriginalNumber,
    Weights,
    HTClassification,
    Wave,
    Identifier,
    Territory,
    FirstName,
    LastName,
    ClinicName,
    Email,
    Telephone,
    BusinessPhoneNumber,
    Interviewer,
    DateOfInterview,
    DateKey,
    DoctorSpecialty,
    PriorityClass,
    RegionalArea,
    Country,
    Source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_hcptrackerindividual
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_engagementrate

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_engagementrate"
view_definition = f""" 
SELECT
    brand_org_code,
    country,
    child_stage,
    Month_Nm,
    Enolled_Member_Count,
    Engaged_Member_Count,
    Engagement_Rate,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_engagementrate
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_eventbudget

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_eventbudget"
view_definition = f""" 
SELECT
    EventBudgetId,
    EventBudgetSrcId,
    EventId,
    EventSrcId,
    Country,
    Source,
    Actual,
    Budget,
    BudgetName,
    Committed,
    CreatedDate,
    Currency,
    Estimate,
    EstimatedRemaining,
    EventCanceled,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_eventbudget
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_productmetricshistory

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_productmetricshistory"
view_definition = f""" 
SELECT
    ProdMetricsId,
    ProdMetricsSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsDeleted,
    Name,
    CurrencyIsoCode,
    ExecPersonId,
    ExecPersonSrcId,
    ProductGroupId,
    ProductGroupSrcId,
    External_ID,
    Detail_Group,
    BrandPotential,
    RB_Brand_Advocacy,
    Stage1_BrandAdvocacy,
    Stage2_BrandAdvocacy,
    Stage3_BrandAdvocacy,
    Stage4_BrandAdvocacy,
    BTR1,
    BTR2,
    BTR3,
    Source,
    Country,
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    Source_Filename,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_productmetricshistory
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycleproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycleproduct"
view_definition = f""" 
SELECT
    CycleProductId,
    CycleProductSrcId,
    CycleChannelId,
    CycleChannelSrcId,
    Country,
    Source,
    Channel,
    CreatedDate,
    CycleName,
    DetailGroupSrcId,
    ProductId,
    ProductSrcId,
    ProductWeight,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    ExternalId,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycleproduct
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_keymessages

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keymessages"
view_definition = f""" 
SELECT
    KeyMessagesId,
    KeyMessagesSrcId,
    CallId,
    CallSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    PresentationId,
    PresentationSrcId,
    ContentId,
    ContentDesc,
    ContentType,
    Country,
    Source,
    AttendeeType,
    CallDate,
    CreatedDate,
    DisplayOrder,
    Duration,
    ExecProductGroupId,
    ExecProductGroupSrcId,
    KeyMessage,
    KeyMessageSrcId,
    Reaction,
    Reaction_LOV,
    Segment,
    StartTime,
    SystemModstamp,
    Response1,
    Response2,
    Response3,
    Response4,
    Response5,
    Response6,
    PowerDetailing,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keymessages
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_timeoffterritory

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_timeoffterritory"
view_definition = f""" 
SELECT
    TOTId,
    TOTSrcId,
    SalesRepId,
    SalesRepSrcId,
    Country,
    Source,
    Comment,
    CreatedDate,
    ReasonCode,
    ReasonDesc,
    ReasonDesc_LOV,
    Status,
    Status_LOV,
    TimeOffDate,
    TimeOffDateKey,
    TimeOffDesc,
    TimeOffDuration,
    HoursOff,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_timeoffterritory
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_keymessagesdetails

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keymessagesdetails"
view_definition = f""" 
SELECT
    KeyMessagesDetailsId,
    KeyMessagesDetailsSrcId,
    KeyMessagesId,
    KeyMessagesSrcId,
    Country,
    Source,
    PageReaction,
    PageReaction_LOV,
    PageReactionRemark,
    PageDuration,
    ETLDate,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keymessagesdetails
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_keyaccountteammember

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keyaccountteammember"
view_definition = f""" 
SELECT
    KeyAccountTeamMemberId,
    KeyAccountTeamMemberSrcId,
    SalesRepId,
    SalesRepSrcId,
    IsDeleted,
    KeyAccountTeamMemberBusinessId,
    CreatedDate,
    LastModifiedDate,
    KeyAccountPlanId,
    KeyAccountPlanSrcId,
    Role,
    TeamMemberName,
    TeamMember,
    RecordType,
    ETLDate,
    Source,
    Country,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keyaccountteammember
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_keyaccountplan

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keyaccountplan"
view_definition = f""" 
SELECT
    KeyAccountPlanId,
    KeyAccountPlanSrcId,
    SalesRepId,
    SalesRepSrcId,
    IsDeleted,
    KeyAccountPlanName,
    StartDate,
    EndDate,
    CreatedDate,
    LastModifiedDate,
    LastActivityDate,
    LastViewedDate,
    LastReferencedDate,
    Strengths,
    Weaknesses,
    Opportunities,
    Threats,
    ExecAccountId,
    ExecAccountSrcId,
    Type,
    Description,
    Status,
    IsActive,
    PercentComplete,
    RecordType,
    ETLDate,
    Source,
    Country,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keyaccountplan
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_myrbcompetencyscores

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_myrbcompetencyscores"
view_definition = f""" 
SELECT
    UserId,
    UserSrcId,
    UserName,
    ItemTypeID,
    ItemID,
    ItemRevisionDate,
    ItemRevisionDateKey,
    ItemRevisionNumber,
    IterationLocale,
    QuizName,
    Iteration,
    InitialAccessDate,
    InitialAccessDateKey,
    LastAccessDate,
    LastAccessDateKey,
    Finished,
    Completed,
    CompletionDate,
    CompletionDateKey,
    QuestionsAsked,
    QuestionsAnswered,
    QuestionsCorrect,
    PassingPercentage,
    ScorePercent,
    Evaluation,
    QuestionNumber,
    Answered,
    AnsweredCorrectly,
    QuestionText,
    CorrectAnswer,
    UserChoice,
    Country,
    CountryName,
    UserSecurityDomain,
    UserEmailId,
    UserActive,
    EmployeeStatus,
    UserJobFunction,
    UserJobSubFunction,
    UserJobCode,
    UserJobTitle,
    UserBand,
    UserManagementLevel,
    JobLocation,
    ManagerFirstName,
    ManagerLastName,
    ManagerEmailId,
    AssignmentDateKey,
    AssignmentDate,
    HashKey,
    Source,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_myrbcompetencyscores
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_rbgiftsline

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_rbgiftsline"
view_definition = f""" 
SELECT
    RBGiftsLineId,
    RBGiftsLineSrcId,
    RBGiftsId,
    RBGiftsSrcId,
    Country,
    Source,
    ApprovalStatus,
    ConvertedCurrencyAmount,
    CreatedDate,
    CurrencyIsoCode,
    DescriptionOfGift,
    EstimatedCostOfGift,
    GiftType,
    Occasion,
    OccasionSubType,
    PurposeOfGift,
    ReasonForGift,
    Remark,
    ValueOfGift,
    WhyGiftIsAppropriate,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_rbgiftsline
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_execproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_execproduct"
view_definition = f""" 
SELECT
    ExecProductId,
    ExecProductSrcId,
    RecordTypeSrcID,
    RecordTypeId,
    RecordTypeName,
    Country,
    Source,
    Stage,
    Brand,
    Brand_LOV,
    BrandSegment,
    HandheldDesc,
    Category,
    CategoryGroup,
    ConversionCases,
    ConversionEaches,
    CreatedDate,
    EANCode,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    IntelligentMapId,
    IntelligentMapLastUpd,
    isPrimaryDisplay,
    isSecondaryDisplay,
    ManualMapId,
    OnekeyId,
    ParentId,
    ProductDisplayName,
    ProductGroup,
    ProductId,
    ProductRBCode,
    ProductStatus,
    ProductStatus_LOV,
    ProductTypeCode,
    ProductTypeCode_LOV,
    ProductTypeDesc,
    Sector,
    Segment,
    SegmentGroup,
    SegmentSubGroup,
    SubBrand,
    SubBrand_LOV,
    SubCategory,
    UnitOfMeasure,
    NoCyclePlans,
    NoDetails,
    NoMetrics,
    NoPromoItems,
    ParentProductId,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_execproduct
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_eventexpense

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_eventexpense"
view_definition = f""" 
SELECT
    EventExpenseId,
    EventExpenseSrcId,
    EventId,
    EventSrcId,
    Country,
    Source,
    CurrencyIsoCode,
    Actual,
    Committed,
    CreatedDate,
    EventCanceled,
    EventIncurredAccountId,
    EventIncurredAccountSrcId,
    EventIncurredAttendeeId,
    EventIncurredAttendeeSrcId,
    EventIncurredTeamMemberId,
    EventIncurredTeamMemberSrcId,
    IncurredExpense,
    IncurredExpenseSpeaker,
    IncurredExpenseVendor,
    IncurredExpenseVenue,
    Payee,
    PayeeAccount,
    PayeeAttendee,
    PayeeSpeaker,
    PayeeTeamMember,
    PayeeVendor,
    PayeeVenue,
    PaymentDate,
    PaymentDueDate,
    SplitLines,
    Status,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_eventexpense
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_route

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_route"
view_definition = f""" 
SELECT
    RouteId,
    RouteSrcId,
    RouteName,
    Source,
    Country,
    SalesRepId,
    SalesRepSrcId,
    RouteType,
    RouteType_LOV,
    Channel,
    Channel_LOV,
    Status,
    Status_LOV,
    IsDeleted,
    ETLDate,
    CreatedDate,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_route
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_landglobaluniversekpi

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_landglobaluniversekpi"
view_definition = f""" 
SELECT
    HashKey,
    LastdayMonth,
    Source,
    Country,
    Specialty,
    KPI,
    KPIName,
    KPIValue,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_landglobaluniversekpi
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_personrating

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_personrating"
view_definition = f""" 
SELECT
    PersonId,
    TenantId,
    SPECIALITY_RB,
    NUMBER_OF_RECOMMENDATIONS,
    CATEGORY,
    Country,
    Source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_personrating
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycleplanchannel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycleplanchannel"
view_definition = f""" 
SELECT
    CyclePlanChannelId,
    CyclePlanChannelSrcId,
    CycleChannelId,
    CycleChannelSrcId,
    CyclePlanId,
    CyclePlanSrcId,
    CyclePlanTargetId,
    CyclePlanTargetSrcId,
    Country,
    Source,
    ActivityGoalEdit,
    Channel,
    Channel_LOV,
    ChannelActivityActual,
    ChannelActivityGoal,
    ChannelActivityMax,
    ChannelActivityRemaining,
    ChannelAttainment,
    ChannelInteractionsActual,
    ChannelInteractionsEarned,
    ChannelInteractionsGoal,
    ChannelStatus,
    CreatedDate,
    CyclePlanChannelName,
    ExternalId,
    LastCalculated,
    ProductAttainment,
    ProductInteractionsEarned,
    ProductInteractionsGoal,
    TeamChannelActivityActual,
    TeamChannelActivityGoal,
    TeamChannelActivityMax,
    TeamChannelActivityRemaining,
    TeamChannelAttainment,
    TeamChannelInteractionsActual,
    TeamChannelInteractionsEarned,
    TeamChannelInteractionsGoal,
    TeamChannelStatus,
    VExternalId,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycleplanchannel
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycleplantarget

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycleplantarget"
view_definition = f""" 
SELECT
    CyclePlanTargetId,
    CyclePlanTargetSrcId,
    CyclePlanId,
    CyclePlanSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    Country,
    Source,
    Address,
    ChannelAttainment,
    ChannelInteractionsActual,
    ChannelInteractionsEarned,
    ChannelInteractionsGoal,
    ChannelInteractionsMax,
    ChannelInteractionsRemaining,
    ChannelStatus,
    CreatedDate,
    ProductAttainment,
    ProductInteractionsEarned,
    ProductInteractionsGoal,
    ProductStatus,
    Segmentation,
    Segmentation_LOV,
    Status,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    ExternalId,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycleplantarget
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_sampleinventoryitem

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_sampleinventoryitem"
view_definition = f""" 
SELECT
    SampleInventoryItemSrcId,
    SampleInventoryItemId,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    Count,
    Difference,
    ExpectedQuantity,
    ExpirationDate,
    SampleInventorySrcId,
    SampleInventoryId,
    SampleLotSrcId,
    SampleLotId,
    ReasonForDifference,
    UnitofMeasurement,
    Source,
    Country,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_sampleinventoryitem
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_surveytarget

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_surveytarget"
view_definition = f""" 
SELECT
    SurveyTargetId,
    SurveyTargetSrcId,
    EndDate,
    SalesRepId,
    SalesRepSrcId,
    StartDate,
    SurveyId,
    SurveySrcId,
    Country,
    Source,
    1stColorEnergy,
    2ndColorEnergy,
    AccountId,
    AccountSrcId,
    CoachId,
    CoachSrcId,
    CompletedDatetime,
    CreatedById,
    CreatedDate,
    CurrencyIsoCode,
    EmployeeId,
    EmployeeSrcId,
    ExternalID,
    IsLocked,
    Language,
    LastCoachingId,
    LastModifiedById,
    LastReferencedDate,
    LastViewedDate,
    ManagerComment,
    NotCompleted,
    RecalledDatetime,
    ReviewDate2,
    ReviewDate3,
    Score,
    SentToEmployeeDatetime,
    Status,
    SubmittedDateTime,
    SurveyName,
    SystemModstamp,
    UserId,
    UserSrcId,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_surveytarget
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_supplycountry

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_supplycountry"
view_definition = f""" 
SELECT
    d_country_id,
    country_id,
    area,
    market,
    region,
    country,
    Country_Attribute_1,
    Country_Attribute_2,
    Country_Attribute_3,
    Country_Attribute_4,
    Country_Attribute_5,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_supplycountry
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesreproster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesreproster"
view_definition = f""" 
SELECT
    RepRosterSrcId,
    OwnerSrcId,
    IsDeleted,
    Name,
    Currency,
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    SystemModStampKey,
    MayEdit,
    IsLocked,
    LastViewedDate,
    LastReferencedDate,
    AddressLine1,
    AddressLine2,
    country,
    RBHomeAddressLine1,
    RBHomeAddressLine2,
    City,
    ComputerAssetTag,
    Fax,
    HomePhone,
    MobileNumber,
    OrganizationId,
    State,
    Territory,
    UsernameExternalId,
    VIN,
    Zip,
    RBHomeCity,
    RBHomeState,
    RBHomeZipCode,
    RBiPadCellPlanNumber,
    RBiPadICCID,
    RBiPadIMEI,
    RBiPadModelNumber,
    date_inserted,
    Source,
    ETLDate,
    Source_Filename,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesreproster
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_hcpquestionnaire

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_hcpquestionnaire"
view_definition = f""" 
SELECT
    SurveyId,
    QuestionKey,
    Description,
    DateKey,
    Country,
    Source,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_hcpquestionnaire
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_keyaccounttactic

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keyaccounttactic"
view_definition = f""" 
SELECT
    KeyAccountTacticId,
    KeyAccountTacticSrcId,
    SalesRepId,
    SalesRepSrcId,
    IsDeleted,
    KeyAccountTacticName,
    CreatedDate,
    LastModifiedDate,
    ExecAccountId,
    ExecAccountSrcId,
    KeyAccountPlanId,
    KeyAccountPlanSrcId,
    KeyAccountPlanTacticId,
    KeyAccountPlanTacticSrcId,
    CompleteFlag,
    Description,
    ProductStrategy,
    Type,
    ProductTactic,
    RecordType,
    ETLDate,
    Source,
    Country,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keyaccounttactic
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_sentemail

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_sentemail"
view_definition = f""" 
SELECT
    SendEmailId,
    SendEmailSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    Country,
    Source,
    Clicked,
    CreatedDate,
    CurrencyIsoCode,
    EmailSentDateKey,
    EmailTemplateName,
    ExecProductGroupId,
    ExecProductGroupSrcId,
    LastOpenDate,
    Name,
    Open_Count_vod__c,
    Opened,
    PersonEmailAddress,
    Product_Display_vod__c,
    SenderEmailAddress,
    Status,
    ValidConsentExists,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    RecordTypeSentEmail,
    RecordTypeTemplateEmail,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_sentemail
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycleplanproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycleplanproduct"
view_definition = f""" 
SELECT
    cyclePlanProductId,
    cyclePlanProductSrcId,
    Country,
    Source,
    ActivityGoalEdit,
    Channel,
    CreatedDate,
    CyclePlanSrcId,
    CyclePlanId,
    CyclePlanChannel,
    CyclePlanProductName,
    CycleProduct,
    DetailGroupName,
    DetailPriority,
    ExternalId,
    LastCalculated,
    ProductActivityGoal,
    ProductActivityMax,
    ProductActivityRemaining,
    ProductActualActivity,
    ProductAttainment,
    ProductInteractionsActual,
    ProductInteractionsEarned,
    ProductInteractionsGoal,
    ProductName,
    ProductStatus,
    TeamActivityGoalEdit,
    TeamProductActivityGoal,
    TeamProductActivityMax,
    TeamProductActivityRemaining,
    TeamProductActualActivity,
    TeamProductAttainment,
    TeamProductInteractionsActual,
    TeamProductInteractionsEarned,
    TeamProductInteractionsGoal,
    TeamProductStatus,
    VExternalId,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    AccountSrcId,
    AccountId,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycleplanproduct
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_ordermaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_ordermaster"
view_definition = f""" 
SELECT
    country,
    shopify_order_id,
    order_name,
    order_number,
    txn_type_code,
    txn_subtype_code,
    fulfillment_status,
    fulfillments_id,
    source_name,
    txn_channel_code,
    updated_at,
    order_date,
    cancel_reason,
    cancelled_at,
    confirmed,
    currency,
    tax_amt,
    total_price,
    total_discount,
    shipping_amt,
    net_amt,
    gross_amt,
    shopify_customer_id,
    discount_applications_target_type,
    discount_applications_type,
    discount_applications_value,
    discount_applications_value_type,
    discount_codes_type,
    discount_code,
    note,
    processing_method,
    tags,
    total_weight,
    language,
    billing_address_city,
    billing_address_company,
    billing_address_country,
    billing_address_country_code,
    billing_address_province,
    billing_address_province_code,
    billing_address_zip,
    shipping_address_city,
    shipping_address_company,
    shipping_address_country,
    shipping_address_country_code,
    shipping_address_province,
    shipping_address_province_code,
    shipping_address_zip,
    hash_email,
    hash_billing_address1,
    hash_billing_address2,
    hash_shipping_address1,
    hash_shipping_address2,
    hash_phone,
    brand,
    order_type,
    has_premium_flag,
    brand_org_code,
    region,
    rec_create_timestamp,
    rec_create_user_name,
    data_source,
    cdp_order_num,
    bill_individual_id,
    bill_hh_id,
    txn_source_code,
    customer_orders_count,
    customer_accept_marketing,
    customer_total_spent,
    tender,
    master_order_id,
    snipp_member_id,
    transaction_id,
    ct_user_id,
    ct_receipt_id,
    yotpo_customer_id,
    loyalty_idn_customer_id,
    master_order_index,
    rb_id,
    purchase_type,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_ordermaster
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_posmaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_posmaudit"
view_definition = f""" 
SELECT
    POSMAuditId,
    POSMAuditSrcId,
    CallId,
    CallSrcId,
    CycleId,
    CycleSrcId,
    EndDate,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    StartDate,
    UserTerritoryId,
    Country,
    Source,
    ActivityDateKey,
    CreatedDate,
    IsAudited,
    IsCompliant,
    PictureTaken,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_posmaudit
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_samplecall

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_samplecall"
view_definition = f""" 
SELECT
    SampleCallID,
    SampleCallSrcId,
    IsDeleted,
    Name,
    CurrencyIsoCode,
    country,
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    SystemModstamp,
    LastActivityDate,
    AccountId,
    AccountSrcId,
    CallDate,
    IsParentCall,
    QuantityId,
    LotId,
    CallId,
    CallSrcId,
    ProductId,
    ProductSrcId,
    ManufacturerId,
    DeliveryType,
    ProductCost,
    CostofSample,
    Cases,
    RetailUnitsmjn,
    RetailPricemjn,
    ETLDate,
    source,
    hashkey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_samplecall
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_userterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_userterritory_2"
view_definition = f""" 
SELECT
  UserTerritoryId,
  UserTerritorySrcId,
  SalesRepId,
  SalesRepSrcId,
  TerritoryType,
  SalesTerritoryId,
  SalesTerritorySrcId,
  IsActive,
  StartDate,
  EndDate,
  IsLatest,
  IsCurrent,
  LastModifiedDate,
  LastModifiedById,
  SystemModstamp,
  Source_Filename,
  hashKey,
  ETLDate,
  source,
  Country,
  PartitionCode
FROM
  { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_userterritory_2
where
  (
    is_member(country)
    and is_member(source)
  )
  OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_distributor

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_distributor"
view_definition = f""" 
SELECT
    DistributorId,
    DistributorSrcId,
    Country,
    Source,
    CreatedDate,
    DistributorCode,
    DistributorName,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_distributor
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_multichannel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_multichannel"
view_definition = f""" 
SELECT
    MultiChannelId,
    MultiChannelSrcId,
    CallId,
    CallSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SentMessageId,
    SentMessageSrcId,
    StartDate,
    Country,
    Source,
    ClientName,
    ClientOS,
    ClientType,
    CLMLatitude,
    CLMLocationServices,
    CLMLongitude,
    CreatedDate,
    DeviceType,
    LineOfBusiness,
    MessageTemplateUsed,
    PitcherAction,
    PitcherActivityChannel,
    PitcherCustomerChannelUsed,
    RecordType,
    RecordType_LOV,
    TerritoryName,
    TotalDuration,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    VExternalId,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_multichannel
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_eventspeaker

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_eventspeaker"
view_definition = f""" 
SELECT
    EventSpeakerSrcId,
    EventSpeakerId,
    SalesRepSrcId,
    SalesRepId,
    IsDeleted,
    EntryName,
    CreatedDate,
    LastModifiedDate,
    SystemModstamp,
    AccountSrcId,
    AccountId,
    ContractSrcId,
    ContractId,
    EndTime,
    EventSrcId,
    EventId,
    ExternalID,
    SignatureDatetime,
    SignatureId,
    SpeakerName,
    SpeakerSrcId,
    SpeakerId,
    StartTime,
    Status,
    Credentials,
    Attended3rdInternationalEvents,
    Attended3rdPartyLocalEcents,
    AttendedLocalEvents,
    NumberOfAttendedEvents,
    FairMarketValueRate,
    SpeakerFrequencyCheck,
    OverallAttendance,
    IsRetired,
    SpeakerMaxAvaibleTimeYTD,
    SpeakerLevel,
    SpeakerUsedTimeYTD,
    VendorCode,
    Country,
    Source,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_eventspeaker
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_eventteammember

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_eventteammember"
view_definition = f""" 
SELECT
    EventTeamMemberId,
    EventTeamMemberSrcId,
    EventId,
    EventSrcId,
    SalesRepId,
    SalesRepSrcId,
    Country,
    Source,
    CreatedDate,
    Name,
    Role,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_eventteammember
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_hcpquestionnaireresponse

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_hcpquestionnaireresponse"
view_definition = f""" 
SELECT
    SurveyId,
    QuestionKey,
    ResponseCode,
    Description,
    DateKey,
    Country,
    Source,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_hcpquestionnaireresponse
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_universe

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_universe"
view_definition = f""" 
SELECT
    HashKey,
    Source,
    Country,
    Specialty,
    BusinessUnit,
    KPIName,
    KPIValue,
    StartDate,
    EndDate,
    UpdatedDate,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_universe
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesterritory_2"
view_definition = f""" 
SELECT
    SalesTerritoryId,
    SalesTerritorySrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    TerritoryCategory,
    GeotreeLevel,
    TerritoryName,
    IsParent,
    ParentTerritoryId,
    ParentTerritorySrcId,
    TerritoryCycleTeam,
    Description,
    ExternalId,
    Country,
    source,
    LastModifiedDate,
    LastModifiedById,
    hashKey,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesterritory_2
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesorderitem

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesorderitem"
view_definition = f""" 
SELECT
    SalesOrderItemId,
    SalesOrderItemSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesOrderId,
    SalesOrderSrcId,
    Country,
    Source,
    CreatedDate,
    Currency,
    DeliveryStatus,
    OrderStatus_LOV,
    OrderStatus,
    DeliveryStatus_LOV,
    IsDiscounted,
    IsFreeGoods,
    ItemAmountDiscount,
    ItemAmountGross,
    ItemAmountNet,
    ItemQuantityDelivered,
    ItemQuantityFree,
    ItemQuantityOrdered,
    OrderDateKey,
    ProductType,
    ProductType_LOV,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesorderitem
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesorder

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesorder"
view_definition = f""" 
SELECT
    SalesOrderId,
    SalesOrderSrcId,
    CallId,
    CallSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    InvoiceNumber,
    Country,
    Source,
    BillingAddressLine1,
    BillingAddressLine2,
    BillingCity,
    BillingCountry,
    BillingPostalCode,
    BillingState,
    CreatedDate,
    Currency,
    CustPONumber,
    DeliveryDateKey,
    DeliveryStatus,
    DeliveryStatus_LOV,
    DeliverySrcId,
    OrderSrcId,
    ExternalDeliveryId,
    ExternalOrderId,
    SalesOrderHeaderId,
    OrderAmountDiscount,
    OrderAmountGross,
    OrderAmountNet,
    OrderDateKey,
    OrderQuantityDelivered,
    OrderQuantityFree,
    OrderQuantityOrdered,
    OrderStatus,
    OrderStatus_LOV,
    OrderType,
    OrderType_LOV,
    RB_Distributor_Discount_Amount__c,
    ShipAddressLine1,
    ShipAddressLine2,
    ShipCity,
    ShipCountry,
    ShipPostalCode,
    ShipState,
    WholesalerId,
    WholesalerSrcId,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesorder
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_territoryalignment

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_territoryalignment"
view_definition = f""" 
SELECT
    ExecAccountId,
    ExecAccountSrcId,
    TerritoryId,
    TerritorySrcId,
    SalesTeamName,
    Classification,
    Country,
    Source,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_territoryalignment
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_productknowledge

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_productknowledge"
view_definition = f""" 
SELECT
    userid,
    user_details,
    username,
    email,
    user_groups,
    first_name,
    last_name,
    courseid,
    course,
    language,
    training_mode,
    due_date,
    date_completed,
    time_completed,
    completion_date,
    required_lessons_completed,
    required_lessons,
    time_spent,
    time_spent_h_mm,
    average_score,
    progress,
    progress_percent_number,
    progress_percent,
    full_name,
    time_spent_minutes,
    user_status,
    assigned_status,
    secondary_display_name,
    month_id,
    date_id,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ProductKnowledge
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_enrollmentscorrectdaily

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_enrollmentscorrectdaily"
view_definition = f""" 
SELECT
    region,
    country,
    sub_region,
    global_enroll_age_range_months,
    enrollment_year_month,
    enrollment_campaign_content,
    net_enrolled,
    utm_name,
    wic_status,
    enrollment_type,
    enrollment_type_reporting,
    media_channel,
    media_type,
    enrollment_campaign_source,
    utm_source,
    enrollment_campaign_medium,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_enrollmentscorrectdaily
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycleplansummary

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycleplansummary"
view_definition = f""" 
SELECT
    CyclePlanSummaryId,
    CyclePlanSummarySrcId,
    CycleChannelId,
    CycleChannelSrcId,
    CyclePlanId,
    CyclePlanSrcId,
    Country,
    Source,
    Attainment,
    CreatedDate,
    DetailGroupId,
    DetailGroupSrcId,
    InteractionsEarned,
    InteractionsGoal,
    ProductId,
    ProductSrcId,
    Status,
    SummaryFor,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycleplansummary
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_presentation

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_presentation"
view_definition = f""" 
SELECT
    PresentationId,
    PresentationSrcId,
    EndDate,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    StartDate,
    Country,
    Source,
    CreatedDate,
    Description,
    PresentationName,
    PresentationType,
    PresentationType_LOV,
    Status,
    VaultDocId,
    Brand,
    Brand_LOV,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_presentation
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_multichannelconsent

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_multichannelconsent"
view_definition = f""" 
SELECT
    MultiChannelConsentId,
    MultiChannelConsentSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    Country,
    Source,
    CaptureDate,
    CaptureDateKey,
    ChannelSource,
    ChannelSource_LOV,
    ChannelValue,
    CreatedDate,
    DetailGroupId,
    DetailGroupSrcId,
    OptExpirationDate,
    OptExpirationDateKey,
    OptOutEventType,
    OptType,
    SignatureDate,
    SignatureDateKey,
    SignatureId,
    SubChannel,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_multichannelconsent
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_routeplan

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_routeplan"
view_definition = f""" 
SELECT
    RoutePlanId,
    RoutePlanSrcId,
    RouteId,
    RouteSrcId,
    VisitDate,
    VisitDateKey,
    Source,
    Country,
    SalesRepId,
    SalesRepSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    IsDeleted,
    ETLDate,
    CreatedDate,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_routeplan
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_eventexpenseline

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_eventexpenseline"
view_definition = f""" 
SELECT
    EventExpenseLineId,
    EventExpenseLineSrcId,
    EventBudgetId,
    EventBudgetSrcId,
    EventExpenseId,
    EventExpenseSrcId,
    EventId,
    EventSrcId,
    Country,
    Source,
    Actual,
    Committed,
    CreatedDate,
    Description,
    ExpenseEstimateId,
    ExpenseEstimateSrcId,
    ExpenseTypeCode,
    ExpenseTypeName,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_eventexpenseline
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_productmetrics

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_productmetrics"
view_definition = f""" 
SELECT
    ProdMetricsId,
    ProdMetricsSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    HashKey,
    IsDeleted,
    Name,
    CurrencyIsoCode,
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    ExecPersonId,
    ExecPersonSrcId,
    ProductGroupId,
    ProductGroupSrcId,
    External_ID,
    Detail_Group,
    BrandPotential,
    RB_Brand_Advocacy,
    Stage1_BrandAdvocacy,
    Stage2_BrandAdvocacy,
    Stage3_BrandAdvocacy,
    Stage4_BrandAdvocacy,
    BTR1,
    BTR2,
    BTR3,
    Source_Filename,
    ETLDate,
    Source,
    Country,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_productmetrics
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_veeva_kpi_report_data

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_veeva_kpi_report_data"
view_definition = f""" 
SELECT
    Veeva_KPI_Report_DataId,
    Source,
    ETLDate,
    VeevaKPIReportDataSrcId,
    Country,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    Year,
    Segmentation,
    StartDate,
    EndDate,
    CycleName,
    TargettedCalls,
    ActualCalls,
    FrequencyTarget,
    FrequencyActual,
    ReachTarget,
    ReachActual,
    LineOfBusiness,
    Channel_LOV,
    Channel,
    Segmentation_LOV,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_veeva_kpi_report_data
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_person

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_person"
view_definition = f""" 
SELECT
    PersonId,
    PersonSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    ParentAccountId,
    ParentAccountSrcId,
    PersonType_LOV,
    PrimaryMedicalSpecialty_LOV,
    SecondaryMedicalSpecialty_LOV,
    Status_LOV,
    Classification_LOV,
    ReportingSpecialty_LOV,
    ReportingSpecialty,
    PhysicianRegistrationCode,
    IsDeleted,
    LastName,
    Firstname,
    Salutation,
    FormattedName,
    PersonType,
    PersonSubType,
    HCPPersona,
    Classification,
    Status,
    SuffixName,
    AddressLine2,
    AddressLine3,
    Brick,
    Region,
    PrimaryMedicalSpecialty,
    SecondaryMedicalSpecialty,
    AddressLine1,
    City,
    State,
    PostalCode,
    Country,
    Latitude,
    ThirdPartyKeyID,
    Longitude,
    Phone,
    MobilePhone,
    Email,
    SocialMediaID,
    HasOptedOutOfEmail,
    HasOptedOutOfFax,
    DoNotCall,
    CreatedDate,
    LastModifiedDate,
    Source,
    ETLDate,
    ExternalId1,
    ExternalId2,
    PreferredCommunicationChannel,
    SecondaryEmail,
    HealthClassification,
    HealthSegmentation,
    NutritionSegmentation,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_person
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesrep_territory_hierarchy

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesrep_territory_hierarchy"
view_definition = f""" 
SELECT
    salesterritoryid,
    salesrepid,
    lvl_1_territory,
    lvl_1_salesrep,
    lvl_2_territory,
    lvl_2_salesrep,
    lvl_3_territory,
    lvl_3_salesrep,
    lvl_4_territory,
    lvl_4_salesrep,
    lvl_5_territory,
    lvl_5_salesrep,
    lvl_6_territory,
    lvl_6_salesrep,
    lvl_7_territory,
    lvl_7_salesrep,
    lvl_8_territory,
    lvl_8_salesrep,
    Country,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesrep_territory_hierarchy
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesrep_hierarchy_veeva

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesrep_hierarchy_veeva"
view_definition = f""" 
SELECT
    salesrepid,
    lvl_1_salesrep,
    lvl_2_salesrep,
    lvl_3_salesrep,
    lvl_4_salesrep,
    lvl_5_salesrep,
    lvl_6_salesrep,
    lvl_7_salesrep,
    lvl_8_salesrep,
    Country,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesrep_hierarchy_veeva
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_sampletransaction

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_sampletransaction"
view_definition = f""" 
SELECT
    SampleTransactionSrcId,
    SampleTransactionId,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ConfirmedQuantity,
    Quantity,
    Discrepancy,
    InventoryImpactQuantity,
    SampleLotSrcId,
    SampleLotId,
    TransferredToName,
    TransferredTo,
    TransferredDate,
    TransferredFromName,
    TransferredFrom,
    TransactionType,
    CallAttendeeSrcId,
    CallAttendeeId,
    CallDateTime,
    ExecAccountSrcId,
    ExecAccountId,
    DisbursedTo,
    AdjustFor,
    AdjustedDate,
    AdjustmentReason,
    ReceiptComments,
    ReturnTo,
    UnitofMeasurement,
    AddressLine1,
    AddressLine2,
    City,
    IsReceived,
    RefSampleTransactionSrcId,
    Source,
    Country,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_sampletransaction
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_samplelot

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_samplelot"
view_definition = f""" 
SELECT
    SampleLotSrcId,
    SampleLotId,
    SalesRepSrcID,
    SalesRepId,
    IsDeleted,
    IsActive,
    CalculatedQuantity,
    ExpirationDate,
    ExecProductSrcID,
    ExecProductID,
    SampleName,
    SampleLotName,
    UnitOfMeasurement,
    CreatedDate,
    LastModifiedDate,
    Source,
    Country,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_samplelot
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_sentmessage

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_sentmessage"
view_definition = f""" 
SELECT
    SentMessageId,
    SentMessageSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    Country,
    Source,
    ApprovedDocumentId,
    ApprovedDocumentSrcId,
    CaptureDate,
    ContentTypeId,
    ContentTypeSrcId,
    CreatedDate,
    DeliveredDate,
    LastOpenDate,
    MultiChannelContentId,
    MultiChannelContentSrcId,
    OpenFlag,
    PitcherMessage,
    PitcherMessageId,
    RecordType_LOV,
    PitcherStatus,
    SentDate,
    Status,
    TotalClickThrough,
    TotalDuration,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_sentmessage
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_surveyqanda

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_surveyqanda"
view_definition = f""" 
SELECT
    SurveyQandAId,
    SurveyId,
    HCPTrackerId,
    Serial,
    QuestionKey,
    Response,
    DateKey,
    Country,
    Source,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_surveyqanda
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cyclechannel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cyclechannel"
view_definition = f""" 
SELECT
    CycleChannelId,
    CycleChannelSrcId,
    CycleId,
    CycleSrcId,
    Country,
    Source,
    BlitzCall,
    ChannelCritera,
    ChannelLabel,
    ChannelLabel_LOV,
    ChannelObject,
    ChannelWeight,
    CreatedDate,
    CycleChannelName,
    ExternalId,
    Status,
    VExternalId,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cyclechannel
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_supplyproduct

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_supplyproduct"
view_definition = f""" 
SELECT
    d_product_sku_code,
    product_sku_code,
    sku_description,
    secondary_item_number,
    brand_code,
    brand_description,
    segment,
    category,
    uom,
    variant,
    product_attribute_1,
    product_attribute_2,
    product_attribute_3,
    source,
    product_attribute_4,
    product_attribute_5,
    product_attribute_6,
    product_attribute_7,
    sourceName
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SupplyProduct
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_eventattendee

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_eventattendee"
view_definition = f""" 
SELECT
    EventAttendeeId,
    EventAttendeeSrcId,
    EventId,
    EventSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    Country,
    Source,
    AttendeeName,
    AttendeeType,
    AttendanceType,
    CreatedDate,
    Currency,
    IsSigned,
    MealPreference,
    NumofAttended3rdInternationEvents,
    NumofAttended3rdpartyLocalEvents,
    NumofAttendedLocalEvents,
    NumofHospitalityEvents,
    Organisation,
    SignatureDate,
    Signee,
    Specialty,
    Status,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_eventattendee
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_hcptracker

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_hcptracker"
view_definition = f""" 
SELECT
    FieldworkQuarter,
    StudyName,
    Brand,
    Granularity1,
    Granularity2,
    SampleSize,
    RecoShare,
    NPS,
    Notes,
    Type,
    Country,
    Source,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_hcptracker
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_dates

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_dates"
view_definition = f""" 
SELECT
    DateKey,
    DateTime,
    Date,
    Year,
    YearMonth,
    Quarter,
    QuarterName,
    Month,
    WeekName,
    MonthName,
    Week,
    WeekDay,
    DayOfWeek,
    DayOfMonth,
    DayOfYear,
    DaysAgo,
    MonthsAgo,
    Workday,
    CurrentYear,
    CurrentMonth,
    MTD,
    YTD,
    IsDeleted
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_dates
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_surveyquestion

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_surveyquestion"
view_definition = f""" 
SELECT
    SurveyQuestionId,
    SurveyQuestionSrcId,
    SurveyId,
    SurveySrcId,
    country,
    Source,
    CalculationField,
    CreatedById,
    CreatedDate,
    CurrencyIsoCode,
    ExternalID,
    HCPLevel,
    IsCoachingObjectiveQuestion,
    IsLocked,
    LastModifiedById,
    MaxScore,
    MayEdit,
    MinScore,
    Name,
    ParentSurveyQuestionId,
    ParentSurveyQuestionSrcId,
    Question,
    QuestionOrder,
    QuestionType,
    QuestionTypeDesc,
    QuestionGroupCode,
    QuestionGroupDesc,
    RecordTypeId,
    Required,
    ResponseChoice,
    SourceID,
    SurveyQuestionCode,
    SurveyQuestion,
    SystemModstamp,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_surveyquestion
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_rbgifts

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_rbgifts"
view_definition = f""" 
SELECT
    RBGiftsId,
    RBGiftsSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    Country,
    Source,
    CreatedDate,
    FrequencyCheckCultural,
    FrequencyCheckPractice,
    NumberofCulturalGiftsSent,
    NumberOfPracticeRelatedGiftsSent,
    SystemDate,
    TotalValueOfGiftsSent,
    Year,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_rbgifts
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_multichannelactivityline

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_multichannelactivityline"
view_definition = f""" 
SELECT
    MultiChannelActivityLineId,
    MultiChannelActivityLineSrcId,
    ExecProductSrcId,
    PresentationSrcId,
    Country,
    Source,
    ActivityDateKey,
    CreatedDate,
    DetailGroupSrcId,
    Duration,
    EventSubType,
    EventType,
    KeyMessageSrcId,
    MultiChannelActivityId,
    MultiChannelActivitySrcId,
    Reaction,
    RecordType,
    RecordTypeId,
    ViewOrder,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PitcherContentId,
    PitcherContentName,
    PitcherContentCategory,
    PitcherContentSubCategory,
    PitcherContentTopic,
    PitcherContentLanguage,
    PitcherContentKeyword,
    PitcherContentURL,
    PitcherSurveyQuestion,
    PitcherSurveyAnswer,
    PitcherContentGroup,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_multichannelactivityline
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_cycleplan

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_cycleplan"
view_definition = f""" 
SELECT
    CyclePlanId,
    CyclePlanSrcId,
    CycleId,
    CycleSrcId,
    EndDate,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    StartDate,
    Country,
    Source,
    ActualCalls,
    ChannelInteractionAttainment,
    ChannelInteractionsEarned,
    ChannelInteractionsGoal,
    ChannelInteractionStatus,
    CreatedDate,
    DaysRemaining,
    DaysTotal,
    PercentCycleCompleted,
    ProductInteractionAttainment,
    ProductInteractionsEarned,
    ProductInteractionsGoal,
    ProductInteractionStatus,
    Status,
    TargetedCalls,
    TotalTargets,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    ExternalId,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_cycleplan
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_salesrep_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_salesrep_2"
view_definition = f""" 
SELECT
    SalesRepId,
    SalesRepSrcId,
    TerritoryType,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    Country,
    Source,
    Channel,
    Channel_LOV,
    CreatedDate,
    DisplayName,
    Email,
    Address,
    City,
    State,
    PostalCode,
    ExternalId,
    ExternalId2,
    FirstName,
    LastName,
    ManagerId,
    ManagerSrcId,
    ManualTeamOverride,
    SalesRepProfile,
    SalesRepProfile_LOV,
    SalesRepStatus,
    SalesRepStatus_LOV,
    SalesTeamName,
    SalesTeamName_LOV,
    Username,
    HashKey,
    ETLDate,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_salesrep_2
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_event

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_event"
view_definition = f""" 
SELECT
    EventId,
    EventSrcId,
    CreatorId,
    CreatorSrcId,
    CurrencyIsoCode,
    Country,
    Source,
    ActualAttendance,
    ActualCost,
    ActualMealCostPerAttendee,
    AdditionalItems,
    ApproverSnapshotId,
    AttendeesRequestingMeals,
    AttendeesWithMeals,
    AttendeeGeography,
    City,
    CommittedCost,
    CreatedDate,
    Description,
    DocumentationRequired,
    EstimatedAttendance,
    EstimatedCost,
    EventEndDate,
    EventEndDateKey,
    EventName,
    EventPlatform,
    EventStartDate,
    EventStartDateKey,
    EventType,
    EventType_LOV,
    EventSubType,
    EventSubType_LOV,
    ExplainAttendeeVariance,
    ExplainBudgetVariance,
    HCPsWithMeals,
    InvitedAttendees,
    LegitimateNeed,
    LocalEvent,
    Location,
    LocationAddressLine1,
    LocationAddressLine2,
    PostalCode,
    ProcessForHCPSelection,
    Purpose,
    RecordType,
    RecordType_LOV,
    State,
    Status,
    Status_LOV,
    TotalCostPerAttendee,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_event
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_survey

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_survey"
view_definition = f""" 
SELECT
    SurveyId,
    SurveySrcId,
    EndDate,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    StartDate,
    Country,
    Source,
    AccountTypes,
    AssignmentType,
    Autotarget,
    CalculateCustomScore,
    Channels,
    CreatedById,
    CreatedDate,
    CurrencyIsoCode,
    dateInserted,
    EnableEmployeeComment,
    ExternalID,
    IsExpired,
    IsLocked,
    Language,
    LastModifiedById,
    LastReferencedDate,
    LastViewedDate,
    Lock,
    MaxScore,
    MayEdit,
    MinScore,
    Opened,
    ProfilingSurvey,
    RecordTypeId,
    Status,
    SurveyName,
    SystemModstamp,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_survey
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_detailing

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_detailing"
view_definition = f""" 
SELECT
    DetailingId,
    DetailingSrcId,
    CallAttendeeId,
    CallAttendeeSrcId,
    ExecProductId,
    ExecProductSrcId,
    PresentationId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    Country,
    Source,
    ActivityDate,
    ActivityDateKey,
    CreatedDate,
    DetailingCount,
    DetailingSeconds,
    DetailPriority,
    DetailPriority_LOV,
    DetailType,
    DetailType_LOV,
    DetailWeighting,
    ExecProductGroupSrcId,
    IsParentCall,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_detailing
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_displayaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_displayaudit"
view_definition = f""" 
SELECT
    DisplayAuditId,
    DisplayAuditSrcId,
    CallId,
    CallSrcId,
    CycleId,
    CycleSrcId,
    EndDate,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    StartDate,
    UserTerritoryId,
    Country,
    Source,
    ActivityDateKey,
    CLMPresentationId,
    CLMPresentationName,
    CreatedDate,
    IsPrimaryDisplay,
    IsSecondaryDisplay,
    Location,
    Location_LOV,
    PDBrandBlock,
    PDEyeLevel,
    PDOptionalFieldA,
    PDShelfTray,
    PDWithinCategory,
    PictureTaken,
    ReasonDesc,
    SDCTU,
    SDFSDU,
    SDOptionalFieldA,
    SDOptionalFieldB,
    SDShelfHang,
    DisplayType,
    ShareOfShelf,
    IsCompetitor,
    FacingValueByCategory,
    TotalSizeOfShelf,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_displayaudit
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_hcpquestionnaireresponse

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keyaccountplantactic"
view_definition = f""" 
SELECT
    KeyAccountPlanTacticId,
    KeyAccountPlanTacticSrcId,
    SalesRepId,
    SalesRepSrcId,
    IsDeleted,
    KeyAccountPlanTacticName,
    CreatedDate,
    LastModifiedDate,
    LastViewedDate,
    LastReferencedDate,
    KeyAccountPlanId,
    KeyAccountPlanSrcId,
    AccountTacticProgress,
    CompletedAccountTactics,
    ExecProductId,
    ExecProductSrcId,
    Status,
    TotalAccountTactics,
    ETLDate,
    Source,
    Country,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keyaccountplantactic
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_samplereceipt

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_samplereceipt"
view_definition = f""" 
SELECT
    SampleReceiptSrcId,
    SampleReceiptId,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    SampleTransactionComments,
    ConfirmedQuantity,
    Quantity,
    SampleLotSrcId,
    SampleLotId,
    ReceiptComments,
    IsReceived,
    SampleTransactionSrcId,
    SampleTransactionId,
    TransferredDate,
    TransferredFromName,
    TransferredFrom,
    UnitofMeasurement,
    Source,
    Country,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_samplereceipt
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_factmonthly

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_factmonthly"
view_definition = f""" 
SELECT
    f_source_time_stamp,
    f_inserted_time_stamp,
    d_customer_code,
    d_country_id,
    d_global_reason_code,
    d_primary_location_id,
    d_secondary_location_id,
    d_order_type,
    d_order_current_status_code,
    d_order_next_status_code,
    d_product_sku_code,
    d_invoice_type,
    d_gbs_customer,
    pfr_1_percent,
    pfr_2_percent,
    quantity_ordered_pfr_1,
    quantity_cancelled_pfr_1,
    quantity_open_pfr_1,
    quantity_ordered_pfr_2_cp,
    quantity_cancelled_pfr_2_cp,
    quantity_open_pfr_2_cp,
    quantity_ordered_pfr_2_po,
    quantity_cancelled_pfr_2_po,
    quantity_open_pfr_2_po,
    pfr_gap,
    quantity_open_ca,
    quantity_ordered_ca,
    quantity_cancelled_ca,
    quantity_shipped_ca,
    unit_price,
    extended_price,
    customer_code,
    customer_ship_to_code,
    customer_plan_to_code,
    customer_bill_to_code,
    customer_sold_to_code,
    country_id,
    pfr_week,
    global_reason_code,
    global_reason_code_desc,
    local_reason_code,
    local_reason_desc,
    secondary_location_id,
    primary_location_id,
    primary_supply_factory,
    secondary_supply_factory,
    order_number,
    order_type,
    order_type_desc,
    order_line_number,
    order_current_status_code,
    order_next_status_code,
    product_sku_code,
    product_sku_code_description,
    brand_code,
    brand_code_description,
    invoice_number,
    invoice_type,
    invoice_type_desc,
    f_pfr_year,
    f_pfr_month,
    f_country_id,
    cancel_date,
    actual_ship_to_date,
    supply_factory,
    order_date,
    requested_date,
    actual_ship_to_month,
    Order_Company_CC,
    Ship_Date,
    Actual_GI_Date,
    Planned_GI_Date,
    DC_Plant,
    DC_Plant_Desc,
    source
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_FactMonthly
where
    DQ = 1
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_productlisting

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_productlisting"
view_definition = f""" 
SELECT
    Hashkey,
    ProductListingId,
    ProductListingSrcId,
    Country,
    Currency,
    CreatedDate,
    CreatedById,
    AccountId,
    AccountSrcId,
    startDate,
    EndDate,
    IsLatest,
    Comments,
    DeListedReason,
    ProductId,
    ProductSrcId,
    Status,
    Source,
    IsDeleted,
    CreatedBySrcId,
    LastModifiedDate,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_productlisting
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_distribution

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_distribution"
view_definition = f""" 
SELECT
    country,
    source,
    ProductGroupId,
    Type,
    Period,
    activityDateKey,
    ExecProductId,
    ismsl,
    ExecAccountId,
    SalesRepId,
    SalesTerritoryId,
    instock,
    facings,
    Picturetaken,
    Updateddate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_distribution
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_questionresponse

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_questionresponse"
view_definition = f""" 
SELECT
    QuestionResponseId,
    QuestionResponseSrcId,
    SurveyQuestionId,
    SurveyQuestionSrcId,
    SurveyTargetId,
    SurveyTargetSrcId,
    SalesRepId,
    SalesRepSrcId,
    CallId,
    CallSrcId,
    AccountId,
    AccountSrcId,
    Country,
    Source,
    AdditionalComment,
    CreatedById,
    CreatedDate,
    CurrencyIsoCode,
    Date,
    ExternalId,
    InactiveCondition,
    IsLocked,
    LastModifiedById,
    MaxScore,
    MayEdit,
    RecordTypeId,
    Required,
    Score,
    SurveyResponseCode,
    SurveyResponse,
    SystemModstamp,
    Type,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_questionresponse
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_sampleinventory

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_sampleinventory"
view_definition = f""" 
SELECT
    SampleInventorySrcId,
    SampleInventoryId,
    SalesRepSrcId,
    SalesRepId,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    InventoryName,
    IsAudit,
    InventoryDateTime,
    InventoryFor,
    InventoryFromDate,
    InventoryType,
    MobileCreatedDateTime,
    MoblieLastModifiedDateTime,
    PreviousInventoryDateTime,
    Status_LOV,
    SubmittedDate,
    IsSubmitted,
    Source,
    Country,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_sampleinventory
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_targets

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_targets"
view_definition = f""" 
SELECT
    country,
    total_births,
    dse_target,
    pdr_target,
    year,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_targets
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_keyactionitem

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_keyactionitem"
view_definition = f""" 
SELECT
    KeyActionItemId,
    KeyActionItemSrcId,
    SalesRepId,
    SalesRepSrcId,
    IsDeleted,
    KeyActionItemName,
    CreatedDate,
    LastModifiedDate,
    KeyAccountPlanId,
    KeyAccountPlanSrcId,
    KeyAccountTacticId,
    KeyAccountTacticSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    Assignee,
    CompletedBy,
    CompletedDate,
    Description,
    DueDate,
    KeyAccountPlanTacticSrcId,
    ShareWith,
    StartDate,
    Status,
    RecordType,
    ETLDate,
    Source,
    Country,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_keyactionitem
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_distributionaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_distributionaudit"
view_definition = f""" 
SELECT
    DistAuditId,
    DistAuditSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    CallId,
    CallSrcId,
    EndDate,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    StartDate,
    UserTerritoryId,
    Country,
    Source,
    ActivityDateKey,
    CreatedDate,
    FacingsSimple,
    InStock,
    IsAudited,
    IsMSL,
    IsNPD,
    MSLInStock,
    MSLUnitsInStock,
    NPDAvailOnShelf,
    NPDDetailed,
    NPDInStock,
    NPDOrdered,
    NPDUnitsInStock,
    PictureTaken,
    ReasonDesc,
    UnitsInStock,
    IsOrdered,
    LocationName,
    LocationName_LOV,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_distributionaudit
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_account_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_account_2"
view_definition = f""" 
SELECT
    AccountId,
    AccountSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    ManualMapId,
    intelligentMapId,
    intelligentMapLastUpd,
    StraightThroughMapId,
    CurrentAccountId,
    CurrentAccountSrcId,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    ExternalId14,
    SoldTo,
    VisitTo,
    DegreeOfFreedom,
    OnekeyId,
    AccountType,
    AccountType_LOV,
    AccountSubType,
    TotalBirthsAnnually,
    TotalPretermBirthsAnnually,
    TotalTermBirthsAnnually,
    PercentBFforTotalBirth,
    PercentFFforTotalBirth,
    Classification,
    Classification_LOV,
    SAPPlanTo,
    Status,
    Status_LOV,
    Name,
    ChainName,
    BuildingName,
    AddressLine1,
    AddressLine2,
    AddressLine3,
    City,
    Brick,
    PostalCode,
    CoverageMethod,
    OrderProcedure,
    CatalogueAttribute,
    State,
    Region,
    Longitude,
    Latitude,
    Website,
    Phone,
    Contract,
    ContractStartDate,
    ContractStatus,
    Country,
    Source,
    IsDeleted,
    CreatedDate,
    LastModifiedDate,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_account_2
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_accountrating

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_accountrating"
view_definition = f""" 
SELECT
    AccountId,
    TenantId,
    SIZE_AREA,
    CURRENT_CATEGORY_2,
    TRADE_TYPE_RU,
    PARTICIPATION_IN_THE_SELL_IN,
    PARTICIPATION_IN_THE_PDP,
    NKA_CHAIN,
    STANDARD_CONTRACT,
    NUMBER_OF_OFFICES,
    Country,
    Source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountrating
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_accountterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_accountterritory_2"
view_definition = f""" 
SELECT
    AccountTerritoryId,
    SalesTerritoryId,
    ExecAccountId,
    RBTarget,
    Source,
    ETLDate,
    AccountTerritorySrcId,
    RowCause,
    OwnerId,
    OwnerSrcId,
    IsDeleted,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    ExecAccountSrcId,
    SalesTerritorySrcId,
    Country,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_accountterritory_2
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_activitymaster

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_activitymaster"
view_definition = f""" 
SELECT
    datasource,
    individual_id,
    country,
    brand_org_code,
    region,
    platform,
    event_name,
    brand,
    send_event_date,
    open_event_date,
    click_event_date,
    activity_date,
    activity_timestamp,
    event_type,
    rec_create_timestamp,
    rec_create_user_name,
    rbid,
    channel,
    source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_activitymaster
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_address

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_address"
view_definition = f""" 
SELECT
    AddressId,
    AddressSrcId,
    Country,
    Source,
    AccountId,
    AccountSrcId,
    AddressLine1,
    AddressLine2,
    AddressType,
    BestTimes,
    Brick,
    City,
    CreatedDate,
    ExternalId1,
    Fax,
    IsApptRequired,
    IsBilling,
    IsPrimary,
    IsShipping,
    Latitude,
    Longitude,
    Phone,
    PostalCode,
    State,
    Status,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_address
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_bom

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_bom"
view_definition = f""" 
SELECT
    ProductCode,
    ChildProductCode,
    Quantity,
    AllocPerc,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    Country,
    Source,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_bom
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_brandequity

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_brandequity"
view_definition = f""" 
SELECT
    hashkey,
    country,
    type,
    quarter,
    year,
    brand_attributes,
    category,
    stage,
    products,
    response,
    source,
    dateModified,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_brandequity
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_call

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_call"
view_definition = f""" 
SELECT
    CallId,
    CallSrcId,
    CallAttendeeId,
    CallAttendeeSrcId,
    CallDateKey,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    Country,
    Source,
    CallStatus_LOV,
    CallDuration,
    Platform,
    RecordTypeId,
    EventType_LOV,
    EventSubType,
    ActivityType,
    CallType_LOV,
    CallType,
    DetailingSeconds,
    CallAccompanied,
    Purpose,
    IsSigned,
    CallWithOrder,
    ParentCallId,
    TerritoryName,
    SalesTerritoryId,
    SalesTerritorySrcId,
    NumProductDetailed,
    IsBlitzCall,
    DaysToClose,
    IsHCPCall,
    IsParentCall,
    NextCallObjectives,
    Latitude,
    Longitude,
    IsKeyMessage,
    IsDetailed,
    IsCLM,
    IsCLM_LOV,
    IsCLMDetail,
    IsSampled,
    NumAttendees,
    AttendeeType,
    Address,
    EventType,
    CallStatus,
    DetailingType_LOV,
    DetailingType,
    DetailedProducts,
    NextCallNotes,
    CreatedDate,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_call
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_callattendee

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_callattendee"
view_definition = f""" 
SELECT
    CallAttendeeId,
    CallAttendeeSrcId,
    CallId,
    CallSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    Country,
    Source,
    ActivityType,
    Address,
    AttendeeType,
    CallAccompanied,
    CallDateKey,
    CallDuration,
    CallStatus,
    CallStatus_LOV,
    CallType,
    CallType_LOV,
    CallWithOrder,
    CreatedDate,
    DaysToClose,
    DetailedProducts,
    DetailingSeconds,
    DetailingType,
    DetailingType_LOV,
    EventSubType,
    EventType,
    EventType_LOV,
    IsBlitzCall,
    IsCLM,
    IsCLM_LOV,
    IsCLMDetail,
    IsDetailed,
    IsHCPCall,
    IsKeyMessage,
    IsParentCall,
    IsSampled,
    IsSigned,
    Latitude,
    Longitude,
    NextCallNotes,
    NextCallObjectives,
    NumAttendees,
    NumProductDetailed,
    ParentCallId,
    Platform,
    Purpose,
    RecordTypeId,
    TerritoryName,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_callattendee
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_callgrid

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_callgrid"
view_definition = f""" 
SELECT
    CallGridSrcID,
    CallGridID,
    SalesRepSrcId,
    SalesRepId,
    IsDeleted,
    CallGridName,
    StartDate,
    EndDate,
    IsLatest,
    IsCurrent,
    CurrencyIsoCode,
    CreatedDate,
    CreatedBySrcId,
    CreatedById,
    LastModifiedDate,
    AccountType,
    ParentRecordType,
    SecondaryMedicalSpeciality,
    PrimaryMedicalSpeciality,
    Country,
    Department,
    Priority,
    ProductSrcId,
    ProductId,
    RecordType,
    Visit,
    CycleTeam,
    Source,
    ETLDate,
    HashKey,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_callgrid
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_carefunnel

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_carefunnel"
view_definition = f""" 
SELECT
    country,
    period,
    metric,
    value,
    numerator,
    source,
    babyage,
    bu,
    brand,
    denominator,
    currency,
    source_name,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_carefunnel
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_views_channelpreference

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_views_channelpreference"
view_definition = f""" 
SELECT
    ChannelPreferenceId,
    ChannelPreferenceSrcId,
    StartDate,
    EndDate,
    IsLatest,
    IsDeleted,
    Source,
    Country,
    ExecAccountSrcId,
    ExecAccountId,
    Purpose,
    PriorityChannel1,
    SubChannel1,
    PriorityChannel2,
    SubChannel2,
    PriorityChannel3,
    SubChannel3,
    CreatedDate,
    CreatedBySrcId,
    CreatedById,
    LastModifiedDate,
    HashKey,
    SemanticHashKey,
    ETLDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_views_channelpreference
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # vw_gold_visionstoreaudit

# COMMAND ----------

view = "sales_pharma_cockpit_gold.vw_gold_visionstoreaudit"
view_definition = f""" 
SELECT
    AuditId,
    AuditSrcId,
    CallId,
    CallSrcId,
    CycleId,
    CycleSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ExecProductId,
    ExecProductSrcId,
    SalesRepId,
    SalesRepSrcId,
    SalesTerritoryId,
    SalesTerritorySrcId,
    Country,
    Source,
    AuditDate,
    AuditDateKey,
    CreatedDate,
    CriteriaAchieved,
    CriteriaAudited,
    IsMSLKPI,
    IsVisionStoreKPI,
    MSLInStock,
    Question,
    QuestionClass,
    QuestionId,
    QuestionSequence,
    QuestionSrcId,
    Response,
    ResponseId,
    ResponseSrcId,
    ResponseWeight,
    ScorecardEndDate,
    ScorecardId,
    ScorecardName,
    ScorecardSrcId,
    ScorecardStartDate,
    ScorecardStatus,
    ScorecardType,
    VisionCategory,
    VisionCategorySort,
    VisionRepCheck,
    VisionScore,
    VisionType,
    VisionTypeSort,
    VisionWeight,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    PartitionCode
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.gold_visionstoreaudit
where
    (
        is_member(country)
        and is_member(source)
    )
    OR is_member('admins')
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # gold_views_event

# COMMAND ----------

view = "sales_pharma_cockpit_gold.gold_views_event"
view_definition = f""" 
SELECT
    t1.*,
    p.PartitionCode
FROM
    (
        SELECT
            EventId,
            EventSrcId,
            CreatorId,
            CreatorSrcId,
            CurrencyIsoCode,
            Country,
            Source,
            ActualAttendance,
            ActualCost,
            ActualMealCostPerAttendee,
            AdditionalItems,
            ApproverSnapshotId,
            AttendeesRequestingMeals,
            AttendeesWithMeals,
            AttendeeGeography,
            City,
            CommittedCost,
            CreatedDate,
            Description,
            DocumentationRequired,
            EstimatedAttendance,
            EstimatedCost,
            EventEndDate,
            EventEndDateKey,
            EventName,
            EventPlatform,
            EventStartDate,
            EventStartDateKey,
            EventType,
            EventType_LOV,
            EventSubType,
            EventSubType_LOV,
            ExplainAttendeeVariance,
            ExplainBudgetVariance,
            HCPsWithMeals,
            InvitedAttendees,
            LegitimateNeed,
            LocalEvent,
            Location,
            LocationAddressLine1,
            LocationAddressLine2,
            PostalCode,
            ProcessForHCPSelection,
            Purpose,
            RecordType,
            RecordType_LOV,
            State,
            Status,
            Status_LOV,
            TotalCostPerAttendee,
            ETLDate,
            IsDeleted,
            LastModifiedDate,
            SourceFile
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_event
        WHERE
            DQ = 1
    ) AS t1
    JOIN { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_partitions AS p ON p.PartitionColumn1 = t1.Country
    AND p.PartitionColumn2 = t1.Source
"""

# COMMAND ----------

create_view(view, view_definition)
