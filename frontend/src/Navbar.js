import React from 'react';
import { Nav } from 'react-bootstrap';
import Search from './Search';
import cuiSvg from './cui.svg';

function Navbar({searchQuery, setSearchQuery, searchProjects}) {
  return (
      <Nav style={{backgroundColor: '#75be86', width: '100%'}}>
        <div className='container justify-content' style={{ alignItems: 'center', display: 'flex', paddingTop: '20px', paddingBottom: '20px'}}>
          <img src = {cuiSvg} style={{ width: '40px', height: '40px', display: 'inline-block' }} alt="CUI-UNIGE" />
          <Nav.Link href="/" style={{fontWeight: 'bold', fontSize: '17px', paddingLeft: '2vw', display: 'inline-block', color: 'black' }}>Catalog</Nav.Link>
          <Nav.Link href="/new-project" style={{fontWeight: 'bold', fontSize: '17px', display: 'inline-block', color: 'black' }}>Add Project</Nav.Link>
          <Search searchQuery={searchQuery} setSearchQuery={setSearchQuery} searchProjects={searchProjects} />
        </div>
      </Nav>
  );
}

export default Navbar;
