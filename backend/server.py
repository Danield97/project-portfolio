from flask import Flask, jsonify, request
from sqlalchemy import create_engine, text
from flask_cors import CORS
import docker
import os
from config import DATABASE_CONFIG
from dotenv import load_dotenv
load_dotenv(dotenv_path='.env')
from scripts.gitlab_utils import fetchGitlabData, createPdfUrl

DATABASE_URI = f"mysql+mysqlconnector://{DATABASE_CONFIG['user']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}/{DATABASE_CONFIG['database']}"

app = Flask(__name__)
CORS(app)
client = docker.from_env()
web_domain = os.environ.get('web_domain')

engine = create_engine(DATABASE_URI)


def fetch_projects(q, sort_by, sort_order):
    if not sort_by:
        sort_by = 'name'
    if not sort_order:
        sort_order = 'asc'

    if q:
        if sort_by == 'name':
            result = engine.execute(text(f'SELECT * FROM projects WHERE name LIKE :q ORDER BY name {sort_order}'), q='%' + q + '%').fetchall()
        elif sort_by == 'year':
            result = engine.execute(text(f'SELECT * FROM projects WHERE name LIKE :q ORDER BY year {sort_order}'), q='%' + q + '%').fetchall()
    else:
        result = engine.execute(text(f'SELECT * FROM projects ORDER BY {sort_by} {sort_order}')).fetchall()
    return [dict(row) for row in result]

#Project catalog / project search
@app.route('/projects')
def get_projects():
    q = request.args.get('q')
    sort_by = request.args.get('sortBy')
    sort_order = request.args.get('sortOrder')
    projects = fetch_projects(q, sort_by, sort_order)
    return jsonify(projects)








def fetch_project(project_id):
    try:
        setup = engine.execute(text('SELECT setup_status FROM setup WHERE ID_Project = :project_id'), project_id=project_id).fetchone()['setup_status']
    except Exception:
        pass

    result = engine.execute(text('SELECT * FROM urls WHERE ID_Project = :project_id'), project_id=project_id).fetchone()
    url = result['public_url']
    hasDemo = False
    if url and url != '':
        hasDemo = True
    try:
        if (setup == 'success'):
            hasDemo = True
    except Exception:
        pass

    result = engine.execute(text('SELECT projects.*, urls.* FROM projects INNER JOIN urls ON projects.ID_Project = urls.ID_Project WHERE projects.ID_Project = :project_id'), project_id=project_id).fetchone()
    return result, hasDemo

#Project details
@app.route('/projects/<int:project_id>')
def get_project(project_id):
    result, hasDemo = fetch_project(project_id)
    if result:
        projectMembers, description = fetchGitlabData(result['ID_GitLab'])
        return jsonify(dict(result, hasDemo=hasDemo, projectMembers=projectMembers, description=description))
    else:
        return jsonify({'error': 'Project not found'}), 404








def insert_into_projects(name, year, course_name, project_id, pdf_url):
    query = text('INSERT INTO projects (name, year, course_name, ID_GitLab) VALUES (:name, :year, :course_name, :project_id)')
    return engine.execute(query, name=name, year=year, course_name=course_name, project_id=project_id, pdf_url=pdf_url)

def insert_into_urls(inserted_id, gitlab_url, public_url, pdf_url):
    query = text('INSERT INTO urls (ID_Project, gitlab_url, public_url, pdf_url) VALUES (:inserted_id, :gitlab_url, :public_url, :pdf_url)')
    return engine.execute(query, inserted_id=inserted_id, gitlab_url=gitlab_url, public_url=public_url, pdf_url=pdf_url)

def insert_into_setup(inserted_id):
    query = text('INSERT INTO setup (ID_Project, setup_status) VALUES (:inserted_id, :setup_status)')
    return engine.execute(query, inserted_id=inserted_id, setup_status='Scheduled')

def insert_into_containers(inserted_id, port_list, env_var):
    for i, port in enumerate(port_list):
        service = 'B' if i == 0 else 'F'
        query = text('INSERT INTO containers (ID_Project, Service, Port, Env_var) VALUES (:inserted_id, :service, :current_port, :env_var)')
        result = engine.execute(query, inserted_id=inserted_id, service=service, current_port=port, env_var=env_var)

