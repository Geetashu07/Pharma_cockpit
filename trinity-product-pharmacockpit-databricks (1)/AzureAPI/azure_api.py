"""This module is concerned with creating a seamless connection to an azure devops repository.
With this connection a user can return items, for example configuration tables or sql scripts 
for use in a development environment.
test
For further information on connecting to azure devops repositories see:
https://docs.microsoft.com/en-us/azure/devops/organizations/accounts/use-personal-access-tokens-to-authenticate?view=azure-devops&tabs=preview-page
https://docs.microsoft.com/en-us/rest/api/azure/devops/git/items/get?view=azure-devops-rest-7.1
"""

import requests


class AzureAPI:
    """Makes requests to azure devops repository.

    Example usage:

    API = AzureAPI(username,token,repository)

    # Retrieve text document
    item = API.retrieve_item('/scripts/veeva/call/deduplicate.sql')

    # Switch to different branch
    API.switch_branch('feature_branch')

    """

    def __init__(
        self, username, token, repository=None, branch="master", api_version="7.1"
    ):
        """Instantiate API object with credentials.

        Args:
            username (string): username.
                Email associated with devops account.
            token (string): priavte token associated with username.
                Private token that verifies access to repository
            repository (string): web url of repository being accessed.
                eg. 'https://dev.azure.com/RB-Group/IT_and_D_Project/_apis/git/repositories/trinity-product-pharmacockpit-configs/items'
            branch (string): branch to collect files from.
            api_version (string): api version.
        """

        self.username = username
        self.token = token
        if repository:
            self.repository = repository
        self.branch = branch
        self.api_version = api_version

    def request(self, url, params):
        """Make request to get item associated with url.

        Args:
            url (string): url of item
            params (dict): parameters to be passed to request

        Returns:
            item (string): item associated with url.

        Raises:
            404 error: item does not exist
        """
        response = requests.get(url, auth=(self.username, self.token), params=params)
        status = response.status_code

        if status == 200:
            content = response.content.decode("utf-8")
            return content
        else:
            raise Exception("ERROR{}".format(str(status)))

    def retrieve_item(self, path):
        """Retrieve item using file path from repository root.

        Args:
            path (string): path of item (relative to repository root).

        Returns:
            item (string): item associated with file path.

        Raises:
            404 error: Item does not exist.
        """

        params = {
            "api-version": self.api_version,
            "versionDescriptor.version": self.branch,
            "versionDescriptor.versionType": "branch",
            "scopePath": f"/sales_pharma_cockpit_config/{path}" if path != "" else "",
        }
        item = self.request(self.repository, params)
        return item

    def switch_branch(self, branch):
        """Switch branches within repository.

        Args:
            branch (string): branch to switch to.

        Raises:
            404 error: branch does not exist.
        """

        print(f'Switching branch from "{self.branch}" to "{branch}"...', end="\t")
        branch_before_switch = self.branch
        try:
            # Check if the branch exists by trying to retrieve root directory
            self.branch = branch
            self.retrieve_item("")
            print("Done.")
        except Exception as e:
            print("Switch Failed.")
            print(f'BranchError: Branch "{branch}" does not exist.\n{str(e)}')
            self.branch = branch_before_switch
