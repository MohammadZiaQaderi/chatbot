import React, { useState } from 'react';
import axios from 'axios';
import AnalysisCard from './AnalysisCard';


export default function Chatbot(){
const [query, setQuery] = useState('');
const [file, setFile] = useState(null);
const [loading, setLoading] = useState(false);
const [result, setResult] = useState(null);


const submit = async (e) =>{
e.preventDefault();
setLoading(true);
const form = new FormData();
form.append('query', query);
if (file) form.append('file', file);


try{
const res = await axios.post('http://localhost:8000/api/analyze/', form, {
headers: { 'Content-Type': 'multipart/form-data' }
});
setResult(res.data);
}catch(err){
console.error(err);
alert('Error: ' + (err.response?.data?.error || err.message));
}finally{
setLoading(false);
}
}


return (
<div className="card p-3">
<form onSubmit={submit} className="row g-2 align-items-center">
<div className="col-md-8">
<input
className="form-control"
placeholder="Ask e.g. 'Analyze Wakad' or 'Compare X and Y demand trends'"
value={query}
onChange={e => setQuery(e.target.value)}
required
/>
</div>
<div className="col-md-3">
<input type="file" accept=".xlsx,.xls" className="form-control" onChange={e => setFile(e.target.files[0])} />
</div>
<div className="col-md-1 d-grid">
<button className="btn btn-primary" disabled={loading}>{loading ? 'Analyzing...' : 'Go'}</button>
</div>
</form>


<div className="mt-4">
{result ? <AnalysisCard result={result} /> : <div className="text-muted">Enter a query and click Go.</div>}
</div>
</div>
);
}