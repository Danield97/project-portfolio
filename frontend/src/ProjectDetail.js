import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Container, Row, Col, Card, Button } from 'react-bootstrap';
import Navbar from './Navbar';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faFilePdf } from '@fortawesome/free-solid-svg-icons';

function ProjectDetail(props) {
  const [project, setProjects] = useState({});
  const projectId = props.match.params.id;
  const [searchQuery, setSearchQuery] = useState('');
  const [demoUrl, setDemoUrl] = useState('');
  const [hasDemo, setHasDemo] = useState(false);
  const [projectDescription, setProjectDescription] = useState({});
  const [projectMembers, setProjectMembers] = useState(false);

  async function searchProjects() {
    const response = await axios.get(process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects?q=' + searchQuery);
    setProjects(response.data);
  }

  async function handleStartDemo() {
    try {
      const response = await axios.post(process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/demo/' + projectId, {});
      setDemoUrl(response.data.demoUrl);
      /*setTimeout(() => {
        
      }, 30000);*/
      window.open(response.data.demoUrl);
    } catch (error) {
      console.error(error);
    }
  }

  useEffect(() => {
    async function fetchData() {
      const response = await axios.get(process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects/' + projectId);
      setProjects(response.data);
      setHasDemo(response.data.hasDemo);
      setProjectDescription(response.data.description)
      setProjectMembers(response.data.projectMembers)
    }
    fetchData();
  }, [projectId]); 

  return (
    <>
    <Navbar searchQuery={searchQuery} setSearchQuery={setSearchQuery} searchProjects={searchProjects}/>
    <Container >
        <>
    <div>
      
    </div>
    <div className='justify-content' style={{ textAlign: 'left', marginTop: "20px", marginLeft: "10vw" }}>
    <div style={{display: 'flex', justifyContent: 'space-between'}}>
    <h1 style={{marginLeft: '-1vw'}}>{project.name}</h1>
    {hasDemo ? (
        <Button onClick={handleStartDemo} style={{marginRight: "10vw"}}>Start Demo</Button>
      ) : (
        <p style={{marginRight: "10vw"}}>No demo available</p>
      )}
    </div>
    <div className='justify-content' style={{  }}>
      <p>{project.course_name} –– {project.year}</p>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <p>{projectMembers}</p>
        <a href={project.pdf_url} target="_blank" rel="noopener noreferrer" style={{ textDecoration: 'none' }}>
          <button style={{ background: 'none', border: 'none', color: 'blue', cursor: 'pointer', textAlign: 'left', marginRight: "10vw" }}>
            <FontAwesomeIcon icon={faFilePdf} /> Report
          </button>
        </a>
      </div>

      
      </div>
    </div>

      <div style={{ textAlign: 'left', fontWeight: 'normal', marginBottom: "20px",marginLeft: "10px" }}>
      </div>
      
      <Row>
        <Col style={{paddingLeft: '10vw', paddingRight: '10vw'}} xs={12}>
        
          <Card style={{marginBottom: '50px'}}>
            <Card.Body>
            <div style={{ paddingLeft: '0.2vw', hyphens: 'auto'}}>
              <Card.Text>{project.description && projectDescription.split("\n").map((line, index) => <p key={index}>{line}</p>)}</Card.Text>
            </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
      </>
      
    </Container>
    </>
    
  );
}

export default ProjectDetail;
