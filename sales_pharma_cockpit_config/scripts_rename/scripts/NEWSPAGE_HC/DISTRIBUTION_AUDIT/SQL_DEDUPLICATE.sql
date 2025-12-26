CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_header_extract AS
SELECT
	CompanyCode,
	TxnKey,
	PartnerCode,
	PartnerName,
	SalesRepCode,
	SalesRepName,
	POSCode,
	POSName,
	UserID,
	TreeID,
	NodeID,
	TxnKey,
	TrxNo,
	TrxStatus,
	TrxDate,
	Rexcode,
	VisitKey,
	VisitCycleCode,
	TimeIn,
	TimeOut,
	Txt1,
	Txt2,
	Txt3,
	Txt4,
	Txt5,
	--Txt6, -- not present in DK,SE,FI countries
	Decimal1,
	Decimal2,
	Decimal3,
	Decimal4,
	'$source' AS Source,
	source_filename AS SourceFile,
	SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id 
FROM LAND_RB02_MERCHHDR;


CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_detail_extract AS
SELECT 
	CompanyCode,
	TxnKey,
	PrdCode,
	DistStatus,
	RsnCd,
	Txt1,
	IsMSL,
	'$source' AS Source,
	source_filename AS SourceFile,
	SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id
FROM LAND_RB02_MERCHDTL;


CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_header_txnkey_deduplicate AS
SELECT *
FROM
	(SELECT
		ROW_NUMBER() OVER(PARTITION BY TxnKey ORDER BY DATE_ID DESC) AS ROWNUM,
		*
	FROM newspage_hc_distributionaudit_header_extract)
WHERE ROWNUM = 1;


CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_header_visitkey_deduplicate AS
SELECT *
FROM
	(SELECT
		ROW_NUMBER() OVER(PARTITION BY VisitKey ORDER BY DATE_ID DESC) AS ROWNUM,
		*
	FROM newspage_hc_distributionaudit_header_extract)
WHERE ROWNUM = 1;


CREATE OR REPLACE
TEMPORARY VIEW newspage_hc_distributionaudit_detail_deduplicate AS
SELECT *
FROM
	(SELECT
		ROW_NUMBER() OVER(PARTITION BY TxnKey, PrdCode ORDER BY DATE_ID DESC) AS ROWNUM,
		*
	FROM newspage_hc_distributionaudit_detail_extract)
WHERE ROWNUM = 1;