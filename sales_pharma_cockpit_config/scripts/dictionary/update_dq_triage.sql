CREATE OR REPLACE TEMP VIEW triage_stage AS
SELECT `schema`, `table`, `column`, `testName`, `isDeleted`
FROM DQ.nulltest
UNION
SELECT `schema`, `table`, `column`, `testName`, `isDeleted`
FROM DQ.lengthTest
UNION
SELECT `schema`, `table`, `column`, `testName`, `isDeleted`
FROM DQ.inTest
UNION
SELECT `schema`, `table`, `column`, `testName`, `isDeleted`
FROM DQ.keyTest
;
MERGE INTO DQ.triage AS TGT
USING triage_stage AS SRC
ON TGT.testName=SRC.testName
WHEN MATCHED THEN UPDATE SET
TGT.isDeleted=SRC.isDeleted --reactivate deleted tests
WHEN NOT MATCHED THEN
INSERT
(`schema`,
`table`,
`column`,
testName,
isDeleted)
VALUES
(SRC.schema,
SRC.table,
SRC.column,
SRC.testName,
SRC.isDeleted)

;
UPDATE dq.triage
SET isBlock = True, triage='duplicate'
WHERE testName LIKE '%uniqueKeyFail'

;

CREATE OR REPLACE TEMP VIEW deleted_values AS
SELECT t1.*
FROM DQ.triage t1
ANTI JOIN triage_stage t2
ON t1.testName=t2.testName

;
MERGE INTO DQ.triage AS TGT
USING deleted_values AS SRC
ON TGT.testName=SRC.testName
WHEN MATCHED THEN UPDATE SET
isDeleted=True