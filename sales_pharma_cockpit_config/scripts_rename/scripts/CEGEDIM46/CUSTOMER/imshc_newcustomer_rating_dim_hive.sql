CREATE OR REPLACE TEMPORARY VIEW stg_dim_imshc_customer_rating AS

select 
customer_id,
tenant_id,
concat_ws('',b.N_480) as N_480,
concat_ws('',b.ABDECKUNG) as ABDECKUNG,
concat_ws('',b.ADULT_COUGH_COLD) as ADULT_COUGH_COLD,
concat_ws('',b.ANZAHL_FREIWAHL_REGALE) as ANZAHL_FREIWAHL_REGALE,
concat_ws('',b.ANZAHL_GONDELN) as ANZAHL_GONDELN,
concat_ws('',b.ANZAHL_KASSENPLATZE) as ANZAHL_KASSENPLATZE,
concat_ws('',b.ANZAHL_MITARBEITER) as ANZAHL_MITARBEITER,
concat_ws('',b.ANZAHL_SICHTWAHL_REGALE) as ANZAHL_SICHTWAHL_REGALE,
concat_ws('',b.ANZAHL_AN_KASSENPLATZEN) as ANZAHL_AN_KASSENPLATZEN,
concat_ws('',b.ANZAHL_AN_MITARBEITERN) as ANZAHL_AN_MITARBEITERN,
concat_ws('',b.ANZAHL_DER_ARZTEMPFEHLUNGEN_BEI_GVS_DUAL) as ANZAHL_DER_ARZTEMPFEHLUNGEN_BEI_GVS_DUAL,
concat_ws('',b.APOTHEKEN_TV) as APOTHEKEN_TV,
concat_ws('',b.APOTHEKENTYP) as APOTHEKENTYP,
concat_ws('',b.APTEKA_INTERNETOWA) as APTEKA_INTERNETOWA,
concat_ws('',b.APTEKI_MEDYCZNE) as APTEKI_MEDYCZNE,
concat_ws('',b.ATIENDE_EMBARAZOS) as ATIENDE_EMBARAZOS,
concat_ws('',b.AUFTRAGSKONTO) as AUFTRAGSKONTO,
concat_ws('',b.BGA_NUMMER) as BGA_NUMMER,
concat_ws('',b.BGA_NUMMER2) as BGA_NUMMER2,
concat_ws('',b.BANNER) as BANNER,
concat_ws('',b.BEGRUNDUNG) as BEGRUNDUNG,
concat_ws('',b.BETREUER_HIERARCHIEEBENE) as BETREUER_HIERARCHIEEBENE,
concat_ws('',b.BLISTERHAKEN) as BLISTERHAKEN,
concat_ws('',b.BODEN_DISPLAY) as BODEN_DISPLAY,
concat_ws('',b.BRONZE) as BRONZE,
concat_ws('',b.CC_DECILE) as CC_DECILE,
concat_ws('',b.CALL_CHANNEL) as CALL_CHANNEL,
concat_ws('',b.CALL_PRESSURE_PROFILE_CPP_) as CALL_PRESSURE_PROFILE_CPP_,
concat_ws('',b.CATEGORIA_PRIORIDAD_SINDICADA) as CATEGORIA_PRIORIDAD_SINDICADA,
concat_ws('',b.CHANNEL) as CHANNEL,
concat_ws('',b.CLASIFICACION) as CLASIFICACION,
concat_ws('',b.CLASSIFICATION) as CLASSIFICATION,
concat_ws('',b.COUNTER_DISPLAY_POSSIBLE) as COUNTER_DISPLAY_POSSIBLE,
concat_ws('',b.COVERAGE_MEHTOD) as COVERAGE_MEHTOD,
concat_ws('',b.COVERAGE_METHOD) as COVERAGE_METHOD,
concat_ws('',b.CURRENT_ACTIVE_TARGET) as CURRENT_ACTIVE_TARGET,
concat_ws('',b.CURRENT_CATEGORY_1) as CURRENT_CATEGORY_1,
concat_ws('',b.DA_DECILE) as DA_DECILE,
concat_ws('',b.DACHMARKE) as DACHMARKE,
concat_ws('',b.DECILE) as DECILE,
concat_ws('',b.DEGREE_OF_FREEDOM) as DEGREE_OF_FREEDOM,
concat_ws('',b.DETTOL) as DETTOL,
concat_ws('',b.DETTOL_BP) as DETTOL_BP,
concat_ws('',b.DIGESTIVE_HEALTH) as DIGESTIVE_HEALTH,
concat_ws('',b.EHR) as EHR,
concat_ws('',b.ETH_CLASSIFICATION) as ETH_CLASSIFICATION,
concat_ws('',b.EINKAUFSGEMEINSCHAFT) as EINKAUFSGEMEINSCHAFT,
concat_ws('',b.EINKAUFSKOOP) as EINKAUFSKOOP,
concat_ws('',b.ELEKTR_SICHWAHL) as ELEKTR_SICHWAHL,
concat_ws('',b.ENCUESTAS) as ENCUESTAS,
concat_ws('',b.FILIALISIERUNG) as FILIALISIERUNG,
concat_ws('',b.FILIALVERBUNG) as FILIALVERBUNG,
concat_ws('',b.FLOOR_DISPLAY_POSSIBLE) as FLOOR_DISPLAY_POSSIBLE,
concat_ws('',b.FRECUENCIA) as FRECUENCIA,
concat_ws('',b.GH_ERLAUBNIS) as GH_ERLAUBNIS,
concat_ws('',b.GH_KOOPERATION) as GH_KOOPERATION,
concat_ws('',b.GO_BIG) as GO_BIG,
concat_ws('',b.GENERIC_COUGH_COLD) as GENERIC_COUGH_COLD,
concat_ws('',b.GOLD) as GOLD,
concat_ws('',b.GROSSHANDEL) as GROSSHANDEL,
concat_ws('',b.HH_DECILE) as HH_DECILE,
concat_ws('',b.HV_DISPLAY) as HV_DISPLAY,
concat_ws('',b.HA_RECOMENDADO_GAVISCON) as HA_RECOMENDADO_GAVISCON,
concat_ws('',b.HAUPTLIEFERANT_GH) as HAUPTLIEFERANT_GH,
concat_ws('',b.HEART_HEALTH) as HEART_HEALTH,
concat_ws('',b.HIGH_VALUE_HCP) as HIGH_VALUE_HCP,
concat_ws('',b.HYGIENE___HOME) as HYGIENE___HOME,
concat_ws('',b.INDY) as INDY,
concat_ws('',b.ILOSC_FARMACEUTOW_I_TECHNIKOW_W_APTECE) as ILOSC_FARMACEUTOW_I_TECHNIKOW_W_APTECE,
concat_ws('',b.ILOSC_OKIENEK) as ILOSC_OKIENEK,
concat_ws('',b.INDUSTRY_PRESSURE_PROFILE_IPP_) as INDUSTRY_PRESSURE_PROFILE_IPP_,
concat_ws('',b.INHABER__L3_) as INHABER__L3_,
concat_ws('',b.INSTITUTION__L1_) as INSTITUTION__L1_,
concat_ws('',b.INSTITUTIONSMERKMAL) as INSTITUTIONSMERKMAL,
concat_ws('',b.JV_BONUS) as JV_BONUS,
concat_ws('',b.JAHRESVEREINB) as JAHRESVEREINB,
concat_ws('',b.JAHRESVEREINB_2016) as JAHRESVEREINB_2016,
concat_ws('',b.KKH_VERSORGUNG) as KKH_VERSORGUNG,
concat_ws('',b.KASSENBONS_JE_TAG) as KASSENBONS_JE_TAG,
concat_ws('',b.KLASSIFIZIERUNG) as KLASSIFIZIERUNG,
concat_ws('',b.KLASSIFIZIERUNG_ADM) as KLASSIFIZIERUNG_ADM,
concat_ws('',b.KONTAKT) as KONTAKT,
concat_ws('',b.KOOPERATION__L2_) as KOOPERATION__L2_,
concat_ws('',b.KUNDENKARTE) as KUNDENKARTE,
concat_ws('',b.LANDSCAPENAME) as LANDSCAPENAME,
concat_ws('',b.LIDER_DE_OPINION_NACIONAL) as LIDER_DE_OPINION_NACIONAL,
concat_ws('',b.LIDER_DE_OPINION_EN_SU_INSTITUCION) as LIDER_DE_OPINION_EN_SU_INSTITUCION,
concat_ws('',b.LUGAR_DE_TRABAJO) as LUGAR_DE_TRABAJO,
concat_ws('',b.MARKETINGKOOP) as MARKETINGKOOP,
concat_ws('',b.METODO_DE_COBERTURA) as METODO_DE_COBERTURA,
concat_ws('',b.N_PACIENTES_DIARIOS) as N_PACIENTES_DIARIOS,
concat_ws('',b.NON_RX) as NON_RX,
concat_ws('',b.NUMBER_OF_EMPLOYEE) as NUMBER_OF_EMPLOYEE,
concat_ws('',b.NUROMOL_LP) as NUROMOL_LP,
concat_ws('',b.ORDER_ALLOWED) as ORDER_ALLOWED,
concat_ws('',b.OTHER_SPECIALIZATION) as OTHER_SPECIALIZATION,
concat_ws('',b.OVERALL_RATING) as OVERALL_RATING,
concat_ws('',b.OVERALL_RATING__RB_SALES_) as OVERALL_RATING__RB_SALES_,
concat_ws('',b.PCP_TARGET) as PCP_TARGET,
concat_ws('',b.PEDS) as PEDS,
concat_ws('',b.PARTNER_TYPE) as PARTNER_TYPE,
concat_ws('',b.PERMANENT_DISPLAY) as PERMANENT_DISPLAY,
concat_ws('',b.PILOT_UCC) as PILOT_UCC,
concat_ws('',b.PILOT_UCC_NAME) as PILOT_UCC_NAME,
concat_ws('',b.PLAN_ANUAL_2016) as PLAN_ANUAL_2016,
concat_ws('',b.PLATINUM) as PLATINUM,
concat_ws('',b.POSITIONIERUNG) as POSITIONIERUNG,
concat_ws('',b.POTENCJAL) as POTENCJAL,
concat_ws('',b.POTENCJAL_IMS) as POTENCJAL_IMS,
concat_ws('',b.POTENCJAL_KLIENTA) as POTENCJAL_KLIENTA,
concat_ws('',b.POTENTIAL) as POTENTIAL,
concat_ws('',b.PRESCRIBER_BLITZ) as PRESCRIBER_BLITZ,
concat_ws('',b.PROV_SB_GENERIC_DECILE) as PROV_SB_GENERIC_DECILE,
concat_ws('',b.PROVOICE_CC_DECILE) as PROVOICE_CC_DECILE,
concat_ws('',b.PROFESOR_UNIVERSITARIO) as PROFESOR_UNIVERSITARIO,
concat_ws('',b.RB_APOTHEKENPANEL) as RB_APOTHEKENPANEL,
concat_ws('',b.RB_UMSATZ) as RB_UMSATZ,
concat_ws('',b.RX) as RX,
concat_ws('',b.RX_TARGET) as RX_TARGET,
concat_ws('',b.RANGO_DE_PACIENTES_DIA) as RANGO_DE_PACIENTES_DIA,
concat_ws('',b.RECOMENDACION_DE_PRODUCTOS_FINANCIADOS) as RECOMENDACION_DE_PRODUCTOS_FINANCIADOS,
concat_ws('',b.RECOMIENDA_COSMETICOS) as RECOMIENDA_COSMETICOS,
concat_ws('',b.RECOMIENDA_COMPLEMENTOS_VITAMINAS) as RECOMIENDA_COMPLEMENTOS_VITAMINAS,
concat_ws('',b.REG_EINKAUFSKOOP) as REG_EINKAUFSKOOP,
concat_ws('',b.REGAL_DISPLAY) as REGAL_DISPLAY,
concat_ws('',b.REGION_TEAM) as REGION_TEAM,
concat_ws('',b.RODZAJ_KLIENTA) as RODZAJ_KLIENTA,
concat_ws('',b.RODZAJ_KONTRAKTU) as RODZAJ_KONTRAKTU,
concat_ws('',b.SEPA) as SEPA,
concat_ws('',b.SPECIALIST) as SPECIALIST,
concat_ws('',b.SCHAUFENSTER_FUR_WERBUNG) as SCHAUFENSTER_FUR_WERBUNG,
concat_ws('',b.SCHAUFENSTERDEKORATION) as SCHAUFENSTERDEKORATION,
concat_ws('',b.SCHOLL) as SCHOLL,
concat_ws('',b.SCHOLL_3_SIDED_STAND) as SCHOLL_3_SIDED_STAND,
concat_ws('',b.SCHOLL_KOMPETENZ_CENTER) as SCHOLL_KOMPETENZ_CENTER,
concat_ws('',b.SEGMENTACION_MEDICO) as SEGMENTACION_MEDICO,
concat_ws('',b.SHELF_DISPLAY_POSSIBLE) as SHELF_DISPLAY_POSSIBLE,
concat_ws('',b.SIEC) as SIEC,
concat_ws('',b.SONSTIGE_SPEZIALISIERUNG) as SONSTIGE_SPEZIALISIERUNG,
concat_ws('',b.SPEZIALISIERUNG_DER_APOTHEKE) as SPEZIALISIERUNG_DER_APOTHEKE,
concat_ws('',b.STANDORT_DER_APOTHEKE) as STANDORT_DER_APOTHEKE,
concat_ws('',b.STELLUNG_HV_DISPLAYS) as STELLUNG_HV_DISPLAYS,
concat_ws('',b.TM_ODPOWIEDZIALNY_ZA_SIEC) as TM_ODPOWIEDZIALNY_ZA_SIEC,
concat_ws('',b.TARGET) as TARGET,
concat_ws('',b.TARGETED) as TARGETED,
concat_ws('',b.TARGETING_PROJECT_TEST) as TARGETING_PROJECT_TEST,
concat_ws('',b.TELESALES_TARGET) as TELESALES_TARGET,
concat_ws('',b.TERYTORIUM) as TERYTORIUM,
concat_ws('',b.TIPO_DE_ESTABLECIMIENTO) as TIPO_DE_ESTABLECIMIENTO,
concat_ws('',b.TRADE_TYPE_1) as TRADE_TYPE_1,
concat_ws('',b.UCC) as UCC,
concat_ws('',b.UCC_PILOT_2) as UCC_PILOT_2,
concat_ws('',b.UPPER_RESPIRATORY) as UPPER_RESPIRATORY,
concat_ws('',b.VERSANDSHOP) as VERSANDSHOP,
concat_ws('',b.VERTRETUNG) as VERTRETUNG,
concat_ws('',b.VERTRIEBSZENTRUM) as VERTRIEBSZENTRUM,
concat_ws('',b.VISION_PHARMACY_TARGET) as VISION_PHARMACY_TARGET,
concat_ws('',b.WARENBEZUG) as WARENBEZUG,
concat_ws('',b.WHOLESALER) as WHOLESALER,
concat_ws('',b.WINDOW_DECORATION_POSSIBLE) as WINDOW_DECORATION_POSSIBLE,
concat_ws('',b.WINTER_PROMO) as WINTER_PROMO,
concat_ws('',b.WINTERBEVORRATUNG) as WINTERBEVORRATUNG,
concat_ws('',b.CATEGORIA) as CATEGORIA,
concat_ws('',b.PHARMACY_CARD) as PHARMACY_CARD,
concat_ws('',b.WORKING_HOURS) as WORKING_HOURS,
concat_ws('',b.HOSPITAL_RANGE) as HOSPITAL_RANGE,
concat_ws('',b.ESTIMATED_GROUP_PRODUCTS) as ESTIMATED_GROUP_PRODUCTS,
concat_ws('',b.SUPPLY_CONTRACT_MMP) as SUPPLY_CONTRACT_MMP,
concat_ws('',b.AGREEMENTS_WITH_COMPETITORS) as AGREEMENTS_WITH_COMPETITORS,
concat_ws('',b.CLOSING_THE_CONTRACT) as CLOSING_THE_CONTRACT,
concat_ws('',b.CLOSING_MARKET_AGREEMENT) as CLOSING_MARKET_AGREEMENT,
concat_ws('',b.CATEGORY) as CATEGORY,
concat_ws('',b.NUMBER_OF_RECOMMENDATIONS) as NUMBER_OF_RECOMMENDATIONS,
concat_ws('',b.NUMBER_OF_OFFICES) as NUMBER_OF_OFFICES,
concat_ws('',b.LUBRICANTS) as LUBRICANTS,
concat_ws('',b.MARKETING_AGREEMENT_MMP) as MARKETING_AGREEMENT_MMP,
concat_ws('',b.PLASTERS) as PLASTERS,
concat_ws('',b.CONDOMS) as CONDOMS,
concat_ws('',b.ORDERING_PROCEDURE) as ORDERING_PROCEDURE,
concat_ws('',b.PREVIOUS_CATEGORY) as PREVIOUS_CATEGORY,
concat_ws('',b.NETWORK_AND_INDEPENDENT) as NETWORK_AND_INDEPENDENT,
concat_ws('',b.NETWORK_OR_INDEPENDENT) as NETWORK_OR_INDEPENDENT,
concat_ws('',b.NKA_CHAIN) as NKA_CHAIN,
concat_ws('',b.SPECIALITY_RB) as SPECIALITY_RB,
concat_ws('',b.STANDARD_CONTRACT) as STANDARD_CONTRACT,
concat_ws('',b.CURRENT_CATEGORY_2) as CURRENT_CATEGORY_2,
concat_ws('',b.TESTS) as TESTS,
concat_ws('',b.PAYMENT_TYPE_SELL_IN) as PAYMENT_TYPE_SELL_IN,
concat_ws('',b.PAYMENT_TYPE_PDP) as PAYMENT_TYPE_PDP,
concat_ws('',b.PAYMENT_TYPE_DELIVERY_AGREEMENT) as PAYMENT_TYPE_DELIVERY_AGREEMENT,
concat_ws('',b.PAYMENT__TYPE_MARKETING_AGREEMENTS) as PAYMENT__TYPE_MARKETING_AGREEMENTS,
concat_ws('',b.TYPE_OF_CHECKOUT_AREA) as TYPE_OF_CHECKOUT_AREA,
concat_ws('',b.PARTICIPATION_IN_THE_PDP) as PARTICIPATION_IN_THE_PDP,
concat_ws('',b.PARTICIPATION_IN_THE_SELL_IN) as PARTICIPATION_IN_THE_SELL_IN,
concat_ws('',b.TRADE_TYPE_RU) as TRADE_TYPE_RU,
concat_ws('',b.INTARGET) as INTARGET,
concat_ws('',b.NETWK) as NETWK,
concat_ws('',b.CHNINDP_NEW) as CHNINDP_NEW,
concat_ws('',b.SIZE_AREA) as SIZE_AREA,
concat_ws('',b.PAR_NTW) as PAR_NTW


