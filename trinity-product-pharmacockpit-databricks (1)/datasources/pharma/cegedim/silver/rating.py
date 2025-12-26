# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import os

from pyspark.sql import functions as F

from pharma import (
    Datasource,
    DataSubDomain,
    Layer,
    ReadStrategy,
    RefreshMode,
    WriteStrategyMode,
)
from pharma.env import CatalogManager
from pharma.config.lakehouse import LakehouseConfig
from pharma.lakehouse import EntityManager
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Constants

# COMMAND ----------

datasource_config = LakehouseConfig(
    id=Datasource.CEGEDIM,
    data_sub_domain=DataSubDomain.PHARMA,
)

entity_id = "dim_rating"
refresh_mode = RefreshMode("full")

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def flatten_df(df):
    keys = [
        ("480", "N_480"),
        ("Abdeckung", "ABDECKUNG"),
        ("Adult Cough/Cold", "ADULT_COUGH_COLD"),
        ("Anzahl an Kassenplätzen", "ANZAHL_AN_KASSENPLATZEN"),
        ("Anzahl an Mitarbeitern", "ANZAHL_AN_MITARBEITERN"),
        (
            "Anzahl der Arztempfehlungen bei GVS Dual",
            "ANZAHL_DER_ARZTEMPFEHLUNGEN_BEI_GVS_DUAL",
        ),
        ("Anzahl Freiwahl-Regale", "ANZAHL_FREIWAHL_REGALE"),
        ("Anzahl Gondeln", "ANZAHL_GONDELN"),
        ("Anzahl Kassenplatze", "ANZAHL_KASSENPLATZE"),
        ("Anzahl Mitarbeiter", "ANZAHL_MITARBEITER"),
        ("Anzahl Sichtwahl-Regale", "ANZAHL_SICHTWAHL_REGALE"),
        ("Apotheken-TV", "APOTHEKEN_TV"),
        ("Apothekentyp", "APOTHEKENTYP"),
        ("Apteka internetowa", "APTEKA_INTERNETOWA"),
        ("Apteki Medyczne", "APTEKI_MEDYCZNE"),
        ("Atiende Embarazos", "ATIENDE_EMBARAZOS"),
        ("Auftragskonto", "AUFTRAGSKONTO"),
        ("Banner", "BANNER"),
        ("Begrundung", "BEGRUNDUNG"),
        ("Betreuer-Hierarchieebene", "BETREUER_HIERARCHIEEBENE"),
        ("BGA-Nummer", "BGA_NUMMER"),
        ("BGA-Nummer2", "BGA_NUMMER2"),
        ("Blisterhaken", "BLISTERHAKEN"),
        ("Boden-Display", "BODEN_DISPLAY"),
        ("Bronze", "BRONZE"),
        ("Call Channel", "CALL_CHANNEL"),
        ("Call Pressure Profile(CPP)", "CALL_PRESSURE_PROFILE_CPP_"),
        ("categoria", "CATEGORIA"),
        ("Categoria/Prioridad sindicada", "CATEGORIA_PRIORIDAD_SINDICADA"),
        ("CC Decile", "CC_DECILE"),
        ("Chain", "CHAIN"),
        ("Channel", "CHANNEL"),
        ("Clasificacion", "CLASIFICACION"),
        ("Classification", "CLASSIFICATION"),
        ("Counter display possible", "COUNTER_DISPLAY_POSSIBLE"),
        ("Coverage Mehtod", "COVERAGE_MEHTOD"),
        ("Coverage Method", "COVERAGE_METHOD"),
        ("Current Active Target", "CURRENT_ACTIVE_TARGET"),
        ("Current Category", "CURRENT_CATEGORY_1"),
        ("DA Decile", "DA_DECILE"),
        ("Dachmarke", "DACHMARKE"),
        ("Decile", "DECILE"),
        ("Degree Of Freedom", "DEGREE_OF_FREEDOM"),
        ("Dettol BP", "DETTOL_BP"),
        ("Dettol", "DETTOL"),
        ("Digestive Health", "DIGESTIVE_HEALTH"),
        ("EHR", "EHR"),
        ("Einkaufsgemeinschaft", "EINKAUFSGEMEINSCHAFT"),
        ("Einkaufskoop", "EINKAUFSKOOP"),
        ("Elektr Sichwahl", "ELEKTR_SICHWAHL"),
        ("Encuestas", "ENCUESTAS"),
        ("ETH Classification", "ETH_CLASSIFICATION"),
        ("Filialisierung", "FILIALISIERUNG"),
        ("Filialverbung", "FILIALVERBUNG"),
        ("Floor display possible", "FLOOR_DISPLAY_POSSIBLE"),
        ("Frecuencia", "FRECUENCIA"),
        ("Generic Cough/Cold", "GENERIC_COUGH_COLD"),
        ("GH-Erlaubnis", "GH_ERLAUBNIS"),
        ("GH-Kooperation", "GH_KOOPERATION"),
        ("GO BIG", "GO_BIG"),
        ("Gold", "GOLD"),
        ("Grosshandel", "GROSSHANDEL"),
        ("Ha recomendado GAVISCON", "HA_RECOMENDADO_GAVISCON"),
        ("Hauptlieferant GH", "HAUPTLIEFERANT_GH"),
        ("Heart Health", "HEART_HEALTH"),
        ("HH Decile", "HH_DECILE"),
        ("High Value HCP", "HIGH_VALUE_HCP"),
        ("HV Display", "HV_DISPLAY"),
        ("Hygiene & Home", "HYGIENE___HOME"),
        (
            "Ilosc farmaceutow i technikow w aptece",
            "ILOSC_FARMACEUTOW_I_TECHNIKOW_W_APTECE",
        ),
        ("Ilosc okienek", "ILOSC_OKIENEK"),
        ("Industry Pressure Profile(IPP)", "INDUSTRY_PRESSURE_PROFILE_IPP_"),
        ("INDY", "INDY"),
        ("Inhaber (L3)", "INHABER__L3_"),
        ("Institution (L1)", "INSTITUTION__L1_"),
        ("Institutionsmerkmal", "INSTITUTIONSMERKMAL"),
        ("Jahresvereinb 2016", "JAHRESVEREINB_2016"),
        ("Jahresvereinb", "JAHRESVEREINB"),
        ("JV-Bonus", "JV_BONUS"),
        ("Kassenbons je Tag", "KASSENBONS_JE_TAG"),
        ("KKH-Versorgung", "KKH_VERSORGUNG"),
        ("Klassifizierung ADM", "KLASSIFIZIERUNG_ADM"),
        ("Klassifizierung", "KLASSIFIZIERUNG"),
        ("Kontakt", "KONTAKT"),
        ("Kooperation (L2)", "KOOPERATION__L2_"),
        ("Kundenkarte", "KUNDENKARTE"),
        ("LandscapeName", "LANDSCAPENAME"),
        ("Lider de Opinion en su institucion", "LIDER_DE_OPINION_EN_SU_INSTITUCION"),
        ("Lider de Opinion Nacional", "LIDER_DE_OPINION_NACIONAL"),
        ("Lugar de trabajo", "LUGAR_DE_TRABAJO"),
        ("Marketingkoop", "MARKETINGKOOP"),
        ("Metodo de cobertura", "METODO_DE_COBERTURA"),
        ("N pacientes diarios", "N_PACIENTES_DIARIOS"),
        ("Non-RX", "NON_RX"),
        ("Number of Employee", "NUMBER_OF_EMPLOYEE"),
        ("Nuromol LP", "NUROMOL_LP"),
        ("Order Allowed", "ORDER_ALLOWED"),
        ("Other Specialization", "OTHER_SPECIALIZATION"),
        ("Overall Rating (RB Sales)", "OVERALL_RATING__RB_SALES_"),
        ("Overall Rating", "OVERALL_RATING"),
        ("Partner Type", "PARTNER_TYPE"),
        ("PCP TARGET", "PCP_TARGET"),
        ("PEDS", "PEDS"),
        ("Permanent Display", "PERMANENT_DISPLAY"),
        ("Pilot UCC Name", "PILOT_UCC_NAME"),
        ("Pilot UCC", "PILOT_UCC"),
        ("Plan anual 2016", "PLAN_ANUAL_2016"),
        ("Platinum", "PLATINUM"),
        ("Positionierung", "POSITIONIERUNG"),
        ("Potencjał IMS", "POTENCJAL_IMS"),
        ("Potencjał klienta", "POTENCJAL_KLIENTA"),
        ("Potencjał", "POTENCJAL"),
        ("Potential", "POTENTIAL"),
        ("Prescriber Blitz", "PRESCRIBER_BLITZ"),
        ("Profesor Universitario", "PROFESOR_UNIVERSITARIO"),
        ("ProV SB/Generic Decile", "PROV_SB_GENERIC_DECILE"),
        ("ProVoice CC Decile", "PROVOICE_CC_DECILE"),
        ("Rango de pacientes/dia", "RANGO_DE_PACIENTES_DIA"),
        ("RB-ApothekenPanel", "RB_APOTHEKENPANEL"),
        ("RB-Umsatz", "RB_UMSATZ"),
        (
            "Recomendacion de productos financiados",
            "RECOMENDACION_DE_PRODUCTOS_FINANCIADOS",
        ),
        ("Recomienda complementos - vitaminas", "RECOMIENDA_COMPLEMENTOS_VITAMINAS"),
        ("Recomienda Cosmeticos", "RECOMIENDA_COSMETICOS"),
        ("Reg Einkaufskoop", "REG_EINKAUFSKOOP"),
        ("Regal-Display", "REGAL_DISPLAY"),
        ("Region / Team", "REGION_TEAM"),
        ("Rodzaj klienta", "RODZAJ_KLIENTA"),
        ("Rodzaj kontraktu", "RODZAJ_KONTRAKTU"),
        ("RX TARGET", "RX_TARGET"),
        ("RX", "RX"),
        ("Schaufenster fur Werbung", "SCHAUFENSTER_FUR_WERBUNG"),
        ("Schaufensterdekoration", "SCHAUFENSTERDEKORATION"),
        ("Scholl 3 Sided Stand", "SCHOLL_3_SIDED_STAND"),
        ("Scholl Kompetenz-Center", "SCHOLL_KOMPETENZ_CENTER"),
        ("Scholl", "SCHOLL"),
        ("Segmentacion medico", "SEGMENTACION_MEDICO"),
        ("SEPA", "SEPA"),
        ("Shelf-Display Possible", "SHELF_DISPLAY_POSSIBLE"),
        ("Siec", "SIEC"),
        ("Sonstige Spezialisierung", "SONSTIGE_SPEZIALISIERUNG"),
        ("SPECIALIST", "SPECIALIST"),
        ("Spezialisierung der Apotheke:", "SPEZIALISIERUNG_DER_APOTHEKE"),
        ("Standort der Apotheke", "STANDORT_DER_APOTHEKE"),
        ("Stellung HV-Displays", "STELLUNG_HV_DISPLAYS"),
        ("Target", "TARGET"),
        ("Targeted", "TARGETED"),
        ("Targeting Project Test", "TARGETING_PROJECT_TEST"),
        ("Telesales Target", "TELESALES_TARGET"),
        ("Terytorium", "TERYTORIUM"),
        ("Tipo de Establecimiento", "TIPO_DE_ESTABLECIMIENTO"),
        ("TM odpowiedzialny za siec", "TM_ODPOWIEDZIALNY_ZA_SIEC"),
        ("Trade Type", "TRADE_TYPE_1"),
        ("UCC Pilot 2", "UCC_PILOT_2"),
        ("UCC", "UCC"),
        ("Upper Respiratory", "UPPER_RESPIRATORY"),
        ("Versandshop", "VERSANDSHOP"),
        ("Vertretung", "VERTRETUNG"),
        ("Vertriebszentrum", "VERTRIEBSZENTRUM"),
        ("Vision Pharmacy Target", "VISION_PHARMACY_TARGET"),
        ("Warenbezug", "WARENBEZUG"),
        ("Wholesaler", "WHOLESALER"),
        ("Window Decoration Possible", "WINDOW_DECORATION_POSSIBLE"),
        ("Winter Promo", "WINTER_PROMO"),
        ("Winterbevorratung", "WINTERBEVORRATUNG"),
        ("Аптечная карта", "PHARMACY_CARD"),
        ("Время работы", "WORKING_HOURS"),
        ("Госпитальный ассортимент", "HOSPITAL_RANGE"),
        ("Группа  продуктов Расч", "ESTIMATED_GROUP_PRODUCTS"),
        ("Договор поставки MMP", "SUPPLY_CONTRACT_MMP"),
        ("Договора с конкурентами", "AGREEMENTS_WITH_COMPETITORS"),
        ("Закрытие договора", "CLOSING_THE_CONTRACT"),
        ("Закрытие маркет договора", "CLOSING_MARKET_AGREEMENT"),
        ("Категория", "CATEGORY"),
        ("Кол-во рекомендаций", "NUMBER_OF_RECOMMENDATIONS"),
        ("Количество касс", "NUMBER_OF_OFFICES"),
        ("Лубриканты", "LUBRICANTS"),
        ("Маркетинговый договор ММР", "MARKETING_AGREEMENT_MMP"),
        ("Пластыри", "PLASTERS"),
        ("Презервативы", "CONDOMS"),
        ("Процедура заказа", "ORDERING_PROCEDURE"),
        ("Прошлая категория", "PREVIOUS_CATEGORY"),
        ("Размер торгового зала", "SIZE_AREA"),
        ("Родительская сеть", "PAR_NTW"),
        ("Сетевая и независимая", "CHNINDP_NEW"),
        ("Сетевая и независимая", "NETWORK_AND_INDEPENDENT"),
        ("Сетевая или независимая", "NETWORK_OR_INDEPENDENT"),
        ("Сеть NKA", "NKA_CHAIN"),
        ("Сеть", "NETWK"),
        ("Специальность RB", "SPECIALITY_RB"),
        ("Стандартный Договор", "STANDARD_CONTRACT"),
        ("Текущая категория", "CURRENT_CATEGORY_2"),
        ("Тесты", "TESTS"),
        ("Тип выплат Sell-In", "PAYMENT_TYPE_SELL_IN"),
        ("Тип выплаты PDP", "PAYMENT_TYPE_PDP"),
        ("Тип выплаты договора поставки", "PAYMENT_TYPE_DELIVERY_AGREEMENT"),
        ("Тип выплаты маркет договора", "PAYMENT__TYPE_MARKETING_AGREEMENTS"),
        ("Тип прикассовой зоны", "TYPE_OF_CHECKOUT_AREA"),
        ("Участие в PDP", "PARTICIPATION_IN_THE_PDP"),
        ("Участие в Sell-In", "PARTICIPATION_IN_THE_SELL_IN"),
        ("Форма торговли", "TRADE_TYPE_RU"),
        ("целевой?", "INTARGET"),
    ]

    df = df.withColumn(
        "normalized_code_type",
        F.when(
            F.col("code_type").isin("Degree of Freedom", "Degree of freedom"),
            "Degree Of Freedom",
        )
        .when(F.col("code_type") == "Trade type", "Trade Type")
        .when(F.col("code_type") == "Vision Pharmacy target", "Vision Pharmacy Target")
        .otherwise(F.col("code_type")),
    ).withColumn(
        "group_map", F.create_map(F.col("normalized_code_type"), F.col("description"))
    )

    df = df.select(
        "CUSTOMER_ID",
        "tenant_id",
        "month_id",
        "date_id",
        "trinity_raw_file_path",
        "trinity_raw_file_name",
        "group_map",
    )

    df = df.groupBy(
        "CUSTOMER_ID",
        "tenant_id",
        "month_id",
        "date_id",
        "trinity_raw_file_path",
        "trinity_raw_file_name",
    ).agg(
        *[
            F.concat_ws("", F.collect_list(F.col("group_map").getItem(key))).alias(
                alias
            )
            for key, alias in keys
        ]
    )
    return df

