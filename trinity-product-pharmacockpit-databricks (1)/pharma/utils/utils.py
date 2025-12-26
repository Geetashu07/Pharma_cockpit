import asyncio
import time
from typing import Dict

import yaml

from pharma.constants import spark


def load_yaml(file_path: str) -> Dict:
    """Load a YAML file from local or distributed storage.

    Args:
        file_path (str): Path to the YAML file.

    Returns:
        Dict: Parsed YAML content as a dictionary.

    Raises:
        ValueError: If the file cannot be loaded or parsed.
    """
    try:
        with open(file_path) as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        try:
            return yaml.safe_load(
                spark.read.text(file_path, wholetext=True).collect()[0].value
            )
        except Exception as e:
            raise ValueError(f"Error loading YAML configuration: {e}")


def retry(
    tries=-1,
    delay=0,
    max_delay=None,
    backoff=1,
    exceptions=Exception,
    log=False,
    optimistic=False,
):
    """Retry Decorator with arguments.

    Args:
        tries (int): The maximum number of attempts. Defaults to -1 (infinite).
        delay (int, optional): Delay between attempts (seconds). Defaults to 0.
        max_delay (int, optional): The maximum value of delay (seconds). Defaults to None (Unlimited).
        backoff (int, optional): Multiplier applied to delay between attempts (seconds). Defaults to 1 (No backoff).
        exceptions (tuple, optional): Types of exceptions to catch. Defaults to Exception (all).
        log (bool, optional): Print debug logs. Defaults to False.
        optimistic (bool, optional): If True retry will not raise an exception at the end of all tries. Defaults to False.

    Returns:
        Callable: The decorated function with retry logic.
    """

    def retry_decorator(func):
        def retry_wrapper(*args, **kwargs):
            nonlocal tries, delay, max_delay, backoff, exceptions, log, optimistic
            while tries:
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    tries -= 1

                    # Reached to maximum tries
                    if not tries:
                        if optimistic:
                            return
                        else:
                            raise

                    # Log the retry logs for the given function
                    if log:
                        print(f"Retrying {func.__name__} in {delay} seconds")

                    # Apply delay between requests
                    time.sleep(delay)

                    # Adjust the next delay according to backoff
                    delay *= backoff

                    # Adjust maximum delay duration
                    if max_delay is not None:
                        delay = min(delay, max_delay)

        return retry_wrapper

    return retry_decorator


def retry_async(
    tries=-1,
    delay=0,
    max_delay=None,
    backoff=1,
    exceptions=Exception,
    log=False,
    optimistic=False,
):
    """Retry Decorator for async functions with arguments.

    Args:
        tries (int): The maximum number of attempts. Defaults to -1 (infinite).
        delay (int, optional): Delay between attempts (seconds). Defaults to 0.
        max_delay (int, optional): The maximum value of delay (seconds). Defaults to None (Unlimited).
        backoff (int, optional): Multiplier applied to delay between attempts (seconds). Defaults to 1 (No backoff).
        exceptions (tuple, optional): Types of exceptions to catch. Defaults to Exception (all).
        log (bool, optional): Print debug logs. Defaults to False.
        optimistic (bool, optional): If True retry will not raise an exception at the end of all tries. Defaults to False.

    Returns:
        Callable: The decorated async function with retry logic.
    """

    def retry_decorator(func):
        async def retry_wrapper(*args, **kwargs):
            nonlocal tries, delay, max_delay, backoff, exceptions, log, optimistic
            while tries:
                try:
                    return await func(*args, **kwargs)
                except exceptions:
                    tries -= 1

                    # Reached to maximum tries
                    if not tries:
                        if optimistic:
                            return
                        else:
                            raise

                    # Log the retry logs for the given function
                    if log:
                        print(f"Retrying {func.__name__} in {delay} seconds")

                    # Apply delay between requests
                    asyncio.sleep(delay)

                    # Adjust the next delay according to backoff
                    delay *= backoff

                    # Adjust maximum delay duration
                    if max_delay is not None:
                        delay = min(delay, max_delay)

        return retry_wrapper

    return retry_decorator