from 
    (select customer_id, tenant_id,
collect_list(a.group_map['480']) as N_480,
collect_list(a.group_map['Abdeckung']) as ABDECKUNG,
collect_list(a.group_map['Adult Cough/Cold']) as ADULT_COUGH_COLD,
collect_list(a.group_map['Anzahl Freiwahl-Regale']) as ANZAHL_FREIWAHL_REGALE,
collect_list(a.group_map['Anzahl Gondeln']) as ANZAHL_GONDELN,
collect_list(a.group_map['Anzahl Kassenplatze']) as ANZAHL_KASSENPLATZE,
collect_list(a.group_map['Anzahl Mitarbeiter']) as ANZAHL_MITARBEITER,
collect_list(a.group_map['Anzahl Sichtwahl-Regale']) as ANZAHL_SICHTWAHL_REGALE,
collect_list(a.group_map['Anzahl an Kassenplätzen']) as ANZAHL_AN_KASSENPLATZEN,
collect_list(a.group_map['Anzahl an Mitarbeitern']) as ANZAHL_AN_MITARBEITERN,
collect_list(a.group_map['Anzahl der Arztempfehlungen bei GVS Dual']) as ANZAHL_DER_ARZTEMPFEHLUNGEN_BEI_GVS_DUAL,
collect_list(a.group_map['Apotheken-TV']) as APOTHEKEN_TV,
collect_list(a.group_map['Apothekentyp']) as APOTHEKENTYP,
collect_list(a.group_map['Apteka internetowa']) as APTEKA_INTERNETOWA,
collect_list(a.group_map['Apteki Medyczne']) as APTEKI_MEDYCZNE,
collect_list(a.group_map['Atiende Embarazos']) as ATIENDE_EMBARAZOS,
collect_list(a.group_map['Auftragskonto']) as AUFTRAGSKONTO,
collect_list(a.group_map['BGA-Nummer']) as BGA_NUMMER,
collect_list(a.group_map['BGA-Nummer2']) as BGA_NUMMER2,
collect_list(a.group_map['Banner']) as BANNER,
collect_list(a.group_map['Begrundung']) as BEGRUNDUNG,
collect_list(a.group_map['Betreuer-Hierarchieebene']) as BETREUER_HIERARCHIEEBENE,
collect_list(a.group_map['Blisterhaken']) as BLISTERHAKEN,
collect_list(a.group_map['Boden-Display']) as BODEN_DISPLAY,
collect_list(a.group_map['Bronze']) as BRONZE,
collect_list(a.group_map['CC Decile']) as CC_DECILE,
collect_list(a.group_map['Call Channel']) as CALL_CHANNEL,
collect_list(a.group_map['Call Pressure Profile(CPP)']) as CALL_PRESSURE_PROFILE_CPP_,
collect_list(a.group_map['Categoria/Prioridad sindicada']) as CATEGORIA_PRIORIDAD_SINDICADA,
collect_list(a.group_map['Channel']) as CHANNEL,
collect_list(a.group_map['Clasificacion']) as CLASIFICACION,
collect_list(a.group_map['Classification']) as CLASSIFICATION,
collect_list(a.group_map['Counter display possible']) as COUNTER_DISPLAY_POSSIBLE,
collect_list(a.group_map['Coverage Mehtod']) as COVERAGE_MEHTOD,
collect_list(a.group_map['Coverage Method']) as COVERAGE_METHOD,
collect_list(a.group_map['Current Active Target']) as CURRENT_ACTIVE_TARGET,
collect_list(a.group_map['Current Category']) as CURRENT_CATEGORY_1,
collect_list(a.group_map['DA Decile']) as DA_DECILE,
collect_list(a.group_map['Dachmarke']) as DACHMARKE,
collect_list(a.group_map['Decile']) as DECILE,
collect_list(a.group_map['Degree Of Freedom']) as DEGREE_OF_FREEDOM,
collect_list(a.group_map['Dettol']) as DETTOL,
collect_list(a.group_map['Dettol BP']) as DETTOL_BP,
collect_list(a.group_map['Digestive Health']) as DIGESTIVE_HEALTH,
collect_list(a.group_map['EHR']) as EHR,
collect_list(a.group_map['ETH Classification']) as ETH_CLASSIFICATION,
collect_list(a.group_map['Einkaufsgemeinschaft']) as EINKAUFSGEMEINSCHAFT,
collect_list(a.group_map['Einkaufskoop']) as EINKAUFSKOOP,
collect_list(a.group_map['Elektr Sichwahl']) as ELEKTR_SICHWAHL,
collect_list(a.group_map['Encuestas']) as ENCUESTAS,
collect_list(a.group_map['Filialisierung']) as FILIALISIERUNG,
collect_list(a.group_map['Filialverbung']) as FILIALVERBUNG,
collect_list(a.group_map['Floor display possible']) as FLOOR_DISPLAY_POSSIBLE,
collect_list(a.group_map['Frecuencia']) as FRECUENCIA,
collect_list(a.group_map['GH-Erlaubnis']) as GH_ERLAUBNIS,
collect_list(a.group_map['GH-Kooperation']) as GH_KOOPERATION,
collect_list(a.group_map['GO BIG']) as GO_BIG,
collect_list(a.group_map['Generic Cough/Cold']) as GENERIC_COUGH_COLD,
collect_list(a.group_map['Gold']) as GOLD,
collect_list(a.group_map['Grosshandel']) as GROSSHANDEL,
collect_list(a.group_map['HH Decile']) as HH_DECILE,
collect_list(a.group_map['HV Display']) as HV_DISPLAY,
collect_list(a.group_map['Ha recomendado GAVISCON']) as HA_RECOMENDADO_GAVISCON,
collect_list(a.group_map['Hauptlieferant GH']) as HAUPTLIEFERANT_GH,
collect_list(a.group_map['Heart Health']) as HEART_HEALTH,
collect_list(a.group_map['High Value HCP']) as HIGH_VALUE_HCP,
collect_list(a.group_map['Hygiene & Home']) as HYGIENE___HOME,
collect_list(a.group_map['INDY']) as INDY,
collect_list(a.group_map['Ilosc farmaceutow i technikow w aptece']) as ILOSC_FARMACEUTOW_I_TECHNIKOW_W_APTECE,
collect_list(a.group_map['Ilosc okienek']) as ILOSC_OKIENEK,
collect_list(a.group_map['Industry Pressure Profile(IPP)']) as INDUSTRY_PRESSURE_PROFILE_IPP_,
collect_list(a.group_map['Inhaber (L3)']) as INHABER__L3_,
collect_list(a.group_map['Institution (L1)']) as INSTITUTION__L1_,
collect_list(a.group_map['Institutionsmerkmal']) as INSTITUTIONSMERKMAL,
collect_list(a.group_map['JV-Bonus']) as JV_BONUS,
collect_list(a.group_map['Jahresvereinb']) as JAHRESVEREINB,
collect_list(a.group_map['Jahresvereinb 2016']) as JAHRESVEREINB_2016,
collect_list(a.group_map['KKH-Versorgung']) as KKH_VERSORGUNG,
collect_list(a.group_map['Kassenbons je Tag']) as KASSENBONS_JE_TAG,
collect_list(a.group_map['Klassifizierung']) as KLASSIFIZIERUNG,
collect_list(a.group_map['Klassifizierung ADM']) as KLASSIFIZIERUNG_ADM,
collect_list(a.group_map['Kontakt']) as KONTAKT,
collect_list(a.group_map['Kooperation (L2)']) as KOOPERATION__L2_,
collect_list(a.group_map['Kundenkarte']) as KUNDENKARTE,
collect_list(a.group_map['LandscapeName']) as LANDSCAPENAME,
collect_list(a.group_map['Lider de Opinion Nacional']) as LIDER_DE_OPINION_NACIONAL,
collect_list(a.group_map['Lider de Opinion en su institucion']) as LIDER_DE_OPINION_EN_SU_INSTITUCION,
collect_list(a.group_map['Lugar de trabajo']) as LUGAR_DE_TRABAJO,
collect_list(a.group_map['Marketingkoop']) as MARKETINGKOOP,
collect_list(a.group_map['Metodo de cobertura']) as METODO_DE_COBERTURA,
collect_list(a.group_map['N pacientes diarios']) as N_PACIENTES_DIARIOS,
collect_list(a.group_map['Non-RX']) as NON_RX,
collect_list(a.group_map['Number of Employee']) as NUMBER_OF_EMPLOYEE,
collect_list(a.group_map['Nuromol LP']) as NUROMOL_LP,
collect_list(a.group_map['Order Allowed']) as ORDER_ALLOWED,
collect_list(a.group_map['Other Specialization']) as OTHER_SPECIALIZATION,
collect_list(a.group_map['Overall Rating']) as OVERALL_RATING,
collect_list(a.group_map['Overall Rating (RB Sales)']) as OVERALL_RATING__RB_SALES_,
collect_list(a.group_map['PCP TARGET']) as PCP_TARGET,
collect_list(a.group_map['PEDS']) as PEDS,
collect_list(a.group_map['Partner Type']) as PARTNER_TYPE,
collect_list(a.group_map['Permanent Display']) as PERMANENT_DISPLAY,
collect_list(a.group_map['Pilot UCC']) as PILOT_UCC,
collect_list(a.group_map['Pilot UCC Name']) as PILOT_UCC_NAME,
collect_list(a.group_map['Plan anual 2016']) as PLAN_ANUAL_2016,
collect_list(a.group_map['Platinum']) as PLATINUM,
collect_list(a.group_map['Positionierung']) as POSITIONIERUNG,
collect_list(a.group_map['Potencjał']) as POTENCJAL,
collect_list(a.group_map['Potencjał IMS']) as POTENCJAL_IMS,
collect_list(a.group_map['Potencjał klienta']) as POTENCJAL_KLIENTA,
collect_list(a.group_map['Potential']) as POTENTIAL,
collect_list(a.group_map['Prescriber Blitz']) as PRESCRIBER_BLITZ,
collect_list(a.group_map['ProV SB/Generic Decile']) as PROV_SB_GENERIC_DECILE,
collect_list(a.group_map['ProVoice CC Decile']) as PROVOICE_CC_DECILE,
collect_list(a.group_map['Profesor Universitario']) as PROFESOR_UNIVERSITARIO,
collect_list(a.group_map['RB-ApothekenPanel']) as RB_APOTHEKENPANEL,
collect_list(a.group_map['RB-Umsatz']) as RB_UMSATZ,
collect_list(a.group_map['RX']) as RX,
collect_list(a.group_map['RX TARGET']) as RX_TARGET,
collect_list(a.group_map['Rango de pacientes/dia']) as RANGO_DE_PACIENTES_DIA,
collect_list(a.group_map['Recomendacion de productos financiados']) as RECOMENDACION_DE_PRODUCTOS_FINANCIADOS,
collect_list(a.group_map['Recomienda Cosmeticos']) as RECOMIENDA_COSMETICOS,
collect_list(a.group_map['Recomienda complementos - vitaminas']) as RECOMIENDA_COMPLEMENTOS_VITAMINAS,
collect_list(a.group_map['Reg Einkaufskoop']) as REG_EINKAUFSKOOP,
collect_list(a.group_map['Regal-Display']) as REGAL_DISPLAY,
collect_list(a.group_map['Region / Team']) as REGION_TEAM,
collect_list(a.group_map['Rodzaj klienta']) as RODZAJ_KLIENTA,
collect_list(a.group_map['Rodzaj kontraktu']) as RODZAJ_KONTRAKTU,
collect_list(a.group_map['SEPA']) as SEPA,
collect_list(a.group_map['SPECIALIST']) as SPECIALIST,
collect_list(a.group_map['Schaufenster fur Werbung']) as SCHAUFENSTER_FUR_WERBUNG,
collect_list(a.group_map['Schaufensterdekoration']) as SCHAUFENSTERDEKORATION,
collect_list(a.group_map['Scholl']) as SCHOLL,
collect_list(a.group_map['Scholl 3 Sided Stand']) as SCHOLL_3_SIDED_STAND,
collect_list(a.group_map['Scholl Kompetenz-Center']) as SCHOLL_KOMPETENZ_CENTER,
collect_list(a.group_map['Segmentacion medico']) as SEGMENTACION_MEDICO,
collect_list(a.group_map['Shelf-Display Possible']) as SHELF_DISPLAY_POSSIBLE,
collect_list(a.group_map['Siec']) as SIEC,
collect_list(a.group_map['Sonstige Spezialisierung']) as SONSTIGE_SPEZIALISIERUNG,
collect_list(a.group_map['Spezialisierung der Apotheke:']) as SPEZIALISIERUNG_DER_APOTHEKE,
collect_list(a.group_map['Standort der Apotheke']) as STANDORT_DER_APOTHEKE,
collect_list(a.group_map['Stellung HV-Displays']) as STELLUNG_HV_DISPLAYS,
collect_list(a.group_map['TM odpowiedzialny za siec']) as TM_ODPOWIEDZIALNY_ZA_SIEC,
collect_list(a.group_map['Target']) as TARGET,
collect_list(a.group_map['Targeted']) as TARGETED,
collect_list(a.group_map['Targeting Project Test']) as TARGETING_PROJECT_TEST,
collect_list(a.group_map['Telesales Target']) as TELESALES_TARGET,
collect_list(a.group_map['Terytorium']) as TERYTORIUM,
collect_list(a.group_map['Tipo de Establecimiento']) as TIPO_DE_ESTABLECIMIENTO,
collect_list(a.group_map['Trade Type']) as TRADE_TYPE_1,
collect_list(a.group_map['UCC']) as UCC,
collect_list(a.group_map['UCC Pilot 2']) as UCC_PILOT_2,
collect_list(a.group_map['Upper Respiratory']) as UPPER_RESPIRATORY,
collect_list(a.group_map['Versandshop']) as VERSANDSHOP,
collect_list(a.group_map['Vertretung']) as VERTRETUNG,
collect_list(a.group_map['Vertriebszentrum']) as VERTRIEBSZENTRUM,
collect_list(a.group_map['Vision Pharmacy Target']) as VISION_PHARMACY_TARGET,
collect_list(a.group_map['Warenbezug']) as WARENBEZUG,
collect_list(a.group_map['Wholesaler']) as WHOLESALER,
collect_list(a.group_map['Window Decoration Possible']) as WINDOW_DECORATION_POSSIBLE,
collect_list(a.group_map['Winter Promo']) as WINTER_PROMO,
collect_list(a.group_map['Winterbevorratung']) as WINTERBEVORRATUNG,
collect_list(a.group_map['categoria']) as CATEGORIA,
collect_list(a.group_map['Аптечная карта']) as PHARMACY_CARD,
collect_list(a.group_map['Время работы']) as WORKING_HOURS,
collect_list(a.group_map['Госпитальный ассортимент']) as HOSPITAL_RANGE,
collect_list(a.group_map['Группа  продуктов Расч']) as ESTIMATED_GROUP_PRODUCTS,
collect_list(a.group_map['Договор поставки MMP']) as SUPPLY_CONTRACT_MMP,
collect_list(a.group_map['Договора с конкурентами']) as AGREEMENTS_WITH_COMPETITORS,
collect_list(a.group_map['Закрытие договора']) as CLOSING_THE_CONTRACT,
collect_list(a.group_map['Закрытие маркет договора']) as CLOSING_MARKET_AGREEMENT,
collect_list(a.group_map['Категория']) as CATEGORY,
collect_list(a.group_map['Кол-во рекомендаций']) as NUMBER_OF_RECOMMENDATIONS,
collect_list(a.group_map['Количество касс']) as NUMBER_OF_OFFICES,
collect_list(a.group_map['Лубриканты']) as LUBRICANTS,
collect_list(a.group_map['Маркетинговый договор ММР']) as MARKETING_AGREEMENT_MMP,
collect_list(a.group_map['Пластыри']) as PLASTERS,
collect_list(a.group_map['Презервативы']) as CONDOMS,
collect_list(a.group_map['Процедура заказа']) as ORDERING_PROCEDURE,
collect_list(a.group_map['Прошлая категория']) as PREVIOUS_CATEGORY,
collect_list(a.group_map['Сетевая и независимая']) as NETWORK_AND_INDEPENDENT,
collect_list(a.group_map['Сетевая или независимая']) as NETWORK_OR_INDEPENDENT,
collect_list(a.group_map['Сеть NKA']) as NKA_CHAIN,
collect_list(a.group_map['Специальность RB']) as SPECIALITY_RB,
collect_list(a.group_map['Стандартный Договор']) as STANDARD_CONTRACT,
collect_list(a.group_map['Текущая категория']) as CURRENT_CATEGORY_2,
collect_list(a.group_map['Тесты']) as TESTS,
collect_list(a.group_map['Тип выплат Sell-In']) as PAYMENT_TYPE_SELL_IN,
collect_list(a.group_map['Тип выплаты PDP']) as PAYMENT_TYPE_PDP,
collect_list(a.group_map['Тип выплаты договора поставки']) as PAYMENT_TYPE_DELIVERY_AGREEMENT,
collect_list(a.group_map['Тип выплаты маркет договора']) as PAYMENT__TYPE_MARKETING_AGREEMENTS,
collect_list(a.group_map['Тип прикассовой зоны']) as TYPE_OF_CHECKOUT_AREA,
collect_list(a.group_map['Участие в PDP']) as PARTICIPATION_IN_THE_PDP,
collect_list(a.group_map['Участие в Sell-In']) as PARTICIPATION_IN_THE_SELL_IN,
collect_list(a.group_map['Форма торговли']) as TRADE_TYPE_RU,
collect_list(a.group_map['целевой?']) as INTARGET,
collect_list(a.group_map['Сеть']) as NETWK,
collect_list(a.group_map['Сетевая и независимая']) as CHNINDP_NEW,
collect_list(a.group_map['Размер торгового зала']) as SIZE_AREA,
collect_list(a.group_map['Родительская сеть']) as PAR_NTW 

    from ( select
            customer_id, 
            coalesce(tenant_id,left(right(SourceFile,33),6)) tenant_id,
        map(
		    (case when code_type = 'Degree of Freedom' then 'Degree Of Freedom'
			     when code_type = 'Degree of freedom' then 'Degree Of Freedom' 
			     when code_type = 'Trade type' then 'Trade Type' 
			     when code_type = 'Vision Pharmacy target' then 'Vision Pharmacy Target' 
				 else code_type
		     end), 
			concat_ws('', code, ' (', description, ')')
		) as group_map 
        from dedup_rating_dim

    ) a group by a.customer_id, a.tenant_id) b

