# Project Portfolio Platform

A web application that enables CUI (Computer Science Center) students to publish and showcase their interdisciplinary projects, track project details, and provide access to interactive demos.

## Overview

The Project Portfolio Platform is designed to increase visibility of the CUI bachelor program by giving students a centralized platform to present their work. The application features a React frontend for browsing and searching projects, and a Python Flask backend with Docker integration for managing containerized project demos.

## Features

- **Project Catalog**: Browse and search interdisciplinary student projects
- **Project Details**: View comprehensive project information including descriptions, contributors, and metadata
- **Docker Integration**: Automatically deploy and manage containerized project demos
- **GitLab Integration**: Sync project data with GitLab repositories
- **Responsive UI**: Clean, modern interface built with React and Bootstrap
- **Search & Filtering**: Advanced search capabilities with sorting options
- **Database Management**: MySQL backend for persistent data storage

## Project Structure

```
project-portfolio/
├── backend/                # Flask REST API and project management
│   ├── server.py           # Main Flask application
│   ├── scripts/            # Project and container management utilities
│   ├── tests/              # Backend unit tests
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile          # Backend Docker configuration
│   └── docker-compose.yml
├── frontend/               # React web application
│   ├── src/                # React components and pages
│   ├── public/             # Static assets
│   ├── package.json        # Node.js dependencies
│   ├── Dockerfile          # Frontend Docker configuration
│   └── README.md
└── README.md               # This file
```

## Technology Stack

### Backend
- **Framework**: Flask 1.1.4
- **Language**: Python 3.10.9
- **Database**: MySQL
- **ORM**: SQLAlchemy 1.4.45
- **Containerization**: Docker 2.0.0
- **Integration**: python-gitlab 3.13.0
- **Environment**: Linux Alpine 3.14

### Frontend
- **Framework**: React 18.2.0
- **Routing**: React Router DOM 5.3.4
- **HTTP Client**: Axios 1.2.1
- **Styling**: Bootstrap 5.2.3, React Bootstrap 2.7.0
- **Icons**: FontAwesome 6.2.1
- **Testing**: React Testing Library
- **Environment**: Node 16-Alpine

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Node.js 16+ (for local frontend development)
- Python 3.10+ (for local backend development)
- MySQL server

### Quick Start with Docker Compose

1. **Clone the repository**
   ```bash
   git clone https://github.com/Danield97/project-portfolio.git
   cd project-portfolio
   ```

2. **Set up environment variables**
   
   Create a `.env` file in each directory with the following variables:
   ```
   # Backend
   API_URL=http://localhost:5000
   BACKEND_PORT=5000
   GL_token=<your-gitlab-token>
   GL_username=<your-gitlab-username>
   path_id=<gitlab-path-id>
   group_path=<gitlab-group-path>
   SEMANTIC_RELEASE_TOKEN=<token>
   
   # Frontend
   REACT_APP_API_URL=http://localhost:5000
   REACT_APP_BACKEND_PORT=5000
   REACT_APP_FRONTEND_PORT=3000
   ```

3. **Run with Docker Compose**
   ```bash
   docker-compose up
   ```

   The application will be available at:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

### Running Services Individually

#### Backend Service

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Build Docker image**
   ```bash
   docker build -t portfolio-b .
   ```

3. **Run backend container**
   ```bash
   docker run -p 5000:5000 portfolio-b
   ```

#### Frontend Service

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Build Docker image**
   ```bash
   docker build -t portfolio-f .
   ```

3. **Run frontend container**
   ```bash
   docker run -p 3000:3000 portfolio-f
   ```

### Local Development Setup

#### Backend

```bash
cd backend
pip install -r requirements.txt
python server.py
```

#### Frontend

```bash
cd frontend
npm install
npm start
```

## API Endpoints

### Projects
- `GET /projects` - Retrieve all projects with optional filtering and sorting
  - Query parameters: `q` (search), `sortBy` (field), `sortOrder` (asc/desc)

## Environment Variables

### Backend Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `API_URL` | Backend API URL | Yes |
| `BACKEND_PORT` | Port for Flask server | Yes |
| `GL_token` | GitLab API token | Yes |
| `GL_username` | GitLab username | Yes |
| `path_id` | GitLab project path ID | Yes |
| `group_path` | GitLab group path | Yes |
| `SEMANTIC_RELEASE_TOKEN` | Token for semantic releases | Optional |

### Frontend Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `REACT_APP_API_URL` | Backend API URL | Yes |
| `REACT_APP_BACKEND_PORT` | Backend port | Yes |
| `REACT_APP_FRONTEND_PORT` | Frontend port | Yes |

## Testing

### Backend Tests

```bash
cd backend
pytest tests/
```

Available test files:
- `test_server.py` - Flask server tests
- `test_project_utils.py` - Project utility tests
- `test_container_mgmt.py` - Container management tests
- `test_gitlab_utils.py` - GitLab integration tests

### Frontend Tests

```bash
cd frontend
npm test
```

## Scripts and Utilities

### Backend Scripts

Located in `backend/scripts/`:

- `container_mgmt.py` - Manage Docker containers for projects
- `createContainer.py` - Create new project containers
- `stopContainer.py` - Stop running containers
- `forkProject.py` - Fork projects from GitLab
- `loadProject.py` - Load project data
- `gitlab_utils.py` - GitLab API utilities
- `project_utils.py` - General project utilities
- `merge/` - Release merge configurations

## Architecture

```
┌─────────────────────────────────────────┐
│         Frontend (React)                 │
│   - Project Browse/Search               │
│   - Project Details View                │
│   - Responsive UI                       │
└────────────────┬────────────────────────┘
                 │ Axios
                 ▼
┌─────────────────────────────────────────┐
│      Backend (Flask API)                │
│   - /projects endpoint                  │
│   - SearchSort/Filter Logic             │
│   - Docker Management                   │
│   - GitLab Integration                  │
└────────────────┬────────────────────────┘
                 │
      ┌──────────┴──────────┐
      ▼                     ▼
┌──────────────┐     ┌────────────────┐
│   MySQL DB   │     │ Docker Engine  │
│   Projects   │     │ Containers     │
└──────────────┘     └────────────────┘
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Submit a pull request

## Docker Deployment

Both services are containerized and can be deployed using Docker or Docker Compose:

- Backend runs on Alpine Linux 3.14 with Python 3.10.9
- Frontend runs on Node 16-Alpine

See individual `Dockerfile` in each service directory for custom configurations.

## Database

The application uses MySQL for data persistence. Projects are stored with metadata including:
- Project name
- Year
- Description
- Contributors
- Demo container information

## Troubleshooting

### Port Already in Use
- Backend (5000): `docker kill $(docker ps -q --filter ancestor=portfolio-b)`
- Frontend (3000): `docker kill $(docker ps -q --filter ancestor=portfolio-f)`

### Database Connection Issues
Ensure MySQL is running and environment variables are correctly configured.

### GitLab Integration Issues
Verify GitLab token, username, and path configurations in environment variables.

