"""This module is used to collect text files (eg sql scripts) from a file store or azure
devops repository."""


def get_text_from_file(location):
    """Pick up text document from location, return as string.

    Args:
        location (string): file path to text file.

    Returns:
        text (string): text of file.
    """

    with open(location) as file:
        text = file.read()

    return text


def get_script(location, root=False, api=False):
    """If api available, retrieve text file using api retrieve method.
    If api not available retrieve text file from file path.

    Args:
        location (string): file path to text file.
        root (string): root to preappend to location.
        api (instantiated AzureAPI object):
            Api object used to retrieve text file"""

    if root:
        location = root + location

    if api:
        script = api.retrieve_item(location)
    else:
        script = get_text_from_file(location)

    return script
