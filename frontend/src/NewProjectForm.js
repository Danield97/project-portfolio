import React, { useState } from 'react';
import Navbar from './Navbar';
import axios from 'axios';
import { Container, Row, Col, Card, Form, FormGroup, FloatingLabel, Button } from 'react-bootstrap';
import Modal from 'react-modal';

function NewProjectForm() {
  const [name, setName] = useState('');
  const [year, setYear] = useState('');
  const [course_name, setCourseName] = useState('');
  const [publicUrl, setPublicUrl] = useState('');
  const [gitlabUrl, setGitlabUrl] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [projects, setProjects] = useState([]);
  const [submitted, setSubmitted] = useState(false);
  const [projectID, setProjectId] = useState('');
  const [b_port, setBackendPort] = useState('');
  const [f_port, setFrontendPort] = useState('');
  const [env_var, setEnvVar] = useState('');
  const [isPublic, setIsPublic] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    try {
      const response = await axios.post(process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects', {
        name: name,
        course_name: course_name,
        year: year,
        publicUrl: publicUrl,
        gitlabUrl: gitlabUrl,
        projectID: projectID,
        b_port: b_port,
        f_port: f_port,
        env_var: env_var,
        isPublic: isPublic
      });
  
      if (response.status === 201) {
        // Reset the form fields after the project has been added
        setName('');
        setYear('');
        setCourseName('');
        setPublicUrl('');
        setGitlabUrl('');
        setSubmitted(true);
        setProjectId('');
        setBackendPort('');
        setFrontendPort('');
        setEnvVar('');
        setErrorMessage('');
      }
    } catch (error) {
      if (error.response && error.response.status === 441) {
        setErrorMessage(error.response.data.message);
      } else {
        console.error(error);
      }
    }
  }

  async function searchProjects() {
    const response = await axios.get(process.env.REACT_APP_API_URL + ':' + process.env.REACT_APP_BACKEND_PORT + '/projects?q=' + searchQuery);
    setProjects(response.data);
  }

  const SuccessMessage = ({submitted}) => {
    return submitted ? <p>Project submitted successfully!</p> : null
  }

  function toggleModal() {
    setIsModalOpen(!isModalOpen);
  }

  function FieldInfo({ fieldName, fieldDescription }) {
    return (
      <div style={{ marginBottom: '1.5rem'}}>
        <p style={{ fontWeight: 'bold', fontSize: '15px', marginBottom: '0.5rem' }}>{fieldName}:</p>
        <p style={{ marginLeft: '1vw', fontSize: '16px', lineHeight: '1.5', maxWidth: '90%' }}>{fieldDescription}</p>
      </div>
    );
  }
  

  function Manual() {
    return (
      <div className='container justify-content-left'>
        <h1 style={{fontWeight: 'bold', marginLeft: '-1vw' }}>Manual</h1>
        <p style={{marginLeft: '-1vw' }}>
        To add a project, please follow the steps below. If your project is not public, all three steps are necessary. However, if your project is public, only the first two steps are required.
        </p>
        <h3 style={{fontWeight: 'bold', marginBottom: '10px', marginTop: '50px', marginLeft: '-1vw' }}>Step 1: </h3>
        <p>
          Fill out the form with your project's information.
        </p>
        <div style={{ display: 'flex', flexDirection: 'column' }}>
          <FieldInfo
            fieldName="Project Name"
            fieldDescription="Enter a unique name for your project. This will be used to identify your project in the system."
          />
          <FieldInfo
            fieldName="Course Name"
            fieldDescription="Enter the name of the course that the project is associated with."
          />
          <FieldInfo
            fieldName="Year"
            fieldDescription="Enter the academic year during which the project was completed."
          />
          <h3 style={{fontWeight: 'bold', marginBottom: '10px', marginTop: '50px', marginLeft: '-1vw' }}>Step 2: </h3>
          <p>
            Go to GitLab and navigate to your GitLab project, containing your backend and frontend projects. Copy your Group ID and the URL address from the browser.
          </p>
          <FieldInfo
            fieldName="Group ID"
            fieldDescription="Enter the GitLab Group ID of your project."
          />
          <FieldInfo
            fieldName="GitLab URL"
            fieldDescription="Enter the full URL of your project on GitLab."
          />
          <FieldInfo
            fieldName="My project is public"
            fieldDescription="Check this box if your project is public. Leave it unchecked if your project is private."
          />
          <FieldInfo
            fieldName="Public URL"
            fieldDescription="Enter the full URL of your project's public web address, if your project is public."
          />

          <h3 style={{fontWeight: 'bold', marginBottom: '10px', marginTop: '50px', marginLeft: '-1vw' }}>Step 3: </h3>
          <p>
            Go to your project and look up your backend and frontend ports. Furthermore, an environmental variable must be used in the frontend to access the backend port. Please enter the name of this variable in the required field.
          </p>
          <FieldInfo
            fieldName="Backend port"
            fieldDescription="Enter the port number on which your project's backend service is running."
          />
          <FieldInfo
            fieldName="Frontend port"
            fieldDescription="Enter the port number on which your project's frontend service is running."
          />
          <FieldInfo
            fieldName="Environmental variable"
            fieldDescription="Enter the name of the environment variable that represents the API URL linking to the backend service, e.g. NG_APP_API_URL. This variable ensures the proper communication between the frontend and backend services. The demo setup makes sure that the variable contains the proper URL to connect to the backend, including the web domain and the port number, e.g. 10.25.00.00:1144"
          />
        </div>
      </div>
    );
  }

  

  return (
    <>
    <Navbar searchQuery={searchQuery} setSearchQuery={setSearchQuery} searchProjects={searchProjects} />
    <Container style={{marginBottom: "50px"}}>
      <div style={{ display: 'flex', justifyContent: 'space-between', paddingLeft: '10vw', textAlign: 'left', marginTop: "20px", marginBottom: "40px" }}>
              <h1 >Add project</h1>
              <button
                onClick={toggleModal}
                style={{
                  backgroundColor: '#6E25D9',
                  border: 'none',
                  color: 'white',
                  textAlign: 'center',
                  textDecoration: 'none',
                  fontSize: '16px',
                  padding: '10px 24px',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  marginRight: '10vw'
                }}
              >
                Show Manual
              </button>
            </div>
      <Row>
        <Col style={{paddingLeft: '10vw', paddingRight: '10vw'}} xs={12}>
          <Card>
            <Card.Body >
              <Form onSubmit={handleSubmit}>
                <FormGroup>
                  <FloatingLabel controlId="floatingName" label="Project Name:" style={{paddingBottom: '2vw' }}>
                  <Form.Control type="text" value={name} onChange={e => setName(e.target.value)} pattern=".{2,128}" required 
                  title="Name should be between 2 and 128 characters"
                  onInvalid={e => {
                    e.target.setCustomValidity("Name should be between 2 and 128 characters")
                    }}
                  onInput={e => {
                    e.target.setCustomValidity("")
                    }} 
                  />
                  </FloatingLabel>
                </FormGroup>
                <FormGroup>
                <FloatingLabel controlId="floatingCourseName" label="Course name:" style={{paddingBottom: '2vw' }}>
                  <Form.Control as="select" value={course_name} onChange={e => setCourseName(e.target.value)}>
                    <option value="" disabled>Please select a course</option>
                    <option value="Projet Transversal I">Projet Transversal I</option>
                    <option value="Projet Transversal II">Projet Transversal II</option>
                  </Form.Control>
                </FloatingLabel>
                </FormGroup>
                <FormGroup>
                  <FloatingLabel controlId="floatingYear" label="Year:" style={{paddingBottom: '2vw' }}>
                    <Form.Control type="text" value={year} onChange={e => setYear(e.target.value)} pattern="\d{4}" required isInvalid={year && !(year.length === 4 && Number.isInteger(parseInt(year, 10)))}
                    title="Year should be a 4 digit number" 
                    onInvalid={e => {
                    e.target.setCustomValidity("Year should be a 4 digit number")
                    }} 
                    onInput={e => {
                    e.target.setCustomValidity("")
                    }} 
                    />
                  <Form.Control.Feedback type="invalid">Please enter 4 numbers</Form.Control.Feedback>
                  </FloatingLabel>
                </FormGroup>
                <FormGroup>
                <FloatingLabel controlId="floatingId" label="Group ID:" style={{paddingBottom: '2vw' }}>
                    <Form.Control type="text" value={projectID} onChange={e => setProjectId(e.target.value)} pattern="\d{4,5}" required isInvalid={projectID && !( projectID.match(/^\d{4,5}$/) )}
                    title="The ID should be at least 4 digits" 
                    onInvalid={e => {
                    e.target.setCustomValidity("The ID should be at least 4 digits")
                    }} 
                    onInput={e => {
                    e.target.setCustomValidity("")
                    }} 
                    /> 
                    <Form.Control.Feedback type="invalid">Please enter a number with 4 or 5 digits</Form.Control.Feedback>
                    <Form.Text style={{paddingLeft: '10px'}} className="text-muted">Please put the GitLab ID of your project</Form.Text>
                  </FloatingLabel>
                <FloatingLabel controlId="floatingUrl" label="GitLab URL:" style={{paddingBottom: '2vw' }}>
                  <Form.Control type="text" value={gitlabUrl} onChange={e => {
                    setGitlabUrl(e.target.value);
                  }} pattern="https?://gitlab.unige.ch.+" required isInvalid={gitlabUrl && !gitlabUrl.match(/https?:\/\/gitlab.unige.ch.+/)} />
                  <Form.Control.Feedback type="invalid">Please enter a valid URL</Form.Control.Feedback>
                  <Form.Text style={{paddingLeft: '10px'}} className="text-muted">Please start with https://gitlab.unige.ch</Form.Text>
                </FloatingLabel>

                <FormGroup style={{marginLeft: '1vw'}}>
                    <Form.Check style={{paddingBottom: '50px'}}
                      type="checkbox"
                      id="customCheck"
                      label="My project is public"
                      checked={isPublic}
                      onChange={e => setIsPublic(e.target.checked)}
                    />
                  </FormGroup>

                  {isPublic && (
                  <FloatingLabel controlId="floatingUrl" label="Public URL:" style={{paddingBottom: '2vw' }}>
                  <Form.Control type="text" value={publicUrl} onChange={e => {
                    setPublicUrl(e.target.value);
                  }} pattern="https?://.+" required isInvalid={publicUrl && !publicUrl.match(/https?:\/\/.+/)} />
                  <Form.Control.Feedback type="invalid">Please enter a valid URL</Form.Control.Feedback>
                  <Form.Text style={{paddingLeft: '10px'}} className="text-muted">Please start with http:// or https://</Form.Text>
                  </FloatingLabel>
                  )}
                  
                 {!isPublic && (
                  <FloatingLabel controlId="floatingId" label="Backend port:" style={{paddingBottom: '2vw' }}>
                    <Form.Control type="text" value={b_port} onChange={e => setBackendPort(e.target.value)} pattern="\d{4}" required isInvalid={b_port && !( b_port.match(/^\d{4}$/) )}
                    title="The ID should be at least 4 digits" 
                    onInvalid={e => {
                    e.target.setCustomValidity("The port number should be at least 4 digits")
                    }} 
                    onInput={e => {
                    e.target.setCustomValidity("")
                    }} 
                    /> 
                    <Form.Control.Feedback type="invalid">Please enter a number with 4 digits</Form.Control.Feedback>
                    <Form.Text style={{paddingLeft: '10px'}} className="text-muted">Please put the project's frontend port</Form.Text>
                  </FloatingLabel>
                )}

                {!isPublic && (
                  <FloatingLabel controlId="floatingId" label="Frontend port:" style={{paddingBottom: '2vw' }}>
                    <Form.Control type="text" value={f_port} onChange={e => setFrontendPort(e.target.value)} pattern="\d{4}" required isInvalid={f_port && !( f_port.match(/^\d{4}$/) )}
                    title="The ID should be at least 4 digits" 
                    onInvalid={e => {
                    e.target.setCustomValidity("The port number should be at least 4 digits")
                    }} 
                    onInput={e => {
                    e.target.setCustomValidity("")
                    }} 
                    /> 
                    <Form.Control.Feedback type="invalid">Please enter a number with 4 digits</Form.Control.Feedback>
                    <Form.Text style={{paddingLeft: '10px'}} className="text-muted">Please put the project's frontend port</Form.Text>
                  </FloatingLabel>
                )}

                {!isPublic && (
                  <FloatingLabel controlId="floatingName" label="Environmental variable:" style={{paddingBottom: '2vw' }}>
                  <Form.Control type="text" value={env_var} onChange={e => setEnvVar(e.target.value)} pattern=".{2,30}" required 
                  title="Variable should be between 2 and 30 characters"
                  onInvalid={e => {
                    e.target.setCustomValidity("Variable should be between 2 and 30 characters")
                    }}
                  onInput={e => {
                    e.target.setCustomValidity("")
                    }} 
                  />
                  <Form.Text style={{paddingLeft: '10px'}} className="text-muted">Please put the variable that stocks the backend port, allowing the frontend to communicate with the backend</Form.Text>
                  </FloatingLabel>
                )}
                
                </FormGroup>

                <div className='container justify-content-center' style={{textAlign: 'center', color: 'green'}}>
                  <SuccessMessage submitted={submitted}/>
                  {errorMessage && <p style={{ color: 'red' }}>{errorMessage}</p>}
                  <Button variant="primary" type="submit">Add project</Button> 
                  
                </div>
              </Form>
            </Card.Body>
          </Card>
        </Col>
      </Row>
</Container>


<Modal
  isOpen={isModalOpen}
  onRequestClose={toggleModal}
  contentLabel="Manual"
  style={{
    overlay: { backgroundColor: 'rgba(0, 0, 0, 0.5)' },
    content: {
      backgroundColor: 'white',
      padding: '20px',
      width: '45vw',
      height: '80%',
      top: '50%',
      left: '50%',
      transform: 'translate(-50%, -50%)',
    },
  }}
>
  <Manual />

</Modal>


</>
  );
}

export default NewProjectForm;