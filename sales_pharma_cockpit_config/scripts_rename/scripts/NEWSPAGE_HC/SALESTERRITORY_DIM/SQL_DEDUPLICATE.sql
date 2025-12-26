CREATE OR REPLACE TEMP VIEW dedup_salesterritory_dim AS
SELECT * FROM(
      SELECT
			CompanyCode
			, TreeId
			, NodeId
			, LevelNo
			, PnodeId
			, NodeDesc
			, SalesOfficeCd
			, CreateDate
			, POSCode
            , date_id_calc AS date_id
            , Source_Filename
            , row_number() OVER (partition by nodeid, date_id_calc order by source_filename desc) rn
      FROM (SELECT *, SUBSTRING(Source_Filename, INSTR(Source_Filename, 'date_id=') + 8, 8) AS date_id_calc FROM LAND_RB02_GEOTREE)
) q
WHERE rn = 1;