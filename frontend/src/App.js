import React, { useEffect, useState, useCallback } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { Card, Container, Row, Col } from 'react-bootstrap';
import 'bootstrap/dist/css/bootstrap.css';
import Navbar from './Navbar';
import ProjectDetail from './ProjectDetail';
import NewProjectForm from './NewProjectForm';
import { Switch, Route } from 'react-router-dom';
import { useLocation } from "react-router-dom";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faCaretUp, faCaretDown } from '@fortawesome/free-solid-svg-icons'

function App() {
  const [projects, setProjects] = useState([]);
  const [sortBy, setSortBy] = useState('name'); // Default sort by name
  const [sortOrder, setSortOrder] = useState('asc'); // Default sort order is ascending
  const [searchQuery, setSearchQuery] = useState('');
  
  const location = useLocation();
  useEffect(() => {
    document.body.style.backgroundColor = "#f8f9f9";
  }, []);

  useEffect(() => {
    async function fetchData() {
      const response = await axios.get(
        process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects?sortBy=' + sortBy + '&sortOrder=' + sortOrder
    );
    
      setProjects(response.data);
    }
    fetchData();
  }, [sortBy, sortOrder]);

  function handleSortByChange(e) {
    setSortBy(e.target.value);
  }

  useEffect(() => {
    async function fetchData() {
      const response = await axios.get(
        process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects?q=' + searchQuery
      );
      setProjects(response.data);
    }
    fetchData();
  }, [searchQuery]);

  const searchProjects = useCallback(async (query, sortBy = "name") => {
    const response = await axios.get(
      process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects?q=' + query + '&sortby=' + sortBy
    );
    setProjects(response.data);
  }, []);
  
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const query = params.get("q");
    if (query) {
      searchProjects(query, sortBy);
    }
  }, [location, searchProjects, sortBy]);


  return (
      <Switch>
        <Route path="/new-project" component={NewProjectForm} />
        <Route path="/projects/:id" component={ProjectDetail} />
      <Route path="/">
      <Navbar searchQuery={searchQuery} setSearchQuery={setSearchQuery} searchProjects={searchProjects} />
      <Container>
      <div className='container justify-content' style={{ textAlign: 'left', fontSize: '40px', fontWeight: 'normal', marginTop: "20px", marginBottom: "40px" }}>
        Project Catalog
      </div>
      <Row className='container justify-content' style={{paddingLeft: '1vw', display: 'flex'}}>
        <Col xs={12} md={1}>
          <select className="custom-select" value={sortBy} onChange={handleSortByChange}>
            <option value="name">Name</option>
            <option value="year">Year</option>
          </select>
        </Col>
        <Col xs={12} md={1}>
          <button className="btn btn-secondary" style={{backgroundColor: '#e9e9ed', color: '#676774', width: '25px', height: '25px', padding: 0, margin: 0}} onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}>
            <FontAwesomeIcon icon={sortOrder === 'asc' ? faCaretDown : faCaretUp} />
          </button>
        </Col>
      </Row>


      <Row style={{paddingLeft: '1vw'}}>
        {projects.map(project => (
          <Col xs={12} md={6} lg={3}>
            <Link to={`/projects/${project.ID_Project}`} style={{ color: 'black', textDecoration: 'none' }}>
              <Card key={project.ID_Project} style={{ margin: '16px 0' }}>
                <Card.Body>
                  <Card.Title>{project.name}</Card.Title>
                  <p>{project.course_name} –– {project.year}</p>
                </Card.Body>
              </Card>
            </Link>
          </Col>
        ))}
      </Row>

          </Container>
        </Route>
      </Switch>
  );
  
    


}

export default App;

