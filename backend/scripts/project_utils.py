import logging, re, gitlab, sys, os, datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
sys.path.append('../')
from scripts import container_mgmt, gitlab_utils, app_utils
from config import DATABASE_CONFIG

load_dotenv(dotenv_path='../.env')
GL_token = os.environ.get('GL_token')


# Error log
error_log = logging.FileHandler('error.log')
error_log.setLevel(logging.ERROR)
error_log.setFormatter(logging.Formatter('\n%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'))

# Create logger
logger = logging.getLogger()
logger.setLevel(logging.ERROR)
logger.addHandler(error_log)

# Database configuration
DATABASE_URI = f"mysql+mysqlconnector://{DATABASE_CONFIG['user']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}/{DATABASE_CONFIG['database']}"
engine = create_engine(DATABASE_URI)

# GitLab domain
web_domain = os.environ.get('web_domain')

# Gitlab API configuration
gl = gitlab.Gitlab(web_domain, private_token=GL_token)

# GitLab path,  and domain
group_path = os.environ.get("group_path")
parent_group = gl.groups.get(os.environ.get('path_id'))
git_domain = os.environ.get('git_domain')

# Exclude the following names when retreiving the members list of a project
hide_names = os.environ.get('hide_names')

# GitLab access for the docker client
docker_gitlab_config = {'username': 'oauth2','password': GL_token}

# Set the current timestamp
timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")








def get_projects_for_function(function_name):
    if function_name == 'forkProject':
        status = 'scheduled'
    elif function_name == 'loadProject':
        status = 'pending'
    elif function_name == 'createContainer':
        status = 'building'

    return engine.execute(text("SELECT projects.ID_Project, projects.name, projects.ID_GitLab FROM projects JOIN setup ON projects.ID_Project = setup.ID_Project WHERE setup.setup_status = :status"), status=status).fetchall(), status


# For each project, check if the provided GitLab id is a project or group id
# If the id is neither a valid project id nor a valid group id, then it's not a valid id
# If the project is not a group, verify already its project structure and if it's dockerized
# Apply the relevant function to the project according to its setup_status and its project structure

def handle_project(project, function_name, status):
    project_id = project[0]
    project_name = project[1]
    gitlab_id = project[2]

    try: 
        gl_group = gl.groups.get(gitlab_id)
    except Exception:
        logger.error(f'iterateProjects: {gitlab_id} is not a valid id', exc_info=True)
        engine.execute(text(f"UPDATE setup SET setup_status = 'error', error_message = 'GitLab ID not valid', timestamp = :timestamp  WHERE ID_Project = :project_id "), project_id=project_id, timestamp=timestamp)
        return

    if function_name == 'forkProject':
        forkProject(gl_group, project_id, gitlab_id, project_name)
    elif function_name == 'loadProject':
        sub_projects = gl_group.projects.list()
        try:
            loadProject(sub_projects[0].id, project_id)
            loadProject(sub_projects[1].id, project_id)
            print(1)
        except Exception:
            print("hello")
            logger.error(f'iterateProjects: {gitlab_id} projectfailure', exc_info=True)
    elif function_name == 'createContainer':
        container_mgmt.createContainer(gl_group, project_id)

# Apply the function to the projects in the 'setup' with the relevant 'setup_status' 
def iterateProjects(function_name):
    projects, status = get_projects_for_function(function_name)
    if not projects:
        return

    for project in projects:
        handle_project(project, function_name, status)








def get_sub_projects(gl_group):
    sub_projects = gl_group.projects.list()
    backend, frontend = None, None

    for sub_project in sub_projects:
        directory_name = re.sub("[$@&\-_]", "", sub_project.name).lower()
        if "backend" in directory_name:
            backend = gl.projects.get(sub_project.id)
        elif "frontend" in directory_name:
            frontend = gl.projects.get(sub_project.id)
    
    return backend, frontend


def check_dockerfile(backend, frontend, project_id):
    try:
        backend.files.get(file_path='Dockerfile', ref=gitlab_utils.checkBranch(backend.id))
        frontend.files.get(file_path='Dockerfile', ref=gitlab_utils.checkBranch(frontend.id))

    except Exception:
        logger.error('No Dockerfile found', exc_info=True)
        engine.execute(text(f"UPDATE setup SET setup_status = 'error', error_message = 'No Dockerfile found', timestamp = :timestamp  WHERE ID_Project = :project_id "), project_id=project_id, timestamp=timestamp)
        return False
    return True



