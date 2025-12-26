create or replace temporary view staging_FACT_IMSHC_VISION as 
select
	   FACT.AuditId,
	   FACT.AuditSrcId,
	   FACT.ScorecardId,
	   FACT.ScorecardSrcId,
	   FACT.ResponseId,
	   FACT.ResponseSrcId,
	   FACT.AuditDate,
	   FACT.AuditDateKey,
	   FACT.CallId,
	   FACT.CallSrcId,
	   FACT.ExecAccountId,
	   FACT.ExecAccountSrcId,
	   call.SalesRepId,
	   call.SalesRepSrcId,
     call.SalesTerritoryId,    
	  --  FACT.SalesTerritoryId,
	   FACT.SalesTerritorySrcId,
	   FACT.CycleId,
	   FACT.CycleSrcId,
	   FACT.Source,
	   FACT.SourceFile,
	   FACT.IsDeleted,
	   FACT.CreatedDate,
	   FACT.LastModifiedDate,
	   FACT.ETLDate,
	   FACT.VisionScore,
	   FACT.VisionWeight,
	   FACT.VisionRepCheck,	
	   FACT.MSLInStock,
       null as IsVisionStoreKPI,
	   null as IsMSLKPI,	
	   null as CriteriaAudited,
	   null as CriteriaAchieved,
       ACC.Country,
	   DIM_RESPONSE.QuestionSequence,
	   DIM_RESPONSE.Question,
	   DIM_RESPONSE.Question as QuestionId,
	   DIM_RESPONSE.Question as QuestionSrcId,
	   DIM_RESPONSE.QuestionClass,
	   DIM_RESPONSE.VisionCategory,
	   DIM_RESPONSE.VisionCategorySort,
	   DIM_RESPONSE.VisionType,
	   DIM_RESPONSE.VisionTypeSort,
	   DIM_RESPONSE.Response,
	   DIM_RESPONSE.ResponseWeight,
	   concat_ws('_','Cegedim',ACC.Country,DIM_RESPONSE.ExecProductSrcId) as ExecProductId,
	   DIM_RESPONSE.ExecProductSrcId,
	   DIM_SURVEY.ScorecardName,
	   DIM_SURVEY.ScorecardStartDate,
	   DIM_SURVEY.ScorecardEndDate,
	   DIM_SURVEY.ScorecardType,
	   DIM_SURVEY.ScorecardStatus,
     null as DQ,
     null as DQR
    from staging_FACT_IMSHC_VISION_x FACT 
    inner join staging_DIM_IMSHC_SURVEY DIM_SURVEY ON FACT.ScorecardSrcId = DIM_SURVEY.ScorecardSrcId
    inner join staging_DIM_IMSHC_VISION_SURVEY_QUESTION DIM_RESPONSE ON FACT.ResponseSrcId = DIM_RESPONSE.ResponseSrcId
    inner join (
    	select ExecAccountId, Country, Source, row_number() over (partition by ExecAccountId order by startdate desc) as rn
    	from $environment.sales_pharma_cockpit_gold.mart_account_2 where source = 'Cegedim 46 File'
    	)  ACC
    on
    	ACC.source = 'Cegedim 46 File' and
    	FACT.ExecAccountId = ACC.ExecAccountId
		and acc.rn=1

    left join (
    	select Source,Country,CallSrcId,SalesRepId,SalesRepSrcId,SalesTerritoryId from $environment.sales_pharma_cockpit_gold.mart_Call
    	) call
    on  
    	'Cegedim 46 File' = call.Source and
    	acc.Country = call.Country and
    	fact.CallSrcId = call.CallSrcId
	where ACC.Country in $countries