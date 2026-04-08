import { FormControl } from 'react-bootstrap';
import { useHistory } from 'react-router-dom';

function Search({ searchQuery, setSearchQuery, searchProjects }) {
  const history = useHistory();

  const handleSubmit = (event) => {
    event.preventDefault();
    setSearchQuery(searchQuery);
    searchProjects(searchQuery);
    history.push(`/?q=${searchQuery}`);
  }


  return (
    <div className="mx-auto d-flex" style={{ paddingTop: '20px', paddingBottom: '20px'}}>
    <form onSubmit={handleSubmit}>
  <FormControl
    type="text"
    placeholder="Search"
    className="mr-sm-2"
    value={searchQuery}
    onChange={e => setSearchQuery(e.target.value)}
    style={{ width: '50vw', height: '50px' }}
  />
</form>
    </div>
  );
}

export default Search;
