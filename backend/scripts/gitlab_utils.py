import sys
sys.path.append('../')
from scripts import project_utils

# Function to check if the main branch of the project is called either 'master' or 'main'
def checkBranch(gitlab_id):
    gl_project = project_utils.gl.projects.get(gitlab_id)
    
    branch_name = None
    if gl_project.default_branch in ['master', 'main']:
        branch_name = gl_project.default_branch
    else:
        branches = gl_project.branches.list()
        for branch in branches:
            if branch.name == 'master' or branch.name == 'main':
                branch_name = branch.name
                break
    return branch_name


def fetchGitlabData(gitlab_id):
    group = project_utils.gl.groups.get(gitlab_id)

    projects = group.projects.list(all=True)

    name_list = []

    if projects:
        gl_project = project_utils.gl.projects.get(projects[0].id)
        original_project_id = gl_project.forked_from_project['id'] if gl_project.forked_from_project else None

        if original_project_id:
            original_project = project_utils.gl.projects.get(original_project_id)
            project_members = original_project.members_all.list(get_all=True)
        else:
            project_members = gl_project.members_all.list(get_all=True)
            
    
        for member in project_members:
            user = project_utils.gl.users.get(member.id)
            if user.username not in project_utils.hide_names:
                name_list.append(f"{user.name}")
    
    names_string = str(', '.join(name_list))
    description = gl_project.description if projects else None


    return names_string, description




def createPdfUrl(gitlab_id):
    group = project_utils.gl.groups.get(gitlab_id)
    projects = group.projects.list(all=True)
    download_file_url = ''
    for project in projects:
        gl_project = project_utils.gl.projects.get(project.id) 
        try:
            items = gl_project.repository_tree(path='', ref=checkBranch(gl_project.id))
            files = [item['path'] for item in items if item['type'] == 'blob']
            report_pdf = next((file for file in files if 'report' in file.lower() and file.lower().endswith('.pdf')), None)
            if report_pdf:
                download_file_url = f"{project_utils.web_domain}/{gl_project.namespace['full_path']}/{(gl_project.name).replace('-','')}/-/raw/{checkBranch(gl_project.id)}/{report_pdf}?content-disposition=attachment"
                break
        except Exception:
            project_utils.logger.error("Project doesn't have a report", exc_info=True)

    return download_file_url