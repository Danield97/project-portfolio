from unittest.mock import MagicMock
import sys, os, json
from dotenv import load_dotenv

sys.path.append('../')
load_dotenv(dotenv_path='../.env')

group_path = os.environ.get("group_path")
git_domain = os.environ.get('git_domain')
hide_names = os.environ.get('hide_names')
web_domain = os.environ.get('web_domain')


mock_project_id_db = 1 # Project ID in DB
mock_project_name_db = "Test_Project" # Project Name in DB

gl = MagicMock()


def create_mock_member(id, name, username):
    mock_member = MagicMock()
    mock_member.id = id
    mock_member.name = name
    mock_member.username = username

    return mock_member

def create_mock_group(name, projects):
    mock_group = MagicMock()
    mock_group.name = name
    mock_group.projects.list.return_value = projects

    return mock_group

def create_mock_files(raw_contents):
    mock_files = [MagicMock() for _ in raw_contents]
    for mock_file, raw_content in zip(mock_files, raw_contents):
        mock_file.raw.return_value = raw_content
    return mock_files[0]



def create_project_mock(id, service, members, raw_contents):
    # Data for the project
    mock_project_data = {
        'id': id, 
        'description': 'Project is still under development', 
        'name': service, 
        'name_with_namespace': 'Docker_images / ThreemaClone / '+service, 
        'path': 'path/to/'+service, 
        'path_with_namespace': 'Docker_images/ThreemaClone/'+service, 
        'created_at': '2023-03-16T16:17:09.152Z', 
        'default_branch': 'john',
        'forked_from_project': {'id': id-20},
        'namespace': {'full_path': 'Docker_images/ThreemaClone'},
    }

    # MagicMock for the Project
    mock_project = MagicMock()

    for key, value in mock_project_data.items():
        setattr(mock_project, key, value)

    # Mock branches for the project
    mock_branch_one = MagicMock()
    mock_branch_one.name = 'master'
    mock_branch_two = MagicMock()
    mock_branch_two.name = 'john'
    mock_branches = [mock_branch_one, mock_branch_two]

    mock_project.branches.list.return_value = mock_branches

    # Mock repository tree
    mock_repository_tree = [
        {'type': 'blob', 'path': 'report.pdf'},
        {'type': 'blob', 'path': 'Dockerfile'},
    ]

    mock_project.repository_tree.return_value = mock_repository_tree 

    mock_project.members_all.list.return_value = members
    mock_project.files.get.side_effect = create_mock_files(raw_contents)

    return mock_project

# Mock files and raw content
mock_package = MagicMock()
mock_package_lock = MagicMock()

raw_package_content = json.dumps({"name": "package"}).encode('utf-8')
raw_package_lock_content = json.dumps({"name": "package-lock"}).encode('utf-8')

# Mock member, mock projects, mock group
mock_member = create_mock_member(1, "mock user name", "mockusername")
mock_project = create_project_mock(8235, 'backend', [mock_member], [raw_package_content, raw_package_lock_content])
mock_project_two = create_project_mock(8236, 'frontend', [mock_member], [raw_package_content, raw_package_lock_content])
mock_group = create_mock_group("Test_Group", [mock_project, mock_project_two])


gl = MagicMock()  # Assuming gl is a MagicMock
gl.users.get.return_value = mock_member
gl.projects.get.return_value = mock_project
gl.groups.get.return_value = mock_group




# Set the return values for the get and raw methods
mock_project.files.get.side_effect = [mock_package, mock_package_lock]

mock_project.files.raw.side_effect = [raw_package_content, raw_package_lock_content]