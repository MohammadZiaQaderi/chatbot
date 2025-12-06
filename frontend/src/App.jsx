import React from 'react';
import 'bootstrap/dist/css/bootstrap.min.css';
import Chatbot from './components/Chatbot';


export default function App(){
return (
<div className="container py-4">
<h3 className="mb-3">Mini Real Estate Analysis Chatbot</h3>
<Chatbot />
</div>
);
}