import unittest, sys
from unittest.mock import Mock, patch, MagicMock, mock_open, call
sys.path.append("..")
from scripts import project_utils

from scripts.project_utils import * 
from tests.mock_project_utils import *

class ProjectUtilsTest(unittest.TestCase):

    @patch('scripts.project_utils.engine')
    def test_get_projects_for_function(self, mock_engine):
        mock_engine.execute().fetchall.return_value = [('1', 'test-project', '1')]
        
        result, status = get_projects_for_function('forkProject')
        self.assertEqual(result, [('1', 'test-project', '1')])
        self.assertEqual(status, 'scheduled')

        result, status = get_projects_for_function('loadProject')
        self.assertEqual(result, [('1', 'test-project', '1')])
        self.assertEqual(status, 'pending')

        result, status = get_projects_for_function('createContainer')
        self.assertEqual(result, [('1', 'test-project', '1')])
        self.assertEqual(status, 'building')


    @patch('scripts.project_utils.engine')
    @patch('scripts.project_utils.gl')
    @patch('scripts.project_utils.logger')
    def test_handle_project(self, mock_logger, mock_gl, mock_engine):
        mock_gl.groups.get.side_effect = Exception("Group not found")  # Emulate an exception

        handle_project(('1', 'test-project', '1'), 'forkProject', 'scheduled')
        mock_logger.error.assert_called()

    @patch('scripts.project_utils.gl')
    def test_get_sub_projects(self, mock_gl):
        # Set side effect for projects.get
        mock_gl.projects.get.side_effect = lambda x: mock_project if x == 8235 else mock_project_two if x == 8236 else None

        backend, frontend = get_sub_projects(mock_group)

        # Assert that the function correctly identified and retrieved the backend and frontend projects
        self.assertEqual(backend, mock_project)
        self.assertEqual(frontend, mock_project_two)

        # Assert that gl.groups.get, projects.list, and projects.get were called with correct parameters
        mock_group.projects.list.assert_called_once()
        mock_gl.projects.get.assert_any_call(mock_project.id)
        mock_gl.projects.get.assert_any_call(mock_project_two.id)



    @patch('scripts.project_utils.gl')
    @patch('scripts.project_utils.engine')
    @patch('scripts.project_utils.logger')
    def test_check_dockerfile(self, mock_logger, mock_engine, mock_gl):
        project_id = 1 # Project ID in DB

        # Mock the behavior of backend.files.get and frontend.files.get to simulate the presence of a Dockerfile
        mock_project.files.get.return_value = Mock()

        mock_project_two.files.get.return_value = Mock()

        result = check_dockerfile(mock_project, mock_project_two, project_id)

        self.assertTrue(result)
        mock_logger.error.assert_not_called()

        ### The above tests when the Dockerfile is present, the below tests when it is not ###


        # Mock the behavior of backend.files.get to raise an exception
        mock_project.files.get.side_effect = Exception('No Dockerfile found')

        # Mock the behavior of frontend.files.get to raise an exception
        mock_project_two.files.get.side_effect = Exception('No Dockerfile found')

        # Call the function that is being tested
        result = check_dockerfile(mock_project, mock_project_two, project_id)

        # Assert the result
        assert result == False



    @patch('scripts.project_utils.parent_group', Mock(id=1234))
    @patch('scripts.project_utils.logger.error')
    @patch('scripts.project_utils.engine.execute')
    @patch('gitlab.v4.objects.GroupManager.create', side_effect=Exception('Project already exists'))
    def test_create_new_project_failure(self, mock_create, mock_execute, mock_logger_error):

        create_new_project(mock_project, mock_project.name, mock_project_id_db, mock_project.path)

        # Assert that the create method was called with correct parameters
        mock_create.assert_called_with({'name': mock_project.name, 'path': mock_project.path, 'parent_id': 1234})

        # Assert that the logger.error and engine.execute were called (exception expected)
        mock_logger_error.assert_called()
        mock_execute.assert_called()


    @patch('scripts.project_utils.parent_group', Mock(id=41643))
    @patch('scripts.project_utils.logger.error')
    @patch('scripts.project_utils.engine.execute')
    @patch('gitlab.v4.objects.GroupManager.create')
    def test_create_new_project_success(self, mock_create, mock_execute, mock_logger_error):

        create_new_project(mock_project, mock_project.name, mock_project_id_db, mock_project.path)

        # Assert that the create method was called with correct parameters
        mock_create.assert_called_with({'name': mock_project.name, 'path': mock_project.path, 'parent_id': 41643})

        # Assert that the logger.error and engine.execute were not called (no exception expected)
        mock_logger_error.assert_not_called()
        mock_execute.assert_not_called()




    @patch('scripts.project_utils.logger')
    @patch('scripts.project_utils.engine')  
    def test_fork_project(self, mock_engine, mock_logger):
        # Create mock objects for fork creations
        mock_backend_fork = MagicMock()
        mock_frontend_fork = MagicMock()

        # Set return values for fork creations
        mock_project.backend.forks.create.return_value = mock_backend_fork
        mock_project.frontend.forks.create.return_value = mock_frontend_fork

        # If there is no error during forking, there should be no call to the logger
        fork_project(mock_project.backend, mock_project.frontend, 'test_path', Mock(), '1')

        mock_logger.error.assert_not_called()
        mock_engine.execute.assert_called()  # Make sure engine.execute is called with expected arguments




    @patch('scripts.app_utils.prepareNodeApp')
    def test_check_and_prepare_node_app_no_exception(self, mock_prepareNodeApp):
        mock_project.files.get.return_value = True  
        parent = ''

        check_and_prepare_node_app(mock_project, parent, mock_project.branch.name, mock_group)

        # Asserts that 'files.get' was called with the correct parameters
        mock_project.files.get.assert_called_with(file_path=parent+'package.json', ref=mock_project.branch.name)

        # Asserts that 'prepareNodeApp' was called with the correct parameters
        mock_prepareNodeApp.assert_called_with(mock_project, parent, mock_project.branch.name, 'merge', mock_group)


    @patch('scripts.app_utils.prepareNodeApp')
    def test_check_and_prepare_node_app_with_exception(self, mock_prepareNodeApp):
        mock_project_test = create_project_mock(8235, 'backend', [mock_member], [json.dumps({"name": "package"}).encode('utf-8'), json.dumps({"name": "package-lock"}).encode('utf-8')])
        mock_project_test.files.get.side_effect = Exception("Error")
        parent = ''
        branch_name = "branch_name"

        check_and_prepare_node_app(mock_project_test, parent, branch_name, mock_group)

        # Asserts that 'files.get' was called with the correct parameters
        mock_project_test.files.get.assert_called_with(file_path=parent+'package.json', ref=branch_name)

        # Asserts that 'prepareNodeApp' was not called as an exception was raised in 'files.get'
        mock_prepareNodeApp.assert_not_called()






    def test_create_release_config(self):
        mock_project.files.create = MagicMock()  # Mock the create method on the project
        parent = ''

        with patch('scripts.project_utils.logger.error') as mock_logger_error:
            with patch('scripts.project_utils.engine.execute') as mock_execute:
                with patch('builtins.open', new_callable=mock_open, read_data='file content'):
                    # Call the function
                    create_release_config(mock_project, parent, mock_project.branch.name, mock_project.id)

        # Asserts that 'files.create' was called with the correct parameters
        mock_project.files.create.assert_called_with({
            'file_path': parent+'.gitlab-ci.yml',
            'branch': mock_project.branch.name,
            'content': 'file content',
            'commit_message': 'fix: add the .gitlab-ci.yml file'
        })

        # Asserts that the logger.error was not called (because we expect no exception)
        mock_logger_error.assert_not_called()

        # Asserts that 'engine.execute' was not called (because we expect no exception)
        mock_execute.assert_not_called()




if __name__ == '__main__':
    unittest.main()