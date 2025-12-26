"""This module is used to prepare sql scripts for execution. Placeholders
in scripts are substituted for strings using a formatting dictionary."""


def string_replace_key_value(string, format_dict=None):
    """Format a string using the replace method.
    Replace dictionary keys with dictionary values.

    A '$' will be prepended to keys before executing the
    replace function.

    Args:
        string (string): any string.
        format_dict (dictionary): key value pairs.

    Returns:
        Formatted string."""

    if not format_dict:
        format_dict = {}

    for key in format_dict:
        string = string.replace("$" + key, format_dict[key])

    return string


def string_format_key_value(string, format_dict=None):
    """Format a string using the format method.
    Replace dictionary placeholders with dictionary values.

    Args:
        string (string): any string.
        format_dict (dictionary): key value pairs.

    Returns:
        Formatted string."""

    if not format_dict:
        format_dict = {}
    string = string.format(**format_dict)

    return string


def prepare_script(string, format_dict=None, format_style=False):
    """Use key value pairs to populate a string with a given format
    style.

    Args:
        string (string): any string.
        format_dict (dictionary): key value pairs.
        format_style (string): format function to use.
            Options: 'replace', 'format' or False."""

    if format_dict:
        if format_style == "replace":
            string = string_replace_key_value(string, format_dict)
        elif format_style == "format":
            string = string_format_key_value(string, format_dict)

    return string
