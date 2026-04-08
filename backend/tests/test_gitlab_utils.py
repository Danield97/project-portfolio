import sys
import importlib
import unittest
from unittest.mock import patch
sys.path.append("..")

class TestGitlabUtils(unittest.TestCase):
    
    @patch.dict("sys.modules", {"scripts.project_utils": importlib.import_module("tests.mock_project_utils")})
    def test_checkBranch(self):
        # Mock the project_utils module import in the script
        # Import the checkBranch function at runtime using importlib
        script_module = importlib.import_module("scripts.gitlab_utils")
        checkBranch = script_module.checkBranch

        # Testing for project with id 8235
        branch_name = checkBranch(8235)

        self.assertIn(branch_name, ["master", "main"])

    @patch.dict("sys.modules", {"scripts.project_utils": importlib.import_module("tests.mock_project_utils")})
    def test_fetchGitlabData(self):

        # Import the fetchGitlabData function at runtime using importlib
        script_module = importlib.import_module("scripts.gitlab_utils")
        fetchGitlabData = script_module.fetchGitlabData

        # Call the function
        names_string, description = fetchGitlabData(8235)

        # Assert that the returned values are as expected
        self.assertEqual(names_string, "mock user name")
        self.assertEqual(description, "Project is still under development")

    @patch.dict("sys.modules", {"scripts.project_utils": importlib.import_module("tests.mock_project_utils")})
    def test_createPdfUrl(self):

        # Import the createPdfUrl function at runtime using importlib
        script_module = importlib.import_module("scripts.gitlab_utils")
        createPdfUrl = script_module.createPdfUrl

        download_file_url = createPdfUrl(8235)
            

        self.assertEqual(download_file_url, "https://gitlab.unige.ch/Docker_images/ThreemaClone/backend/-/raw/master/report.pdf?content-disposition=attachment")



if __name__ == '__main__':
    unittest.main()