def grant_permissions(securable_object: str, grants: dict) -> None:
    """
    Grants specified permissions on the securable object.

    Args:
        securable_object (str): The name of the table/view in the format 'catalog.schema.view_table'.
        grants (dict): A dictionary specifying permissions to grant on the securable object.

    Example:
        grant_permissions(
            securable_object="my_catalog.my_schema.my_table",
            grants={
                "group1": ["SELECT", "INSERT"],
                "group2": ["SELECT"]
            }
        )
    """
    catalog, schema, view_table = securable_object.split(".")
    group = list(grants.keys())[0]
    object_type = (
        spark.sql(
            f"""SELECT table_type 
                FROM system.information_schema.tables 
                WHERE table_catalog = '{catalog}'
                and table_schema = '{schema}'
                and table_name = '{view_table}'"""
        )
        .collect()[0]
        .table_type
    )
    if object_type != "VIEW":
        object_type = "TABLE"

    try:
        # Grant USE CATALOG
        statement = f"GRANT USE CATALOG ON CATALOG {catalog} TO `{group}`"
        print(statement)
        spark.sql(f"{statement}")
    except Exception as e:
        print(f"Failed to grant USE CATALOG on {catalog} to `{group}`")

    try:
        # Grant USE SCHEMA
        statement = f"GRANT USE SCHEMA ON SCHEMA {catalog}.{schema} TO `{group}`"
        print(statement)
        spark.sql(f"{statement}")
    except Exception as e:
        print(f"Failed to grant USE SCHEMA on {catalog}.{schema} to `{group}`")

    # Grant specified permissions on the securable object
    for group, permissions in grants.items():
        for permission in permissions:
            try:
                statement = f"GRANT {permission} ON {object_type} {securable_object} TO `{group}`"
                print(statement)
                spark.sql(f"{statement}")
            except Exception as e:
                print(
                    f"Failed to grant {permission} on {securable_object} to `{group}`"
                )


def set_owner(object: str) -> None:
    """
    Sets the owner of the object to the appropriate group

    Args:
        object (string): The name of the table/view, with or without catalog name
    """
    from pharma.env.env import CatalogManager, EntraGroupsManager

    if len(object.split(".")) == 2:
        object = f"{CatalogManager.sales_catalog.name}.{object}"

    object_owner = EntraGroupsManager.contributors_group.group_name

    spark.sql(f"ALTER TABLE {object} SET OWNER TO `{object_owner}`")


def create_view(
    view: str,
    view_definition: str,
    colums_definition: str = None,
    view_comment: str = None,
    grants: dict = None,
) -> None:
    """
    Creates or replaces a view with the specified definition, columns, and comment.

    Args:
        view (str): The name of the view, with or without catalog name.
        view_definition (str): The SQL query that defines the view.
        colums_definition (str, optional): The column definitions for the view. Defaults to None.
        view_comment (str, optional): A comment for the view. Defaults to None.
        grants (dict, optional): A dictionary specifying permissions to grant on the view. Defaults to None.

    Example:
        create_view(
            view="my_view",
            view_definition="SELECT * FROM my_table",
            colums_definition="id INT, name STRING",
            view_comment="COMMENT 'This is a sample view'",
            grants={
                "group1": ["SELECT"]
            }
        )
    """
    from pharma.env.env import CatalogManager

    if not view.startswith(CatalogManager.sales_catalog.name):
        view = f"{CatalogManager.sales_catalog.name}.{view}"

    colums_definition = f"(\n{colums_definition})" if colums_definition else ""

    view_comment = f"\n{view_comment} \n" if view_comment else ""

    ddl = f"create or replace view {view} {colums_definition} {view_comment} as {view_definition} \n"

    # Execute DDL
    print(ddl)
    spark.sql(ddl)

    # Set owner
    set_owner(view)

    # Grant permissions
    if grants:
        grant_permissions(view, grants)


def get_view_definition(view: str) -> None:
    """
    Displays the definition of the view

    Args:
        view (string): The name of the view, with or without catalog name
    """
    from pharma.env.env import CatalogManager

    if not view.startswith(CatalogManager.sales_catalog.name):
        view = f"{CatalogManager.sales_catalog.name}.{view}"

    return spark.sql(f"SHOW CREATE TABLE {view}").display()