;

CREATE OR REPLACE TEMPORARY VIEW IMSHC_RATING_DIM AS
Select  
CONCAT_WS('_','HC_OTLT',TENANT_ID, CUSTOMER_ID) as CUSTOMER_ID
, tenant_id
,`N_480`     --480
,`ABDECKUNG`     --Abdeckung
,`ADULT_COUGH_COLD`     --Adult Cough/Cold
,`ANZAHL_FREIWAHL_REGALE`     --Anzahl Freiwahl-Regale
,`ANZAHL_GONDELN`     --Anzahl Gondeln
,`ANZAHL_KASSENPLATZE`     --Anzahl Kassenplatze
,`ANZAHL_MITARBEITER`     --Anzahl Mitarbeiter
,`ANZAHL_SICHTWAHL_REGALE`     --Anzahl Sichtwahl-Regale
,`ANZAHL_AN_KASSENPLATZEN`     --Anzahl an Kassenplätzen
,`ANZAHL_AN_MITARBEITERN`     --Anzahl an Mitarbeitern
,`ANZAHL_DER_ARZTEMPFEHLUNGEN_BEI_GVS_DUAL`     --Anzahl der Arztempfehlungen bei GVS Dual
,`APOTHEKEN_TV`     --Apotheken-TV
,`APOTHEKENTYP`     --Apothekentyp
,`APTEKA_INTERNETOWA`     --Apteka internetowa
,`APTEKI_MEDYCZNE`     --Apteki Medyczne
,`ATIENDE_EMBARAZOS`     --Atiende Embarazos
,`AUFTRAGSKONTO`     --Auftragskonto
,`BGA_NUMMER`     --BGA-Nummer
,`BGA_NUMMER2`     --BGA-Nummer2
,`BANNER`     --Banner
,`BEGRUNDUNG`     --Begrundung
,`BETREUER_HIERARCHIEEBENE`     --Betreuer-Hierarchieebene
,`BLISTERHAKEN`     --Blisterhaken
,`BODEN_DISPLAY`     --Boden-Display
,`BRONZE`     --Bronze
,`CC_DECILE`     --CC Decile
,`CALL_CHANNEL`     --Call Channel
,`CALL_PRESSURE_PROFILE_CPP_`     --Call Pressure Profile(CPP)
,`CATEGORIA_PRIORIDAD_SINDICADA`     --Categoria/Prioridad sindicada
,`CHANNEL`     --Channel
,`CLASIFICACION`     --Clasificacion
,`CLASSIFICATION`     --Classification
,`COUNTER_DISPLAY_POSSIBLE`     --Counter display possible
,`COVERAGE_MEHTOD`     --Coverage Mehtod
,`COVERAGE_METHOD`     --Coverage Method
,`CURRENT_ACTIVE_TARGET`     --Current Active Target
,`CURRENT_CATEGORY_1`     --Current Category
,`DA_DECILE`     --DA Decile
,`DACHMARKE`     --Dachmarke
,`DECILE`     --Decile
,`DEGREE_OF_FREEDOM`     --Degree Of Freedom
,`DETTOL`     --Dettol
,`DETTOL_BP`     --Dettol BP
,`DIGESTIVE_HEALTH`     --Digestive Health
,`EHR`     --EHR
,`ETH_CLASSIFICATION`     --ETH Classification
,`EINKAUFSGEMEINSCHAFT`     --Einkaufsgemeinschaft
,`EINKAUFSKOOP`     --Einkaufskoop
,`ELEKTR_SICHWAHL`     --Elektr Sichwahl
,`ENCUESTAS`     --Encuestas
,`FILIALISIERUNG`     --Filialisierung
,`FILIALVERBUNG`     --Filialverbung
,`FLOOR_DISPLAY_POSSIBLE`     --Floor display possible
,`FRECUENCIA`     --Frecuencia
,`GH_ERLAUBNIS`     --GH-Erlaubnis
,`GH_KOOPERATION`     --GH-Kooperation
,`GO_BIG`     --GO BIG
,`GENERIC_COUGH_COLD`     --Generic Cough/Cold
,`GOLD`     --Gold
,`GROSSHANDEL`     --Grosshandel
,`HH_DECILE`     --HH Decile
,`HV_DISPLAY`     --HV Display
,`HA_RECOMENDADO_GAVISCON`     --Ha recomendado GAVISCON
,`HAUPTLIEFERANT_GH`     --Hauptlieferant GH
,`HEART_HEALTH`     --Heart Health
,`HIGH_VALUE_HCP`     --High Value HCP
,`HYGIENE___HOME`     --Hygiene & Home
,`INDY`     --INDY
,`ILOSC_FARMACEUTOW_I_TECHNIKOW_W_APTECE`     --Ilosc farmaceutow i technikow w aptece
,`ILOSC_OKIENEK`     --Ilosc okienek
,`INDUSTRY_PRESSURE_PROFILE_IPP_`     --Industry Pressure Profile(IPP)
,`INHABER__L3_`     --Inhaber (L3)
,`INSTITUTION__L1_`     --Institution (L1)
,`INSTITUTIONSMERKMAL`     --Institutionsmerkmal
,`JV_BONUS`     --JV-Bonus
,`JAHRESVEREINB`     --Jahresvereinb
,`JAHRESVEREINB_2016`     --Jahresvereinb 2016
,`KKH_VERSORGUNG`     --KKH-Versorgung
,`KASSENBONS_JE_TAG`     --Kassenbons je Tag
,`KLASSIFIZIERUNG`     --Klassifizierung
,`KLASSIFIZIERUNG_ADM`     --Klassifizierung ADM
,`KONTAKT`     --Kontakt
,`KOOPERATION__L2_`     --Kooperation (L2)
,`KUNDENKARTE`     --Kundenkarte
,`LANDSCAPENAME`     --LandscapeName
,`LIDER_DE_OPINION_NACIONAL`     --Lider de Opinion Nacional
,`LIDER_DE_OPINION_EN_SU_INSTITUCION`     --Lider de Opinion en su institucion
,`LUGAR_DE_TRABAJO`     --Lugar de trabajo
,`MARKETINGKOOP`     --Marketingkoop
,`METODO_DE_COBERTURA`     --Metodo de cobertura
,`N_PACIENTES_DIARIOS`     --N pacientes diarios
,`NON_RX`     --Non-RX
,`NUMBER_OF_EMPLOYEE`     --Number of Employee
,`NUROMOL_LP`     --Nuromol LP
,`ORDER_ALLOWED`     --Order Allowed
,`OTHER_SPECIALIZATION`     --Other Specialization
,`OVERALL_RATING`     --Overall Rating
,`OVERALL_RATING__RB_SALES_`     --Overall Rating (RB Sales)
,`PCP_TARGET`     --PCP TARGET
,`PEDS`     --PEDS
,`PARTNER_TYPE`     --Partner Type
,`PERMANENT_DISPLAY`     --Permanent Display
,`PILOT_UCC`     --Pilot UCC
,`PILOT_UCC_NAME`     --Pilot UCC Name
,`PLAN_ANUAL_2016`     --Plan anual 2016
,`PLATINUM`     --Platinum
,`POSITIONIERUNG`     --Positionierung
,`POTENCJAL`     --Potencjał
,`POTENCJAL_IMS`     --Potencjał IMS
,`POTENCJAL_KLIENTA`     --Potencjał klienta
,`POTENTIAL`     --Potential
,`PRESCRIBER_BLITZ`     --Prescriber Blitz
,`PROV_SB_GENERIC_DECILE`     --ProV SB/Generic Decile
,`PROVOICE_CC_DECILE`     --ProVoice CC Decile
,`PROFESOR_UNIVERSITARIO`     --Profesor Universitario
,`RB_APOTHEKENPANEL`     --RB-ApothekenPanel
,`RB_UMSATZ`     --RB-Umsatz
,`RX`     --RX
,`RX_TARGET`     --RX TARGET
,`RANGO_DE_PACIENTES_DIA`     --Rango de pacientes/dia
,`RECOMENDACION_DE_PRODUCTOS_FINANCIADOS`     --Recomendacion de productos financiados
,`RECOMIENDA_COSMETICOS`     --Recomienda Cosmeticos
,`RECOMIENDA_COMPLEMENTOS_VITAMINAS`     --Recomienda complementos - vitaminas
,`REG_EINKAUFSKOOP`     --Reg Einkaufskoop
,`REGAL_DISPLAY`     --Regal-Display
,`REGION_TEAM`     --Region / Team
,`RODZAJ_KLIENTA`     --Rodzaj klienta
,`RODZAJ_KONTRAKTU`     --Rodzaj kontraktu
,`SEPA`     --SEPA
,`SPECIALIST`     --SPECIALIST
,`SCHAUFENSTER_FUR_WERBUNG`     --Schaufenster fur Werbung
,`SCHAUFENSTERDEKORATION`     --Schaufensterdekoration
,`SCHOLL`     --Scholl
,`SCHOLL_3_SIDED_STAND`     --Scholl 3 Sided Stand
,`SCHOLL_KOMPETENZ_CENTER`     --Scholl Kompetenz-Center
,`SEGMENTACION_MEDICO`     --Segmentacion medico
,`SHELF_DISPLAY_POSSIBLE`     --Shelf-Display Possible
,`SIEC`     --Siec
,`SONSTIGE_SPEZIALISIERUNG`     --Sonstige Spezialisierung
,`SPEZIALISIERUNG_DER_APOTHEKE`     --Spezialisierung der Apotheke:
,`STANDORT_DER_APOTHEKE`     --Standort der Apotheke
,`STELLUNG_HV_DISPLAYS`     --Stellung HV-Displays
,`TM_ODPOWIEDZIALNY_ZA_SIEC`     --TM odpowiedzialny za siec
,`TARGET`     --Target
,`TARGETED`     --Targeted
,`TARGETING_PROJECT_TEST`     --Targeting Project Test
,`TELESALES_TARGET`     --Telesales Target
,`TERYTORIUM`     --Terytorium
,`TIPO_DE_ESTABLECIMIENTO`     --Tipo de Establecimiento
,`TRADE_TYPE_1`     --Trade Type
,`UCC`     --UCC
,`UCC_PILOT_2`     --UCC Pilot 2
,`UPPER_RESPIRATORY`     --Upper Respiratory
,`VERSANDSHOP`     --Versandshop
,`VERTRETUNG`     --Vertretung
,`VERTRIEBSZENTRUM`     --Vertriebszentrum
,`VISION_PHARMACY_TARGET`     --Vision Pharmacy Target
,`WARENBEZUG`     --Warenbezug
,`WHOLESALER`     --Wholesaler
,`WINDOW_DECORATION_POSSIBLE`     --Window Decoration Possible
,`WINTER_PROMO`     --Winter Promo
,`WINTERBEVORRATUNG`     --Winterbevorratung
,`CATEGORIA`     --categoria
,`PHARMACY_CARD`     --Аптечная карта
,`WORKING_HOURS`     --Время работы
,`HOSPITAL_RANGE`     --Госпитальный ассортимент
,`ESTIMATED_GROUP_PRODUCTS`     --Группа  продуктов Расч
,`SUPPLY_CONTRACT_MMP`     --Договор поставки MMP
,`AGREEMENTS_WITH_COMPETITORS`     --Договора с конкурентами
,`CLOSING_THE_CONTRACT`     --Закрытие договора
,`CLOSING_MARKET_AGREEMENT`     --Закрытие маркет договора
,`CATEGORY`     --Категория
,`NUMBER_OF_RECOMMENDATIONS`     --Кол-во рекомендаций
,`NUMBER_OF_OFFICES`     --Количество касс
,`LUBRICANTS`     --Лубриканты
,`MARKETING_AGREEMENT_MMP`     --Маркетинговый договор ММР
,`PLASTERS`     --Пластыри
,`CONDOMS`     --Презервативы
,`ORDERING_PROCEDURE`     --Процедура заказа
,`PREVIOUS_CATEGORY`     --Прошлая категория
,`NETWORK_AND_INDEPENDENT`     --Сетевая и независимая
,`NETWORK_OR_INDEPENDENT`     --Сетевая или независимая
,`NKA_CHAIN`     --Сеть NKA
,`SPECIALITY_RB`     --Специальность RB
,`STANDARD_CONTRACT`     --Стандартный Договор
,`CURRENT_CATEGORY_2`     --Текущая категория
,`TESTS`     --Тесты
,`PAYMENT_TYPE_SELL_IN`     --Тип выплат Sell-In
,`PAYMENT_TYPE_PDP`     --Тип выплаты PDP
,`PAYMENT_TYPE_DELIVERY_AGREEMENT`     --Тип выплаты договора поставки
,`PAYMENT__TYPE_MARKETING_AGREEMENTS`     --Тип выплаты маркет договора
,`TYPE_OF_CHECKOUT_AREA`     --Тип прикассовой зоны
,`PARTICIPATION_IN_THE_PDP`     --Участие в PDP
,`PARTICIPATION_IN_THE_SELL_IN`     --Участие в Sell-In
,`TRADE_TYPE_RU`     --Форма торговли
,`INTARGET`     --целевой?
,`NETWK`     --Сеть
,`CHNINDP_NEW`     --Сетевая и независимая
,`SIZE_AREA`     --Размер торгового зала
,`PAR_NTW`     --Родительская сеть




,cast(tenant_id as int) as tenant_key


from stg_dim_imshc_customer_rating