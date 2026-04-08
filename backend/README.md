# Portfolio backend

## Description

This project aims to offer a platform to enable the CUI students to publish their interdisciplinary projects to publish the results of their interdisciplinary projects, as well as to maintain track of project details and grant access to a demo. This will better illustrate what the students do there, resulting in more visibility of the centre’s bachelor program and its overall profession

## Getting Started

### Installing

* Go to the directory folder
* Run the following docker command :

```
docker build -t portfolio-b .
```

### Executing program

* Wait until the docker image is built
* Run the following docker command :

```
docker run -p 5000:5000 portfolio-b
```

### Environmental variables

* API_URL
* BACKEND_PORT
* GL_token
* GL_username
* path_id
* group_path
* SEMANTIC_RELEASE_TOKEN


### Environment

* Linux alpine:3.14
* Python 3.10.9
* Pip 22.3.1

### Dependencies

* Flask 1.1.4
* Flask-Cors 3.0.10
* mysql-connector-python 8.0.31
* sqlalchemy 1.4.45
* docker 2.0.0
* python-gitlab 3.13.0 
* pynpm 0.1.2
* python-dotenv 0.20.0
* markupsafe 2.0.1
* pytz 2021.3
