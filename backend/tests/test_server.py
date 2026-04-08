import unittest, sys
from unittest.mock import patch, Mock, call, ANY
from sqlalchemy.sql import text
sys.path.append("..")
from server import *
from sqlalchemy import create_engine, text
from server import app

class TestServerFunctions(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine('sqlite:///:memory:')
        self.name = 'Project 1'
        self.year = 2022
        self.course_name = 'Course 1'
        self.project_id = 1
        self.pdf_url = 'https://gitlab.com/project1/report.pdf'
        self.inserted_id = 1
        self.gitlab_url = 'https://gitlab.com/project1'
        self.public_url = 'https://example.com'
        self.port_list = [8000, 8001]
        self.env_var = 'ENVVAR'

        self.client = Mock()
        self.backend = {'NAME_Container': 'backend'}
        self.frontend = {'NAME_Container': 'frontend'}
        self.status = 'Running'

        self.data = {
            'name': self.name,
            'year': self.year,
            'course_name': self.course_name,
            'publicUrl': self.public_url,
            'gitlabUrl': self.gitlab_url,
            'projectID': self.project_id,
            'b_port': self.port_list[0],
            'f_port': self.port_list[1],
            'env_var': self.env_var,
            'isPublic': True
        }


    @patch('server.text')
    @patch('server.engine', new_callable=Mock)
    def test_fetch_projects(self, mock_engine, mock_text):
        mock_query = Mock()
        mock_text.return_value = mock_query

        mock_result = Mock()
        mock_result.fetchall.return_value = [{'name': 'Project1', 'year': 2022}, {'name': 'Project2', 'year': 2023}]
        mock_engine.execute.return_value = mock_result

        expected_result = [{'name': 'Project1', 'year': 2022}, {'name': 'Project2', 'year': 2023}]
        result = fetch_projects('Project', 'name', 'asc')
        
        mock_text.assert_called_once_with('SELECT * FROM projects WHERE name LIKE :q ORDER BY name asc')
        mock_engine.execute.assert_called_once_with(mock_query, q='%Project%')
        self.assertEqual(result, expected_result)








    @patch('server.engine', new_callable=Mock)
    def test_fetch_project(self, mock_engine):
        # Create mock data
        mock_setup_status = 'success'
        mock_result = (1, 'Project 1', 'Description 1', self.public_url)

        # Mock the execute method of the engine
        mock_engine.execute = Mock()
        mock_engine.execute.return_value.fetchone.side_effect = [{'setup_status': mock_setup_status}, {'public_url': self.public_url}, mock_result]

        with patch('server.create_engine', return_value=mock_engine):
            # Call the function to test
            result, hasDemo = fetch_project(self.project_id)

        # Assert that the results are as expected
        self.assertEqual(result, mock_result)
        self.assertTrue(hasDemo)










    def test_insert_into_projects(self):
        with patch('server.engine', new_callable=Mock) as mock_engine:
            with patch.object(mock_engine, 'execute', autospec=True) as mock_execute:
                result = insert_into_projects(self.name, self.year, self.course_name, self.project_id, self.pdf_url)

                # Assert that the execute method was called with the correct arguments
                query = text('INSERT INTO projects (name, year, course_name, ID_GitLab) VALUES (:name, :year, :course_name, :project_id)')
                mock_execute.assert_called_with(name=self.name, year=self.year, course_name=self.course_name, project_id=self.project_id, pdf_url=self.pdf_url)

    def test_insert_into_urls(self):
        with patch('server.engine', new_callable=Mock) as mock_engine:
            with patch.object(mock_engine, 'execute', autospec=True) as mock_execute:
                result = insert_into_urls(self.inserted_id, self.gitlab_url, self.public_url, self.pdf_url)

                mock_execute.assert_called_with(inserted_id=self.inserted_id, gitlab_url=self.gitlab_url, public_url=self.public_url, pdf_url=self.pdf_url)

    def test_insert_into_setup(self):
        with patch('server.engine', new_callable=Mock) as mock_engine:
            with patch.object(mock_engine, 'execute', autospec=True) as mock_execute:
                result = insert_into_setup(self.inserted_id)

                mock_execute.assert_called_with(inserted_id=self.inserted_id, setup_status='Scheduled')

    def test_insert_into_containers(self):
        with patch('server.engine', new_callable=Mock) as mock_engine:
            with patch.object(mock_engine, 'execute', autospec=True) as mock_execute:
                result = insert_into_containers(self.inserted_id, self.port_list, self.env_var)

                # insert_into_containers should call engine.execute twice,
                # once for each service ('B' and 'F'), with the corresponding port from port_list.
                calls = [   call(inserted_id=self.inserted_id, service='B', current_port=self.port_list[0], env_var=self.env_var),
                            call(inserted_id=self.inserted_id, service='F', current_port=self.port_list[1], env_var=self.env_var)  ]
                
                mock_execute.assert_has_calls(calls, any_order=True)

    def test_create_project_in_db(self):
        # Mock the execute method of the engine
        mock_execute = Mock()
        mock_execute.side_effect = [
            Mock(rowcount=0),  # First engine.execute call
            Mock(rowcount=1),  # insert_into_projects
            Mock(fetchone=lambda: {'ID_Project': 1}),  # engine.execute after insert_into_projects
        ]

        # Mock the createPdfUrl function
        createPdfUrl = Mock()
        createPdfUrl.return_value = 'https://gitlab.com/project1/report.pdf'

        # Mock the insert_into_setup function
        insert_into_setup = Mock()
        insert_into_setup.return_value.rowcount = 1

        # Mock the insert_into_urls function
        insert_into_urls = Mock()
        insert_into_urls.return_value.rowcount = 1

        with patch('server.engine.execute', new=mock_execute), \
            patch('server.createPdfUrl', createPdfUrl), \
            patch('server.insert_into_setup', insert_into_setup), \
            patch('server.insert_into_urls', insert_into_urls):

            result, message = create_project_in_db(self.data)

        # Assert that the results are as expected
        self.assertEqual(message, "Project added successfully")











    def test_fetch_project_details(self):
        with patch('server.engine', new_callable=Mock) as mock_engine:
            # Create mock data
            mock_results = [(1, 'Project 1', 'Description 1')]
            mock_url = 'https://example.com/project1'

            # Mock the execute method of the engine
            mock_engine.execute = Mock()
            mock_engine.execute.return_value.fetchall.return_value = mock_results
            mock_engine.execute.return_value.fetchone.return_value = {'public_url': mock_url}

            with patch('server.create_engine', return_value=mock_engine):
                # Call the function to test
                results, url = fetch_project_details(self.project_id)

            # Assert that the results are as expected
            self.assertEqual(results, mock_results)
            self.assertEqual(url, mock_url)

    def test_start_containers(self):
        # Mock the client.containers.get method
        container = Mock()
        container.start = Mock()
        self.client.containers.get.return_value = container

        # Call the function to test
        start_containers(self.client, self.backend, self.frontend)

        # Assert that the start method was called for both containers
        container.start.assert_has_calls([call(), call()])

    def test_update_container_status(self):
        with patch('server.engine', new_callable=Mock) as mock_engine:
            # Mock the execute method of the engine
            mock_engine.execute = Mock()

            # Call the function to test
            update_container_status(self.status, self.backend, self.frontend)

            # Assert that the execute method was called with the correct arguments
            query = text('UPDATE containers SET Running = :status WHERE NAME_Container = :id_container')
            calls = [call(ANY, status=self.status, id_container=self.backend['NAME_Container']),
                     call(ANY, status=self.status, id_container=self.frontend['NAME_Container'])]
            
            mock_engine.execute.assert_has_calls(calls)




class TestFlaskApp(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.q = 'test'
        self.sort_by = 'name'
        self.sort_order = 'asc'
        self.project_id = 1
        self.engine = Mock()
        self.data = {
            'name': 'Project 1',
            'year': 2022,
            'course_name': 'Course 1',
            'publicUrl': 'https://example.com',
            'gitlabUrl': 'https://gitlab.com/project1',
            'projectID': 1,
            'b_port': 8000,
            'f_port': 8001,
            'env_var': 'ENVVAR',
            'isPublic': True
        }

    def test_get_projects(self):
        # Mock the fetch_projects function
        fetch_projects = Mock()
        fetch_projects.return_value = [{'name': 'Project 1'}]

        with patch('server.fetch_projects', fetch_projects):
            # Call the function to test
            response = self.app.get(f'/projects?q={self.q}&sortBy={self.sort_by}&sortOrder={self.sort_order}')

            # Assert that the results are as expected
            self.assertEqual(response.get_json(), [{'name': 'Project 1'}])

    def test_create_project(self):
        # Mock the create_project_in_db function
        create_project_in_db = Mock()
        create_project_in_db.return_value = (Mock(rowcount=1), "Project added successfully")

        with patch('server.create_project_in_db', create_project_in_db):
            # Call the endpoint to test
            response = self.app.post('/projects', json=self.data)

            # Assert that the results are as expected
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.get_json(), {'message': "Project added successfully"})

            # Assert that the mock was called with the correct arguments
            create_project_in_db.assert_called_once_with(self.data)



def test_get_project(self):
    # Mock the fetch_project and fetchGitlabData functions
    fetch_project = Mock()
    fetch_project.return_value = ({'name': 'Project 1'}, True)
    fetchGitlabData = Mock()
    fetchGitlabData.return_value = (['Member 1'], 'Description')

    # Ensure that the functions are in the correct modules
    with patch('server.fetch_project', new=fetch_project), \
        patch('server.fetchGitlabData', new=fetchGitlabData), \
        patch('scripts.gitlab_utils.fetchGitlabData', new=fetchGitlabData):
            
        # Call the function to test
        response = self.app.get(f'/projects/{self.project_id}')

        # Assert that the results are as expected
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'name': 'Project 1', 'hasDemo': True, 'projectMembers': ['Member 1'], 'description': 'Description'})


def test_start_demo(self):
    # Mock the fetch_project_details, start_containers, and update_container_status functions
    fetch_project_details = Mock()
    fetch_project_details.return_value = ([{'Service': 'B', 'Running': 0}, {'Service': 'F', 'Running': 0}], None)
    start_containers = Mock()
    update_container_status = Mock()

    with patch('server.fetch_project_details', fetch_project_details), \
         patch('server.start_containers', start_containers), \
         patch('server.update_container_status', update_container_status):
        # Call the function to test
        response = self.app.post(f'/demo/{self.project_id}')

        # Assert that the results are as expected
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'demoUrl': "http://localhost:8001"})




if __name__ == '__main__':
    unittest.main()
