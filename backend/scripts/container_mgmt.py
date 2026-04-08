import docker, pytz, os, logging, datetime, sys
sys.path.append('../')
from scripts import project_utils

def get_docker_image_name(repo_url):
    parts = repo_url.split('/')
    image_name = parts[-1]
    tag = "latest"
    if ':' in image_name:
        image_name, tag = image_name.split(':')
    
    return image_name, tag

def createContainer(project, project_id):
    client = docker.from_env(timeout=300)
    repositories = project.registry_repositories.list()
    service = 'B'

    count = 0  # Initialize the count variable
    
    for repo in reversed(repositories):
        repo_url = "registry.gitlab.unige.ch/" + repo.path
        image_name, tag = get_docker_image_name(repo_url)
        print(f"Image Name: {image_name}, Tag: {tag}")

        # Increment the count for each image
        count += 1
    
    for repo in reversed(repositories):
        if count == 2:
            image = client.images.pull("registry.gitlab.unige.ch/"+repo.path, tag='latest', auth_config=project_utils.docker_gitlab_config)
            result = project_utils.engine.execute(project_utils.text("SELECT ID_Container, Port, Env_var FROM containers WHERE ID_Project = :project_id"), project_id=project_id).fetchall()
            if result is not None:
                if service == 'B':
                    container_id, port, Env_var = result[0]
                else:
                    container_id, port, Env_var = result[1]
                port_host = os.environ.get('Ports_demo') + container_id
                env_variables = {
                    Env_var: os.environ.get('API_URL')+':'+str(port_host-1)+'/'
                }
                container = create_docker_container(client, image.id, repo.name, port, port_host, env_variables)
                image_name = 'registry.gitlab.unige.ch/' + repo.path
                update_container_info(project_id, container.id, image_name, port_host, service)
                print(f"Created container for repository {repo.path} with ID {container.id}")
                service = 'F'
                update_setup_status(project_id)

def handle_image_pull_error(project_id):
    project_utils.engine.execute(project_utils.text("UPDATE setup SET setup_status = 'error', error_message = 'Project has no docker image', timestamp = :timestamp  WHERE ID_Project = :project_id "), project_id=project_id, timestamp=project_utils.timestamp)
    project_utils.logger.error('Project has no docker image', exc_info=True)

def create_docker_container(client, image_id, name, port, port_host, env_variables):
    return client.containers.create(
        image=image_id,
        name=name,
        ports={str(port) + '/tcp': str(port_host)},
        environment=env_variables
    )

def update_container_info(project_id, container_id, image_name, port_host, service):
    project_utils.engine.execute(project_utils.text("UPDATE containers SET NAME_Container = :container_id, NAME_Image = :image_name, Port_host = :port_host, Running = :new_status WHERE ID_Project = :project_id AND Service = :service"), project_id=project_id, port_host=port_host, container_id=container_id, image_name=image_name, service=service, new_status=0)

def update_setup_status(project_id):
    project_utils.engine.execute(project_utils.text("UPDATE setup SET setup_status = 'success', timestamp = :timestamp WHERE ID_Project = :project_id "), project_id=project_id, timestamp=project_utils.timestamp)










def stopContainer():
    client = docker.from_env(timeout=300)

    containers = client.containers.list()

    max_demo_time = 1


    for container in containers:
        start_time_str = container.attrs['State']['StartedAt'][:-4]  # Remove timezone offset
        start_time = datetime.datetime.strptime(start_time_str, '%Y-%m-%dT%H:%M:%S.%f')
        start_time = pytz.utc.localize(start_time)  # Add timezone info
        age = datetime.datetime.now(pytz.utc) - start_time  # Use UTC time for comparison
        if age > datetime.timedelta(minutes=max_demo_time):
            container.stop()
            try:
                project_id = project_utils.engine.execute(project_utils.text("SELECT ID_Project FROM containers WHERE NAME_Container = :container_id"), container_id=container.id).fetchone()['ID_Project']
                project_utils.engine.execute(project_utils.text("UPDATE containers SET Running = :new_status WHERE ID_Project = :project_id"), project_id=project_id, new_status=0)
            except Exception as e:
                logging.error("Error occured while trying to update container status: %s", e)  
        
    running_containers = [container.id for container in containers if container.status == 'running']

    results = project_utils.engine.execute(project_utils.text("SELECT ID_Project, NAME_Container FROM containers WHERE Running = :running"), running=1).fetchall()

    for row in results:
        container_id = row["NAME_Container"]
        project_id = row["ID_Project"]
        if container_id not in running_containers:
            project_utils.engine.execute(project_utils.text("UPDATE containers SET Running = :running WHERE ID_Project = :project_id"), running=0, project_id=project_id)