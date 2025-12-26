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
# MAGIC # mart_account_2_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_account_2_view"
view_definition = f""" 
SELECT
    fixEndDate,
    NextSemanticHashKey,
    PreviousSemanticHashKey,
    AccountId,
    AccountSrcId,
    ExecAccountId,
    ExecAccountSrcId,
    ManualMapId,
    IntelligentMapId,
    IntelligentMapLastUpd,
    StraightThroughMapId,
    CurrentAccountId,
    CurrentAccountSrcId,
    StartDate,
    EndDate,
    ExternalId1,
    ExternalId2,
    ExternalId3,
    ExternalId4,
    ExternalId5,
    ExternalId14,
    SoldTo,
    VisitTo,
    OnekeyId,
    AccountType,
    AccountType_LOV,
    AccountSubType,
    SAPPlanTo,
    Status,
    Status_LOV,
    TotalBirthsAnnually,
    TotalPretermBirthsAnnually,
    TotalTermBirthsAnnually,
    PercentBFforTotalBirth,
    PercentFFforTotalBirth,
    CoverageMethod,
    Classification,
    Classification_LOV,
    DegreeOfFreedom,
    DegreeOfFreedom_LOV,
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
    Contract,
    ContractStartDate,
    ContractStatus,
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
    HashKey,
    SemanticHashKey,
    DQ,
    DQR
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY AccountId
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            NextSemanticHashKey,
            PreviousSemanticHashKey,
            AccountId,
            AccountSrcId,
            ExecAccountId,
            ExecAccountSrcId,
            ManualMapId,
            IntelligentMapId,
            IntelligentMapLastUpd,
            StraightThroughMapId,
            CurrentAccountId,
            CurrentAccountSrcId,
            StartDate,
            EndDate,
            ExternalId1,
            ExternalId2,
            ExternalId3,
            ExternalId4,
            ExternalId5,
            ExternalId14,
            SoldTo,
            VisitTo,
            OnekeyId,
            AccountType,
            AccountType_LOV,
            AccountSubType,
            SAPPlanTo,
            Status,
            Status_LOV,
            TotalBirthsAnnually,
            TotalPretermBirthsAnnually,
            TotalTermBirthsAnnually,
            PercentBFforTotalBirth,
            PercentFFforTotalBirth,
            CoverageMethod,
            Classification,
            Classification_LOV,
            DegreeOfFreedom,
            DegreeOfFreedom_LOV,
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
            Contract,
            ContractStartDate,
            ContractStatus,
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
            HashKey,
            SemanticHashKey,
            DQ,
            DQR
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY AccountId
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY AccountId
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_AccountHistory_2
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_account_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_account_2"
view_definition = f""" 
SELECT
    t1.AccountId,
    t1.AccountSrcId,
    t1.ExecAccountId,
    t1.ExecAccountSrcId,
    COALESCE(t3.minCreatedDate, t1.StartDate) AS StartDate,
    CASE
        WHEN t1.Source = 'Cegedim 46 File'
        and t1.Country IN ('IT')
        AND COALESCE(t2.newEndDate, t1.fixEndDate) >= '20230816' THEN '20230816'
        ELSE COALESCE(t2.newEndDate, t1.fixEndDate)
    END AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.ExecAccountId
            ORDER BY
                COALESCE(t2.newEndDate, t1.fixEndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.ManualMapId,
    t1.intelligentMapId,
    t1.intelligentMapLastUpd,
    t1.StraightThroughMapId,
    t1.CurrentAccountId,
    t1.CurrentAccountSrcId,
    t1.ExternalId1,
    t1.ExternalId2,
    t1.ExternalId3,
    t1.ExternalId4,
    t1.ExternalId5,
    t1.ExternalId14,
    t1.SoldTo,
    t1.VisitTo,
    t1.DegreeOfFreedom,
    t1.DegreeOfFreedom_LOV,
    t1.OnekeyId,
    t1.AccountType,
    t1.AccountType_LOV,
    t1.AccountSubType,
    t1.TotalBirthsAnnually,
    t1.TotalPretermBirthsAnnually,
    t1.TotalTermBirthsAnnually,
    t1.PercentBFforTotalBirth,
    t1.PercentFFforTotalBirth,
    t1.Classification,
    t1.Classification_LOV,
    t1.SAPPlanTo,
    t1.Status,
    t1.Status_LOV,
    t1.Name,
    t1.ChainName,
    t1.BuildingName,
    t1.AddressLine1,
    t1.AddressLine2,
    t1.AddressLine3,
    t1.City,
    t1.Brick,
    t1.PostalCode,
    t1.CoverageMethod,
    t1.OrderProcedure,
    t1.CatalogueAttribute,
    t1.State,
    t1.Region,
    t1.Longitude,
    t1.Latitude,
    t1.Website,
    t1.Phone,
    t1.Contract,
    t1.ContractStartDate,
    t1.ContractStatus,
    t1.Channel,
    t1.IMSLandscape,
    t1.LandscapeName,
    t1.Mailing,
    t1.EmpID,
    t1.DebitMandate,
    t1.Wholesale,
    t1.SampleTrack,
    t1.CareService,
    t1.ContractPY,
    t1.ContractTY,
    t1.GoodsPurchase,
    t1.OnlinePlatform,
    t1.CrdtLimitExceeded,
    t1.TradeType,
    t1.VisitFeedback,
    t1.Subclassification,
    t1.LargePurchasingCoop,
    t1.SmallPurchasingCoop,
    t1.WholesaleCoop,
    t1.MarketingCoop,
    t1.RegionalCoop,
    t1.Apochannel,
    t1.AdvtShowcase,
    t1.CounterDisplay,
    t1.Banner,
    t1.ContractedCust,
    t1.BuyingGroup,
    t1.ChainStoreType,
    t1.LocalArea,
    t1.RBDistrict,
    t1.EmailAddress,
    t1.OwnerName,
    t1.PhoneNumber,
    t1.FaxNumber,
    t1.Country,
    t1.Source,
    t1.IsDeleted,
    t1.CreatedDate,
    t1.LastModifiedDate,
    t1.ETLDate,
    t1.SourceFile,
    t1.HashKey,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Account_2_view t1
    LEFT JOIN (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(enddate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Account_2_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
    LEFT JOIN (
        SELECT
            ExecAccountId,
            MIN(startDate) AS minStartDate,
            CAST(
                COALESCE(
                    DATE_FORMAT(MIN(createdDate), 'yyyyMMdd'),
                    '20100101'
                ) AS INT
            ) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_Account_2_view
        GROUP BY
            ExecAccountId
    ) t3 ON t1.ExecAccountId = t3.ExecAccountId
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

# get_view_definition(view)
create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_accountterritory_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_accountterritory_view"
view_definition = f""" 
SELECT
    fixEndDate,
    NextSemanticHashKey,
    PreviousSemanticHashKey,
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
    CreatedDate,
    CreatedById,
    LastModifiedDate,
    LastModifiedById,
    ExecAccountSrcId,
    SalesTerritorySrcId,
    Country,
    SourceFile,
    HashKey,
    SemanticHashKey,
    DQ,
    DQR
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY AccountTerritoryId
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY AccountTerritoryId
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY AccountTerritoryId
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_AccountTerritoryHistory_2
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_accountterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_accountterritory_2"
view_definition = f""" 
SELECT
    t1.AccountTerritoryId,
    t1.SalesTerritoryId,
    t1.ExecAccountId,
    t1.RBTarget,
    t1.Source,
    t1.ETLDate,
    t1.AccountTerritorySrcId,
    t1.RowCause,
    t1.OwnerId,
    t1.OwnerSrcId,
    t1.IsDeleted,
    CASE
        WHEN t1.Source = 'Newspage_PH' THEN t1.StartDate
        ELSE COALESCE(t3.minCreatedDate, t1.StartDate)
    END as StartDate,
    CASE
        WHEN LEFT(t1.EndDate, 4) = '9999' THEN t1.EndDate
        ELSE COALESCE(t2.newEndDate, t1.EndDate)
    END AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.AccountTerritoryId
            ORDER BY
                COALESCE(t2.newEndDate, t1.EndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.CreatedDate,
    t1.CreatedById,
    t1.LastModifiedDate,
    t1.LastModifiedById,
    t1.ExecAccountSrcId,
    t1.SalesTerritorySrcId,
    t1.Country,
    t1.SourceFile,
    t1.HashKey,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_accountterritory_view t1
    LEFT JOIN (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(enddate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_accountterritory_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixendDate = t2.maxEndDate
    LEFT JOIN (
        SELECT
            AccountTerritoryId,
            MIN(startDate) AS minStartDate,
            CAST(
                COALESCE(
                    DATE_FORMAT(MIN(createdDate), 'yyyyMMdd'),
                    '20100101'
                ) AS INT
            ) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_accountterritory_view
        GROUP BY
            AccountTerritoryId
    ) t3 ON t1.AccountTerritoryId = t3.AccountTerritoryId
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_approveddocumenthistory_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_approveddocumenthistory_view"
view_definition = f"""
with ApprovedDocumentSrcId_asc as (
    select
        *
    from
        (
            select
                *,
                row_number() over (
                    partition by ApprovedDocumentSrcId
                    order by
                        startdate
                ) as rn
            from
                (
                    select
                        distinct ApprovedDocumentSrcId,
                        min(startdate) as startdate,
                        max(enddate) as enddate
                    from
                        { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ApprovedDocumentHistory
                    group by
                        ApprovedDocumentSrcId
                )
        )
    where
        rn = 1
),
ApprovedDocumentSrcId_desc as (
    select
        *
    from
        (
            select
                *,
                row_number() over (
                    partition by ApprovedDocumentSrcId
                    order by
                        startdate desc
                ) as rn
            from
                (
                    select
                        distinct ApprovedDocumentSrcId,
                        min(startdate) as startdate,
                        max(enddate) as enddate
                    from
                        { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ApprovedDocumentHistory
                    group by
                        ApprovedDocumentSrcId
                )
        )
    where
        rn = 1
)
SELECT
    fixEndDate,
    NextSemanticHashKey,
    PreviousSemanticHashKey,
    a.ApprovedDocumentSrcId,
    ApprovedDocumentOwnerSrcId,
    a.EndDate,
    a.StartDate,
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
    HashKey,
    semanticHashKey,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    SourceFile,
    DQ,
    DQR
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY ApprovedDocumentSrcId
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY ApprovedDocumentSrcId
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY ApprovedDocumentSrcId
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ApprovedDocumentHistory
                    )
                WHERE
                    NextSemanticHashKey IS null
                    OR PreviousSemanticHashKey IS null
                    OR SemanticHashKey != NextSemanticHashKey
                    OR SemanticHashKey != PreviousSemanticHashKey
            )
    ) a
    left join ApprovedDocumentSrcId_asc b on a.ApprovedDocumentSrcId = b.ApprovedDocumentSrcId
    left join ApprovedDocumentSrcId_desc c on a.ApprovedDocumentSrcId = c.ApprovedDocumentSrcId
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_approveddocument

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_approveddocument"
view_definition = f""" 
SELECT
    t1.ApprovedDocumentSrcId,
    t1.ApprovedDocumentOwnerSrcId,
    COALESCE(t3.minCreatedDate, t1.StartDate) AS StartDate,
    t1.fixEndDate AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.ApprovedDocumentSrcId
            ORDER BY
                t1.fixEndDate DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.maxEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.Country,
    t1.Source,
    t1.Name,
    t1.CurrencyIsoCode,
    t1.RecordTypeId,
    t1.CreatedDate,
    t1.CreatedById,
    t1.LastModifiedById,
    t1.SystemModstamp,
    t1.LastActivityDate,
    t1.MayEdit,
    t1.IsLocked,
    t1.LastViewedDate,
    t1.LastReferencedDate,
    t1.DetailGroupSrcId,
    t1.ConnectionReceivedId,
    t1.ConnectionSentId,
    t1.DocumentDescription,
    t1.DocumentHostURL,
    t1.DocumentID,
    t1.DocumentLastModDateTime,
    t1.EmailAllowsDocuments,
    t1.EmailDomain,
    t1.EmailSubject,
    t1.EmailTemplateFragmentDocumentID,
    t1.EmailTemplateFragmentHTML,
    t1.ISIDocumentID,
    t1.Language,
    t1.OtherDocumentID,
    t1.PIDocumentID,
    t1.PieceDocumentID,
    t1.ProductSrcId,
    t1.Status,
    t1.VaultInstanceID,
    t1.AllowAnyProductFragment,
    t1.AllowedDocumentIDs,
    t1.EngageDocumentId,
    t1.VaultDocumentID,
    t1.KeyMessage,
    t1.EventsManagementSubtype,
    t1.Survey,
    t1.ContentType,
    t1.Bcc,
    t1.Audience1,
    t1.CCRMSSharingCode,
    t1.LineofBusiness,
    t1.AudienceCustomValue,
    t1.Audience2,
    t1.BusinessUnitCustomValue,
    t1.BusinessUnit,
    t1.Campaign,
    t1.HCPAdvocacyCustomValue,
    t1.HCPAdvocacy,
    t1.HCPPersonaColorCustomValue,
    t1.HCPPersonaColor,
    t1.StageCustomValue,
    t1.Stage,
    t1.HCPContentType,
    t1.HashKey,
    t1.semanticHashKey,
    t1.ETLDate,
    t1.IsDeleted,
    t1.LastModifiedDate,
    t1.SourceFile,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ApprovedDocumentHistory_view t1
    LEFT JOIN (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ApprovedDocumentHistory_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
    LEFT JOIN (
        SELECT
            ApprovedDocumentSrcId,
            MIN(startDate) AS minStartDate,
            COALESCE(
                DATE_FORMAT(MIN(createdDate), 'yyyyMMdd'),
                '20100101'
            ) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ApprovedDocumentHistory_view
        GROUP BY
            ApprovedDocumentSrcId
    ) t3 ON t1.ApprovedDocumentSrcId = t3.ApprovedDocumentSrcId
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_call

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_call"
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
    SourceFile,
    DQ,
    DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_callattendee
where
    isParentCall = True
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_callgridhistory_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_callgridhistory_view"
view_definition = f""" 
SELECT
    fixEndDate,
    NextSemanticHashKey,
    PreviousSemanticHashKey,
    CallGridSrcID,
    CallGridID,
    SalesRepSrcId,
    SalesRepId,
    IsDeleted,
    CallGridName,
    StartDate,
    EndDate,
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
    semanticHashKey,
    SourceFile,
    DQ,
    DQR
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY CallGridID
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY CallGridID
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY CallGridID
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CallGridHistory
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_callgrid

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_callgrid"
view_definition = f""" 
SELECT
    t1.CallGridSrcID,
    t1.CallGridID,
    t1.SalesRepSrcId,
    t1.SalesRepId,
    t1.IsDeleted,
    t1.CallGridName,
    COALESCE(t3.minCreatedDate, t1.StartDate) AS StartDate,
    COALESCE(t2.newEndDate, t1.fixEndDate) AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.CallGridID
            ORDER BY
                t1.fixEndDate DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.maxEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.CurrencyIsoCode,
    t1.CreatedDate,
    t1.CreatedBySrcId,
    t1.CreatedById,
    t1.LastModifiedDate,
    t1.AccountType,
    t1.ParentRecordType,
    t1.SecondaryMedicalSpeciality,
    t1.PrimaryMedicalSpeciality,
    t1.Country,
    t1.Department,
    t1.Priority,
    t1.ProductSrcId,
    t1.ProductId,
    t1.RecordType,
    t1.Visit,
    t1.CycleTeam,
    t1.Source,
    t1.ETLDate,
    t1.HashKey,
    t1.SourceFile,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CallGridHistory_view t1
    LEFT JOIN (
        SELECT
            source,
            country,
            CallGridID,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(fixEndDate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CallGridHistory_view
        GROUP BY
            source,
            country,
            CallGridID
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
    AND t1.CallGridID = t2.CallGridID
    LEFT JOIN (
        SELECT
            CallGridID,
            MIN(startDate) AS minStartDate,
            COALESCE(
                DATE_FORMAT(MIN(createdDate), 'yyyyMMdd'),
                '20100101'
            ) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_CallGridHistory_view
        GROUP BY
            CallGridID
    ) t3 ON t1.CallGridID = t3.CallGridID
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_channelpreferencehistory_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_channelpreferencehistory_view"
view_definition = f""" 
SELECT
    *
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY ChannelPreferenceId
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY ChannelPreferenceId
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY ChannelPreferenceId
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_channelpreference

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_channelpreference"
view_definition = f""" 
SELECT
    t1.ChannelPreferenceId,
    t1.ChannelPreferenceSrcId,
    COALESCE(t3.minCreatedDate, t1.StartDate) AS startDate,
    COALESCE(t2.newEndDate, t1.fixEndDate) AS EndDate,
    CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsLatest,
    t1.IsDeleted,
    t1.Source,
    t1.Country,
    t1.ExecAccountSrcId,
    t1.ExecAccountId,
    t1.Purpose,
    t1.PriorityChannel1,
    t1.SubChannel1,
    t1.PriorityChannel2,
    t1.SubChannel2,
    t1.PriorityChannel3,
    t1.SubChannel3,
    t1.CreatedDate,
    t1.CreatedBySrcId,
    t1.CreatedById,
    t1.LastModifiedDate,
    t1.HashKey,
    t1.SemanticHashKey,
    t1.ETLDate,
    t1.SourceFile,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory_view t1
    LEFT JOIN --Assume as least one territory is open for each country,source combo.
    --Where an end date for a country,source combo matches the max end date for that
    --country/source combo then infer it is open territory and extend end date to two years
    -- in future.
    (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(fixEndDate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
    LEFT JOIN --Where a record is the first version of a salesrep record make the earliest start date
    -- equal to the record created date.
    (
        SELECT
            ChannelPreferenceId,
            MIN(startDate) AS minStartDate,
            DATE_FORMAT(MIN(createdDate), 'yyyyMMdd') AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ChannelPreferenceHistory_view
        GROUP BY
            ChannelPreferenceId
    ) t3 ON t1.ChannelPreferenceId = t3.ChannelPreferenceId
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_personhistory_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_personhistory_view"
view_definition = f""" 
with personID_asc as (
    select
        *
    from
        (
            select
                *,
                row_number() over(
                    partition by personId
                    order by
                        startdate
                ) as rn
            from
                (
                    select
                        distinct personId,
                        LTRIM('0', PhysicianRegistrationCode) as PhysicianRegistrationCode,
                        min(startdate) as startdate,
                        max(enddate) as enddate
                    from
                        { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_personHistory
                    where
                        PhysicianRegistrationCode is not null
                    group by
                        personId,
                        PhysicianRegistrationCode
                )
        )
    where
        rn = 1
),
personID_desc as (
    select
        *
    from
        (
            select
                *,
                row_number() over(
                    partition by personId
                    order by
                        startdate desc
                ) as rn
            from
                (
                    select
                        distinct personId,
                        LTRIM('0', PhysicianRegistrationCode) as PhysicianRegistrationCode,
                        min(startdate) as startdate,
                        max(enddate) as enddate
                    from
                        { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_personHistory
                    where
                        PhysicianRegistrationCode is not null
                    group by
                        personId,
                        PhysicianRegistrationCode
                )
        )
    where
        rn = 1
)
SELECT
    fixEndDate,
    NextSemanticHashKey,
    PreviousSemanticHashKey,
    a.PersonId,
    PersonSrcId,
    a.EndDate,
    a.StartDate,
    Country,
    Source,
    AddressLine1,
    AddressLine2,
    AddressLine3,
    Brick,
    City,
    Classification,
    Classification_LOV,
    CreatedDate,
    DoNotCall,
    Email,
    SocialMediaID,
    ExternalId1,
    ExternalId2,
    Firstname,
    FormattedName,
    HashKey,
    SemanticHashKey,
    HasOptedOutOfEmail,
    HasOptedOutOfFax,
    HCPPersona,
    LastName,
    Latitude,
    Longitude,
    ThirdPartyKeyID,
    ParentAccountId,
    ParentAccountSrcId,
    PersonSubType,
    PersonType,
    PersonType_LOV,
    Phone,
    MobilePhone,
    PostalCode,
    PreferredCommunicationChannel,
    PrimaryMedicalSpecialty,
    PrimaryMedicalSpecialty_LOV,
    Region,
    Salutation,
    SecondaryEmail,
    SecondaryMedicalSpecialty,
    SecondaryMedicalSpecialty_LOV,
    ReportingSpecialty,
    ReportingSpecialty_LOV,
    case
        when a.PhysicianRegistrationCode is null
        and a.startdate < b.startdate then b.PhysicianRegistrationCode
        when a.PhysicianRegistrationCode is null
        and a.startdate > c.startdate then c.PhysicianRegistrationCode
        else a.PhysicianRegistrationCode
    end as PhysicianRegistrationCode,
    RBSpecialty,
    RBSpecialty_LOV,
    State,
    Status,
    Status_LOV,
    SuffixName,
    ETLDate,
    IsDeleted,
    LastModifiedDate,
    SourceFile,
    HealthClassification,
    HealthSegmentation,
    NutritionSegmentation,
    DQ,
    DQR
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY PersonId
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY PersonId
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY PersonId
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_PersonHistory
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) a
    left join personID_asc b on a.personId = b.personId
    left join personID_desc c on a.personId = c.personId --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_person

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_person"
view_definition = f""" 
SELECT
    t1.PersonId,
    t1.PersonSrcId,
    COALESCE(t3.minCreatedDate, t1.StartDate) AS StartDate,
    COALESCE(t2.newEndDate, t1.fixEndDate) AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.PersonId
            ORDER BY
                COALESCE(t2.newEndDate, t1.fixEndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.ParentAccountId,
    t1.ParentAccountSrcId,
    t1.PersonType_LOV,
    t1.PrimaryMedicalSpecialty_LOV,
    t1.SecondaryMedicalSpecialty_LOV,
    t1.Status_LOV,
    t1.Classification_LOV,
    t1.ReportingSpecialty_LOV,
    t1.ReportingSpecialty,
    t1.PhysicianRegistrationCode,
    t1.SourceFile,
    t1.IsDeleted,
    t1.LastName,
    t1.Firstname,
    t1.Salutation,
    t1.FormattedName,
    t1.PersonType,
    t1.PersonSubType,
    t1.HCPPersona,
    t1.Classification,
    t1.Status,
    t1.SuffixName,
    t1.AddressLine2,
    t1.AddressLine3,
    t1.Brick,
    t1.Region,
    t1.PrimaryMedicalSpecialty,
    t1.SecondaryMedicalSpecialty,
    t1.AddressLine1,
    t1.City,
    t1.State,
    t1.PostalCode,
    t1.Country,
    t1.Latitude,
    t1.ThirdPartyKeyID,
    t1.Longitude,
    t1.Phone,
    t1.MobilePhone,
    t1.Email,
    t1.SocialMediaID,
    t1.HasOptedOutOfEmail,
    t1.HasOptedOutOfFax,
    t1.DoNotCall,
    t1.CreatedDate,
    t1.LastModifiedDate,
    t1.Source,
    t1.ETLDate,
    t1.ExternalId1,
    t1.ExternalId2,
    t1.PreferredCommunicationChannel,
    t1.SecondaryEmail,
    t1.HealthClassification,
    t1.HealthSegmentation,
    t1.NutritionSegmentation,
    t1.HashKey,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_PersonHistory_view t1
    LEFT JOIN --Assume as least one territory is open for each country,source combo.
    --Where an end date for a country,source combo matches the max end date for that
    --country/source combo then infer it is open territory and extend end date to two years
    -- in future.
    (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(fixEndDate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_PersonHistory_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
    LEFT JOIN --Where a record is the first version of a salesrep record make the earliest start date
    -- equal to the record created date.
    (
        SELECT
            Personid,
            MIN(startDate) AS minStartDate,
            COALESCE(
                DATE_FORMAT(MIN(createdDate), 'yyyyMMdd'),
                '20100101'
            ) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_PersonHistory_view
        GROUP BY
            Personid
    ) t3 ON t1.Personid = t3.Personid
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_productmetrics

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_productmetrics"
view_definition = f""" 
SELECT
    t1.ProdMetricsId,
    t1.ProdMetricsSrcId,
    t1.StartDate,
    COALESCE(t2.newEndDate, t1.EndDate) AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.ProdMetricsId
            ORDER BY
                COALESCE(t2.newEndDate, t1.EndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.HashKey,
    t1.IsDeleted,
    t1.Name,
    t1.CurrencyIsoCode,
    t1.CreatedDate,
    t1.CreatedById,
    t1.LastModifiedDate,
    t1.LastModifiedById,
    t1.ExecPersonId,
    t1.ExecPersonSrcId,
    t1.ProductGroupId,
    t1.ProductGroupSrcId,
    t1.External_ID,
    t1.Detail_Group,
    t1.BrandPotential,
    t1.RB_Brand_Advocacy,
    t1.Stage1_BrandAdvocacy,
    t1.Stage2_BrandAdvocacy,
    t1.Stage3_BrandAdvocacy,
    t1.Stage4_BrandAdvocacy,
    t1.BTR1,
    t1.BTR2,
    t1.BTR3,
    t1.Source_Filename,
    t1.ETLDate,
    t1.Source,
    t1.Country,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ProductMetricsHistory_2 t1
    LEFT JOIN --Assume as least one territory is open for each country,source combo.
    --Where an end date for a country,source combo matches the max end date for that
    --country/source combo then infer it is open territory and extend end date to two years
    -- in future.
    (
        SELECT
            source,
            country,
            max(enddate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(enddate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_ProductMetricsHistory_2
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.endDate = t2.maxEndDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_salesterritoryhistory_2_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_salesterritoryhistory_2_view"
view_definition = f""" 
SELECT
    *
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY salesterritoryid
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY salesterritoryid
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY salesterritoryid
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC #mart_SalesRepHistory_2_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_SalesRepHistory_2_view"
view_definition = f""" 
SELECT
    *
FROM
    (
        SELECT
            CASE
                WHEN SemanticHashKey = NextSemanticHashKey THEN LAG(enddate, -1) OVER (
                    PARTITION BY salesrepid
                    ORDER BY
                        startdate
                )
                ELSE EndDate
            END AS fixEndDate,
            *
        FROM
            (
                SELECT
                    *
                FROM
                    (
                        --identify previous and next version of semantic hash key to compare if they are the same
                        SELECT
                            LAG(SemanticHashKey, -1) OVER (
                                PARTITION BY salesrepid
                                ORDER BY
                                    startdate
                            ) AS NextSemanticHashKey,
                            LAG(SemanticHashKey, 1) OVER (
                                PARTITION BY salesrepid
                                ORDER BY
                                    startdate
                            ) AS PreviousSemanticHashKey,
                            *
                        FROM
                            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_salesrephistory_2
                    ) --with this where clause we have first and last version of each record for each continous period of a semantic hash key
                WHERE
                    NextSemanticHashKey IS null --last record
                    OR PreviousSemanticHashKey IS null --first record
                    OR SemanticHashKey != NextSemanticHashKey --change between this record and next
                    OR SemanticHashKey != PreviousSemanticHashKey --change between this record and previous
            )
    ) --filter for just the first instance of a record that has fixed end date
WHERE
    SemanticHashKey != PreviousSemanticHashKey
    OR PreviousSemanticHashKey IS NULL
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_salesrep_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_salesrep_2"
view_definition = f""" 
SELECT
    t1.SalesRepId,
    t1.SalesRepSrcId,
    t1.TerritoryType,
    COALESCE(t3.minCreatedDate, t1.StartDate) AS startDate,
    COALESCE(t2.newEndDate, t1.fixEndDate) AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.SalesRepId
            ORDER BY
                COALESCE(t2.newEndDate, t1.fixEndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.Country,
    t1.Source,
    t1.Channel,
    t1.Channel_LOV,
    t1.CreatedDate,
    t1.DisplayName,
    t1.Email,
    t1.Address,
    t1.City,
    t1.State,
    t1.PostalCode,
    t1.ExternalId,
    t1.ExternalId2,
    t1.FirstName,
    t1.LastName,
    t1.ManagerId,
    t1.ManagerSrcId,
    t1.ManualTeamOverride,
    t1.SalesRepProfile,
    t1.SalesRepProfile_LOV,
    t1.SalesRepStatus,
    t1.SalesRepStatus_LOV,
    t1.SalesTeamName,
    t1.SalesTeamName_LOV,
    t1.Username,
    t1.HashKey,
    t1.ETLDate,
    t1.LastModifiedDate,
    t1.SourceFile,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SalesRepHistory_2_view t1
    LEFT JOIN --Assume as least one territory is open for each country,source combo.
    --Where an end date for a country,source combo matches the max end date for that
    --country/source combo then infer it is open territory and extend end date to two years
    -- in future.
    (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(fixEndDate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SalesRepHistory_2_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
    LEFT JOIN --Where a record is the first version of a salesrep record make the earliest start date
    -- equal to the record created date.
    --If the record does not have a created date set start date to 20100101
    (
        SELECT
            salesrepSrcId,
            MIN(startDate) AS minStartDate,
            COALESCE(
                DATE_FORMAT(MIN(createdDate), 'yyyyMMdd'),
                '20100101'
            ) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SalesRepHistory_2_view
        GROUP BY
            salesrepSrcId
    ) t3 ON t1.salesrepSrcId = t3.salesrepSrcId
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_userterritory_2_view

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_userterritory_2_view"
view_definition = f""" 
SELECT
    t1.UserTerritoryId,
    t1.UserTerritorySrcId,
    t1.SalesRepId,
    t1.SalesRepSrcId,
    t1.TerritoryType,
    t1.SalesTerritoryId,
    t1.SalesTerritorySrcId,
    t1.IsActive,
    COALESCE(t1.StartDate, t3.minCreatedDate) as StartDate,
    COALESCE(t2.newEndDate, t1.EndDate) AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.UserTerritoryId
            ORDER BY
                COALESCE(t2.newEndDate, t1.EndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.LastModifiedDate,
    t1.LastModifiedById,
    t1.SystemModstamp,
    t1.Source_Filename,
    t1.hashKey,
    t1.ETLDate,
    t1.source,
    t1.Country,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_userterritoryhistory_2 t1
    LEFT JOIN --Assume as least one territory is open for each country,source combo.
    --Where an end date for a country,source combo matches the max end date for that
    --country/source combo then infer it is open territory and extend end date to two years
    -- in future.
    (
        SELECT
            source,
            country,
            max(enddate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(enddate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_userterritoryhistory_2
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.endDate = t2.maxEndDate
    LEFT JOIN --Where a record is the first version of a salesrep record make the earliest start date
    -- equal to the record created date.
    --If the record does not have a created date set start date to 20100101
    (
        SELECT
            userterritoryid,
            MIN(startDate) AS minStartDate,
            CAST(COALESCE(NULL, '20100101') AS INT) AS minCreatedDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_userterritoryhistory_2
        GROUP BY
            userterritoryid
    ) t3 ON t1.userterritoryid = t3.userterritoryid
    AND t1.startDate = t3.minStartDate
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_userterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_userterritory_2"
view_definition = f""" 
SELECT
    a.UserTerritoryId,
    a.UserTerritorySrcId,
    a.SalesRepId,
    a.SalesRepSrcId,
    a.TerritoryType,
    a.SalesTerritoryId,
    a.SalesTerritorySrcId,
    a.IsActive,
    CASE
        WHEN a.StartDate = b.PrevhashKeyEndDate THEN DATE_FORMAT(
            DATE_ADD(
                to_timestamp(CAST(a.StartDate AS STRING), 'yyyyMMdd'),
                1
            ),
            'yyyyMMdd'
        )
        ELSE a.StartDate
    END AS StartDate,
    a.EndDate,
    a.IsLatest,
    a.IsCurrent,
    a.LastModifiedDate,
    a.LastModifiedById,
    a.SystemModstamp,
    a.Source_Filename,
    a.hashKey,
    a.ETLDate,
    a.source,
    a.Country,
    a.DQ,
    a.DQR
FROM
    (
        SELECT
            LAG(HashKey, 1) OVER (
                PARTITION BY SalesRepId
                ORDER BY
                    startdate
            ) AS PrevHashKey,
            *
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_userterritory_2_view
    ) a
    LEFT JOIN (
        Select
            Hashkey,
            EndDate as PrevhashKeyEndDate
        from
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_userterritory_2_view
    ) b on a.PrevHashKey = b.Hashkey
"""

# COMMAND ----------

create_view(view, view_definition)

# COMMAND ----------

# MAGIC %md
# MAGIC # mart_salesterritory_2

# COMMAND ----------

view = "sales_pharma_cockpit_gold.mart_salesterritory_2"
view_definition = f""" 
SELECT
    t1.SalesTerritoryId,
    t1.SalesTerritorySrcId,
    t1.StartDate,
    COALESCE(t2.newEndDate, t1.fixEndDate) AS EndDate,
    CASE
        WHEN ROW_NUMBER() OVER (
            PARTITION BY t1.SalesTerritoryId
            ORDER BY
                COALESCE(t2.newEndDate, t1.fixEndDate) DESC
        ) = 1 THEN True
        ELSE False
    END AS IsLatest,
    CASE
        WHEN t2.newEndDate IS NULL THEN False
        ELSE True
    END AS IsCurrent,
    t1.TerritoryCategory,
    t1.GeotreeLevel,
    t1.TerritoryName,
    t1.IsParent,
    t1.ParentTerritoryId,
    t1.ParentTerritorySrcId,
    t1.TerritoryCycleTeam,
    t1.Description,
    t1.ExternalId,
    t1.Country,
    t1.source,
    t1.LastModifiedDate,
    t1.LastModifiedById,
    t1.SourceFile,
    t1.hashKey,
    t1.ETLDate,
    t1.DQ,
    t1.DQR
FROM
    { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2_view t1
    LEFT JOIN --Assume as least one territory is open for each country,source combo.
    --Where an end date for a country,source combo matches the max end date for that
    --country/source combo then infer it is open territory and extend end date to two years
    -- in future.
    (
        SELECT
            source,
            country,
            max(fixEndDate) as maxEndDate,
            DATE_FORMAT(
                DATE_ADD(
                    to_timestamp(CAST(max(enddate) AS STRING), 'yyyyMMdd'),
                    730
                ),
                'yyyyMMdd'
            ) AS newEndDate
        FROM
            { SALES_CATALOG }.sales_pharma_cockpit_gold.mart_SalesTerritoryHistory_2_view
        GROUP BY
            source,
            country
    ) t2 ON t1.source = t2.source
    AND t1.country = t2.country
    AND t1.fixEndDate = t2.maxEndDate
"""

# COMMAND ----------

create_view(view, view_definition)
