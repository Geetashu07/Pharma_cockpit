# Databricks notebook source
# MAGIC %md
# MAGIC # Imports

# COMMAND ----------

import concurrent.futures
import os
import re
import time

from datetime import datetime

from pharma import (
    Datasource,
    DataSubDomain,
    Layer,
)
from pharma.config.lakehouse import LakehouseConfig
from pharma.logging import Logger

# COMMAND ----------

# MAGIC %md
# MAGIC # Widgets

# COMMAND ----------

dbutils.widgets.dropdown(
    "datasource",
    Datasource.NEWSPAGE_PH.value,
    [Datasource.NEWSPAGE_PH.value, Datasource.NEWSPAGE_HC.value],
)
dbutils.widgets.text("countries", "")
dbutils.widgets.text("entities", "")

datasource = dbutils.widgets.get("datasource")
countries = dbutils.widgets.get("countries")
entities = dbutils.widgets.get("entities")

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

datasource_config = LakehouseConfig(
    id=Datasource[datasource.upper()],
    data_sub_domain=DataSubDomain.PHARMA,
)

base_path = datasource_config.catalog.get_volume_path(
    datasource_config.get_uc_schema(Layer.RAW)
)

staging_path = f"{base_path}/_staging"
raw_path = base_path

countries = [country.strip() for country in countries.split(",")]
entities = (
    [e.strip() for e in entities.split(",") if e.strip()]
    if entities and entities != "all"
    else None
)

logger.info(
    f"Moving {datasource} raw files from \n`{staging_path}` to \n`{raw_path}`\n"
    f"for countries - {countries} "
    f"{f'and entities - {entities}' if entities else ''}"
)

# COMMAND ----------

# MAGIC %md
# MAGIC # Functions

# COMMAND ----------

def extract_date_from_filename(filename):
    digits = re.findall(r"[0-9]{8}", filename)
    if digits:
        return digits[0]
    logger.info(f"[WARN] No date found so skipping file: {filename}")
    return None


def process_single_file(file_info, staging_path, raw_path, datasource, country):
    """
    file_info: dbutils.fs.ls() file object (has .path and .name)
    returns: (True/False, message)
    """
    try:
        file_path = file_info.path
        filename = file_info.name

        # Extract table
        m = re.search(r"RB0._[A-Z_]+", filename)
        if not m:
            return False, f"Skipping (table not recognized): {filename}"

        table = m.group(0)[:-1]  # remove trailing underscore

        # Extract date and month
        date = extract_date_from_filename(filename)
        if date is None:
            return False, f"Skipping (date not found): {filename}"

        month = date[:6]

        # Build tenant_id
        tenant_id = f"Newspage_{datasource.split('_')[-1].upper()}_{country}"

        # Build target path
        target_dir = (
            f"{raw_path}/{table}/tenant_id={tenant_id}/month_id={month}/date_id={date}"
        )
        target_path = f"{target_dir}/{filename}"

        # Ensure the target dir exists (mkdirs is idempotent)
        dbutils.fs.mkdirs(target_dir)

        # Move the file
        dbutils.fs.mv(file_path, target_path)

        return True, f"Moved: {filename}"

    except Exception as e:
        return False, f"Error processing {file_info.path}: {str(e)}"


