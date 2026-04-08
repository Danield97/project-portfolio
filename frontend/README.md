# Portfolio frontend

## Description

This project aims to offer a platform to enable the CUI students to publish their interdisciplinary projects to publish the results of their interdisciplinary projects, as well as to maintain track of project details and grant access to a demo. This will better illustrate what the students do there, resulting in more visibility of the centre’s bachelor program and its overall profession.

## Getting Started

### Installing

* Go to the directory folder
* Run the following docker command :

```
docker build -t portfolio-f .
```


### Executing program

* Wait until the docker image is built
* Run the following docker command :

```
docker run -p 3000:3000 portfolio-f
```


### Environmental variables

* REACT_APP_API_URL
* REACT_APP_BACKEND_PORT
* REACT_APP_FRONTEND_PORT


### Environment

* Linux alpine:3.14
* node:16-alpine


### Dependencies

* "@fortawesome/fontawesome-svg-core": "^6.2.1",
* "@fortawesome/free-solid-svg-icons": "^6.2.1",
* "@fortawesome/react-fontawesome": "^0.2.0",
* "@testing-library/jest-dom": "^5.16.5",
* "@testing-library/react": "^13.4.0",
* "@testing-library/user-event": "^13.5.0",
* "axios": "^1.2.1",
* "bootstrap": "^5.2.3",
* "cors": "^2.8.5",
* "dotenv": "^16.0.3",
* "react": "^18.2.0",
* "react-bootstrap": "^2.7.0",
* "react-dom": "^18.2.0",
* "react-router-dom": "^5.3.4",
* "react-scripts": "5.0.1",
* "react-text-parser": "^0.0.1",
* "wait-for-it": "^1.0.0",
* "web-vitals": "^2.1.4"
