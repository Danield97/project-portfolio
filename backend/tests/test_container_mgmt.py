import unittest, sys
from unittest.mock import MagicMock, patch
sys.path.append('../')
from scripts.container_mgmt import *
from scripts.project_utils import *

from tests.mock_project_utils import *

class ContainerManagementTestCase(unittest.TestCase):
    @patch('scripts.container_mgmt.docker.from_env')
    def test_create_docker_container(self, mock_docker_from_env):
        # Mock the Docker client
        mock_client = MagicMock()
        mock_docker_from_env.return_value = mock_client

        # Define the input parameters
        image_id = 'image123'
        name = 'container1'
        port = 8080
        port_host = 8081
        env_variables = {'ENV_VAR': 'value'}

        container = create_docker_container(mock_client, image_id, name, port, port_host, env_variables)


        # Assertions
        self.assertTrue(mock_client.containers.create.called)  # Ensure that the containers.create method was called

        # Verify the arguments passed to the containers.create method
        expected_args = (
            {'image': image_id, 'name': name, 'ports': {str(port) + '/tcp': str(port_host)}, 'environment': env_variables},
        )
        self.assertEqual(mock_client.containers.create.call_args, expected_args)

        # Verify the return value
        self.assertEqual(container, mock_client.containers.create.return_value)


    @patch('scripts.project_utils.engine')
    @patch('scripts.project_utils.text')  # Mock project_utils.text
    def test_update_container_info(self, mock_text, mock_engine):
        # Set up the input parameters
        container_id = 'container1'
        image_name = 'image1'
        port_host = 8081
        service = 'F'

        update_container_info(mock_project.id, container_id, image_name, port_host, service)

        expected_query = "UPDATE containers SET NAME_Container = :container_id, NAME_Image = :image_name, Port_host = :port_host, Running = :new_status WHERE ID_Project = :project_id AND Service = :service"
        expected_params = {
            'project_id': mock_project.id,
            'container_id': container_id,
            'image_name': image_name,
            'port_host': port_host,
            'new_status': 0,
            'service': service
        }

        mock_engine.execute.assert_called_once_with(mock_text(expected_query), **expected_params)

    @patch('scripts.project_utils.engine')
    @patch('scripts.project_utils.timestamp', '2023-06-21 12:34:56')  # Mock project_utils.timestamp
    @patch('scripts.project_utils.text')  # Mock project_utils.text
    def test_update_setup_status(self, mock_text, mock_engine):

        update_setup_status(mock_project.id)

        expected_query = "UPDATE setup SET setup_status = 'success', timestamp = :timestamp WHERE ID_Project = :project_id "
        expected_params = {'project_id': mock_project.id, 'timestamp': '2023-06-21 12:34:56'}

        mock_engine.execute.assert_called_once_with(mock_text(expected_query), **expected_params)

    @patch('scripts.container_mgmt.docker.from_env')
    @patch('scripts.container_mgmt.handle_image_pull_error')
    @patch('scripts.project_utils.engine')
    @patch('scripts.container_mgmt.create_docker_container')
    @patch('scripts.container_mgmt.update_container_info')
    @patch('scripts.project_utils.docker_gitlab_config', {'username': 'mock_oauth2', 'password': 'mock_token'})
    def test_createContainer(self, mock_update_container_info, mock_create_docker_container, mock_engine, mock_handle_image_pull_error, mock_docker_from_env):
        # Mock the Docker client
        mock_client = MagicMock()
        mock_docker_from_env.return_value = mock_client

        # Set up the input parameters

        # Set up the mock return values and side effects
        mock_repo = MagicMock()
        mock_repo.name = 'repo1'
        mock_repo.path = 'repo1'
        mock_project.registry_repositories.list.return_value = [mock_repo]
        mock_image_data = {
            'id': 32123
        }
        mock_image = MagicMock()
        mock_client.images.pull.return_value = mock_image
        mock_result = [(1, 8080, 'ENV_VAR')]
        mock_engine.execute.return_value.fetchall.return_value = mock_result

        for key, value in mock_image_data.items():
            setattr(mock_image, key, value)

        mock_create_docker_container.return_value.id = 8235

        createContainer(mock_project, mock_project.id)

        # Assertions
        self.assertEqual(mock_client.images.pull.call_args, (('registry.gitlab.unige.ch/repo1',), {'tag': 'latest', 'auth_config': project_utils.docker_gitlab_config}))
        self.assertEqual(mock_update_container_info.call_args[0][1:], (mock_project.id, 'registry.gitlab.unige.ch/repo1', 1001, 'B'))
        self.assertEqual(mock_handle_image_pull_error.call_count, 0)
        mock_create_docker_container.assert_called_once_with(mock_client, mock_image.id, 'repo1', 8080, 1001, {'ENV_VAR': 'http://localhost:1000/'})

if __name__ == '__main__':
    unittest.main()