def create_project_in_db(data):
    name = data.get('name')
    year = data.get('year')
    course_name = data.get('course_name')
    public_url = data.get('publicUrl')
    gitlab_url = data.get('gitlabUrl')
    project_id = data.get('projectID')
    port_list = [data.get('b_port'), data.get('f_port')]
    env_var = data.get('env_var')
    is_public = data.get('isPublic')
    result = engine.execute(text('SELECT * FROM projects WHERE name = :name'), name=name)

    if result.rowcount != 0:
        return None, 'Another project with the same name already exists!'

    if project_id:
        try:
            pdf_url = createPdfUrl(project_id)
        except Exception:
            return None, 'Failed to create PDF URL'

        if 'gitlab' in pdf_url:
            result = insert_into_projects(name, year, course_name, project_id, pdf_url)
            query = text('SELECT ID_Project FROM projects ORDER BY ID_Project DESC LIMIT 1;')
            inserted_id = engine.execute(query).fetchone()['ID_Project']

            result = insert_into_urls(inserted_id, gitlab_url, public_url, pdf_url)
            
            if not is_public:
                result = insert_into_setup(inserted_id)
                insert_into_containers(inserted_id, port_list, env_var)
        else:
            return None, "Project doesn't have a report"
    
    if result.rowcount == 0:
        return None, 'Failed to create project'

    return result, "Project added successfully"

#Add project
@app.route('/projects', methods=['POST'])
def create_project():
    data = request.get_json()
    result, status = create_project_in_db(data)
    if status != "Project added successfully":
        return jsonify({'error': status}), 443
    elif result.rowcount == 0:
        return jsonify({'error': 'Failed to create project'}), 442
    else:
        return jsonify({"message": "Project added successfully"}), 201








# Define function for extracting project details from the database
def fetch_project_details(project_id):
    # Fetch the project details from the database
    results = engine.execute(text('SELECT * FROM containers WHERE ID_Project = :project_id'), project_id=project_id).fetchall()
    # Fetch the project URL
    url = engine.execute(text('SELECT public_url FROM urls WHERE ID_Project = :project_id'), project_id=project_id).fetchone()['public_url']
    
    return results, url

# Define function for starting the containers
def start_containers(client, backend, frontend):
    client.containers.get(backend['NAME_Container']).start()
    client.containers.get(frontend['NAME_Container']).start()

# Define function for updating the container status in the database
def update_container_status(status, backend, frontend):
    query = text('UPDATE containers SET Running = :status WHERE NAME_Container = :id_container')
    # Update the Running column for backend container
    engine.execute(query, status=status, id_container=backend['NAME_Container'])

    # Update the Running column for frontend container
    engine.execute(query, status=status, id_container=frontend['NAME_Container'])

# Start a demo
@app.route('/demo/<int:project_id>', methods=['POST'])
def start_demo(project_id):
    results, url = fetch_project_details(project_id)
    
    if url:
        print(url)
        return jsonify({'demoUrl': url})

    else:
        backend = None
        frontend = None
        for result in results:
            if result['Service'] == 'B':
                backend = result
            elif result['Service'] == 'F':
                frontend = result

        if not backend or not frontend:
            return jsonify({'error': 'Project not found'}), 403

        # Run containers only if they're not already running
        if backend['Running'] == 1 or frontend['Running'] == 1:
            return jsonify({'error': 'Demo is already running'}), 401
        else:
            start_containers(client, backend, frontend)
            update_container_status(1, backend, frontend)

            host = os.environ.get('API_URL')
            port = frontend['Port_host']
            url = f"{host}:{port}"
            #subprocess.run([sys.executable, "./wait-for-it", "-t", "30", url])

        return jsonify({'demoUrl': url})

if __name__ == '__main__':
    app.run(host=os.environ.get('API_URL'), port=os.environ.get('BACKEND_PORT'), debug=True)