def create_new_project(gl_group, project_name, project_id, project_path):
    try:
        return gl.groups.create({'name': project_name, 'path': project_path, 'parent_id': parent_group.id})
    except Exception:
        logger.error(f'forkProject: {project_name} already exists', exc_info=True)
        engine.execute(text("UPDATE setup SET setup_status = 'error', error_message = 'Project name already exists', timestamp = :timestamp  WHERE ID_Project = :project_id "), project_id=project_id, timestamp=timestamp)
        return None


def fork_project(backend, frontend, project_path, new_project, project_id):
    try:
        backend.forks.create({'namespace': group_path+"/"+project_path})
        frontend.forks.create({'namespace': group_path+"/"+project_path})
        engine.execute(text("UPDATE setup SET setup_status = 'pending', timestamp = :timestamp WHERE ID_Project = :project_id "), project_id=project_id, timestamp=timestamp)
        engine.execute(text("UPDATE projects SET ID_GitLab = :gitlab_id WHERE ID_Project = :project_id "), gitlab_id=new_project.id, project_id=project_id)
    except Exception as e:
        logger.error(f"forkProject: Error during forking project: {str(e)}", exc_info=True)


# In order to fork a project, the project needs to be dockerized. The control in place assures that there's a Dockerfile present in the project.
# The project can be arranged in two GitLab groups (backend, frontend), two folders (backend, frontend), or no apparent separation between the two. 
# If project is a group: Check for two the existence of a backend and frontend subproject and if they each contain a Dockerfile
# If the needed Dockerfile(s) are found, fork the project, if not, then the project can't be forked
def forkProject(gl_group, project_id, gitlab_id, project_name):
    project_path = project_name.replace(' ', '_')
    backend, frontend = get_sub_projects(gl_group)

    if not backend or not frontend:
        return

    if not check_dockerfile(backend, frontend, project_id):
        return

    new_project = create_new_project(gl_group, project_name, project_id, project_path)
    if not new_project:
        return
    
    fork_project(backend, frontend, project_path, new_project, project_id)










def create_release_config(project, parent, branch_name, project_id):
    try:
        with open('merge/release.config.js', 'r') as file:
            release_config_content = file.read()

        project.files.create({
            'file_path': parent+'release.config.js',
            'branch': branch_name,
            'content': release_config_content,
            'commit_message': 'build: add the release.config.js file'
        })
    except Exception:
        engine.execute(text("UPDATE setup SET setup_status = 'error', error_message = 'Project already has release.config.js file', timestamp = :timestamp  WHERE ID_Project = :project_id "), project_id=project_id, timestamp=timestamp)
        logger.error('Project already has release.config.js file', exc_info=True)


    try:
        with open('merge/.gitlab-ci.yml', 'r') as file:
            gitlab_ci_content = file.read()

        project.files.create({
        'file_path': parent+'.gitlab-ci.yml',
        'branch': branch_name,
        'content': gitlab_ci_content,
        'commit_message': 'fix: add the .gitlab-ci.yml file'
        })
    except Exception:
        engine.execute(text("UPDATE setup SET setup_status = 'error', error_message = 'Project already has .gitlab-ci.yml file', timestamp = :timestamp  WHERE ID_Project = :project_id "), project_id=project_id, timestamp=timestamp)
        logger.error('Project already has .gitlab-ci.yml file', exc_info=True)



# Function that prepares the project to be released so that a Docker image can be created automatically on GitLab
# Firstly checks whether the project is a node app, if yes insert dependencies and generate a new package-lock.json. Push the changes to GitLab
# Lastly insert a 
def loadProject(gitlab_id, project_id_db):
    project = gl.projects.get(gitlab_id)
    branch_name = gitlab_utils.checkBranch(gitlab_id)
    #groups = project.groups.list()
    parent = ''
    create_release_config(project, parent, branch_name, project_id_db)
    setup_status = engine.execute(text("SELECT setup_status FROM setup WHERE ID_Project = :project_id"), project_id=project_id_db).fetchone()['setup_status']
    if setup_status != 'error':       
        engine.execute(text("UPDATE setup SET setup_status = 'building', timestamp = :timestamp WHERE ID_Project = :project_id "), project_id=project_id_db, timestamp=timestamp)