def parallel_move_files(
    countries,
    staging_path,
    raw_path,
    datasource,
    max_workers=None,
    retry_count=2,
):
    """
    entities: None or list. If provided and non-empty, only files whose extracted table is present
              in entities (case-insensitive) will be moved. Others are skipped with no retries.
    """
    if max_workers is None:
        driver_cores = os.cpu_count() or 8
        max_workers = driver_cores * 2
        logger.info(f"Auto-detected driver cores: {driver_cores}")
        logger.info(f"Setting max_workers={max_workers}")
    else:
        logger.info(f"Using user-provided max_workers={max_workers}")

    # normalize entities to uppercase set for fast membership checks
    if entities:
        entities_set = {e.upper() for e in entities}
    else:
        entities_set = None

    all_futures = []
    results = []

    start_time = time.time()
    logger.info(
        f"Starting parallel move: max_workers={max_workers}"
    )

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        for country in countries:
            logger.info(f"\nQueueing work for COUNTRY: {country}")
            country_staging_folder = f"{staging_path}/{country}"
            logger.info(f"Looking in staging folder: {country_staging_folder}")

            # Listing files
            try:
                items = dbutils.fs.ls(country_staging_folder)
            except Exception as e:
                logger.info(f"No folder found for {country} or error listing: {e}")
                continue

            # Filter only files
            files = [f for f in items if f.isFile()]
            logger.info(f"Files found for {country}: {len(files)}")
            if len(files) == 0:
                continue

            # Submit tasks for each file (but first do entity filtering here to avoid retries for skips)
            for f in files:
                filename = f.name

                # Extract table here (driver thread)
                m = re.search(r"RB0._[A-Z_]+", filename)
                if not m:
                    # Immediately record skip (no retries)
                    results.append(
                        (False, f"Skipping (table not recognized): {filename}", country)
                    )
                    logger.info(f"[{country}] Skipping (table not recognized): {filename}")
                    continue

                table = m.group(0)[:-1]  # remove trailing underscore

                # If entities provided, check membership (case-insensitive)
                if entities_set:
                    if table.upper() not in entities_set:
                        # immediate skip, no task submission and no retries
                        results.append(
                            (
                                False,
                                f"Skipping (table not in entities filter): {table}",
                                country,
                            )
                        )
                        logger.info(
                            f"[{country}] Skipping (not in entities): {filename} -> {table}"
                        )
                        continue

                # If passed filters, submit task to move file. We pass original file obj and country
                def task_wrapper(file_info=f, c=country):
                    attempt = 0
                    while attempt <= retry_count:
                        ok, msg = process_single_file(
                            file_info, staging_path, raw_path, datasource, c
                        )
                        if ok:
                            return (True, msg)
                        else:
                            # Only retry for non-skip errors (i.e., transient move errors).
                            # treat messages starting with "Skipping" as non-transient and do not retry.
                            if str(msg).startswith("Skipping"):
                                return (False, msg)
                            attempt += 1
                            if attempt <= retry_count:
                                time.sleep(1 * attempt)  # backoff
                                logger.info(
                                    f"Retry {attempt}/{retry_count} for {file_info.name}: {msg}"
                                )
                            else:
                                return (False, msg)

                future = executor.submit(task_wrapper)
                all_futures.append((future, country))

        # Collect results as they complete
        for future, country in all_futures:
            try:
                ok, msg = future.result()
                results.append((ok, msg, country))
                if ok:
                    logger.info(f"[{country}] {msg}")
                else:
                    logger.info(f"[{country}] FAILED: {msg}")
            except Exception as e:
                logger.info(f"Unexpected error in future for {country}: {e}")
                results.append((False, str(e), country))

    # Cleanup staging folder (delete everything inside at once)
    logger.info("\nStarting cleanup of entire staging folder...")

    try:
        dbutils.fs.rm(staging_path, True)  # recursive remove
        logger.info(f"Deleted staging folder recursively: {staging_path}")

        # Optional: recreate it empty
        dbutils.fs.mkdirs(staging_path)
        logger.info(f"Recreated empty staging folder: {staging_path}")

    except Exception as e:
        logger.info(f"Error cleaning staging folder {staging_path}: {e}")

    end_time = time.time()
    logger.info(
        f"\nCompleted parallel move in {end_time - start_time:.1f}s. Total files attempted: {len(results)}"
    )
    return results

# COMMAND ----------

# MAGIC %md
# MAGIC # Copy

# COMMAND ----------

results = parallel_move_files(
    countries,
    staging_path,
    raw_path,
    datasource,
    max_workers=None,
    retry_count=2,
)
