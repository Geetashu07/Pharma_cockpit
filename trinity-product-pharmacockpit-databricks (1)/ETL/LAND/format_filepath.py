"""This module contains functions that will create a file paths that can be 
used to land data. A file path template and a partition dictionary is used
to create file paths."""

import re


def format_file_path(file_path_template, format_dict=None):
    """Format a template filepath using a dictionary of key value pairs.

    While a dictionary place holder in the file path template does not exist in the formatting dicitonary,
    trim the last directory until the file path can be formatted with the format dictionary.

    Args:
      file_path_template (string): a template file path with 0 or more placeholders.
      format_dict (dictionary): key value pairs, placeholders and values to format them with.

    Returns:
      String, formatted file path.

    Example:

      file_path_template = 'archive/call_table/tenant_id={partition_1}/month_id={partition_2}/date_id={partition_3}'
      format_dict = {"partition_1":"AP2", "partition_2":"202010"}

      format_file_path(file_path_template, format_dict)
      >>> 'archive/call_table/tenant_id=AP2/month_id=202010'

      format_file_path(file_path_template, format_dict=None)
      >>> 'archive/call_table'
    """

    if not format_dict:
        format_dict = {}
    else:
        # convert string elements to list (gives great flexbility for inputs)
        format_dict = make_dict_values_list(format_dict)
        # format_dict is dict of lists, each list represents file partitions.
        # This statement converts these lists to comma seperated values
        # surrounded in curly bracets, spark read file will interpet this
        # file path with glob. This makes error handling much easier when
        # landing multiple files, some of which may not exist.
        format_dict = {
            key: "{" + ",".join(format_dict[key]) + "}" for key in format_dict
        }

    # create a set of place holders in file path i.e. any value surrounded with curly bracets
    place_holders = set(re.findall("{(.*?)}", file_path_template))

    # while there exists a place_holder that does not exist in the format dictionary
    while place_holders.intersection(format_dict) != place_holders:
        # trim the last folder from the file path template
        file_path_template = file_path_template[: file_path_template.rfind("/")]

        # and recalculate the set of place holders in the file path template
        place_holders = set(re.findall("{(.*?)}", file_path_template))

    # format the final file_path_template
    file_path = file_path_template.format(**format_dict)

    return file_path


def format_multiple_file_paths(file_path_template, format_dict=None):
    """For a single file_path_template, fun the format_file_path function for each format_dict.
    Where no format_dict is provided run format_file_path once with empty dictionary.

    Args:
      file_path_template (string): a template file path with 0 or more placeholders.
      format_dict (list of dictionaries or dictionary):
        One or more format dictionaries.

    Returns:
      List of one or more file paths.
    """

    # make format_dict list of dictionaries
    if not format_dict:
        format_dict = {}
    if type(format_dict) == dict:
        format_dict = [format_dict]

    # create list to collect file paths
    file_paths = []

    # collect file path for each dictionary
    for fd in format_dict:
        file_path = format_file_path(file_path_template, fd)
        file_paths.append(file_path)

    return file_paths


def format_filters(filters, format_dict=None):
    """Takes list of filters and populates them using format_dict, popping
    elements from the list where they cannot be formatted."""

    if not format_dict:
        format_dict = {}
    else:
        # convert string elements to list (gives great flexbility for inputs)
        format_dict = make_dict_values_list(format_dict)
        # format_dict is dict of lists, each list should be converted
        # to a string that can be used in a sql in statement
        format_dict = {
            key: "('" + "','".join(format_dict[key]) + "')" for key in format_dict
        }

    # identify valid filters by determing if all place_holders
    # in a filter can be populated by the format_dict
    valid_filters = []
    for f in filters:
        # identify placholders, any string enclosed in curly brackets
        place_holders = re.findall("{(.*?)}", f)
        # if place holders are a subset of format_dict keys
        if set(place_holders) <= set(format_dict.keys()):
            # add filter to valid_filters list
            valid_filters.append(f)

    # if no valid filters return False
    if valid_filters == []:
        return False

    # else populate filters using dict
    filter_list = []
    for vf in valid_filters:
        filter_list.append(vf.format(**format_dict))

    # create  and return filter statement
    filter_statement = " AND ".join(filter_list)
    return filter_statement


def make_dict_values_list(some_dict):
    """For ever key, value pair in dictionary, convert any string value
    into single element list."""

    for key in list(some_dict.keys()):
        if type(some_dict[key]) == str:
            some_dict[key] = [some_dict[key]]

    return some_dict