# COMMAND ----------

# MAGIC %md
# MAGIC # Variables

# COMMAND ----------

notebook_name = os.path.basename(
    dbutils.notebook.entry_point.getDbutils()
    .notebook()
    .getContext()
    .notebookPath()
    .get()
)
logger = Logger(notebook_name)

silver_entity_manager = EntityManager(
    lakehouse_id=Datasource.CEGEDIM,
    entity_id=entity_id,
    layer_id=Layer.SILVER,
)

qualified_target_table_name = silver_entity_manager.qualified_table_name
write_mode = WriteStrategyMode.OVERWRITE if refresh_mode == RefreshMode.FULL else None
is_incremental = refresh_mode == RefreshMode.INCREMENTAL

# COMMAND ----------

logger.info(f"Running load for {qualified_target_table_name}")

if is_incremental:
    logger.info(f"Running in incremental refresh mode")
else:
    logger.info(f"Running in full refresh mode")

# COMMAND ----------

# MAGIC %md
# MAGIC # Read source data

# COMMAND ----------

# Get the source data - will use autoloader based on config
df = silver_entity_manager.entity_reader.read_source(
    incremental=is_incremental,
    incremental_start_time=None,
    incremental_end_time=None,
)

# COMMAND ----------

if not df:
    dbutils.notebook.exit(
        f"DATA_NOT_FOUND: No data was found on raw layer for {entity_id}"
    )

# COMMAND ----------

# MAGIC %md
# MAGIC # Transformations

# COMMAND ----------

df = flatten_df(df)

# COMMAND ----------

# Add audit columns
df = silver_entity_manager.entity_transformer.add_audit_columns(df)

# Cast datatypes
df = silver_entity_manager.entity_transformer.cast_datatype(df)

# Select only configured columns
df = silver_entity_manager.entity_transformer.select_columns(df)

# COMMAND ----------

# MAGIC %md
# MAGIC # Load

# COMMAND ----------

silver_entity_manager.entity_writer.write(df, mode=write_mode)

# COMMAND ----------

dbutils.notebook.exit("SUCCESS")
