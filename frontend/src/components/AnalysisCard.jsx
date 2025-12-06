import React from 'react';
import { Line } from 'react-chartjs-2';
import { Card, Table } from 'react-bootstrap';
import {
Chart as ChartJS,
CategoryScale,
LinearScale,
PointElement,
LineElement,
Title,
Tooltip,
Legend,
} from 'chart.js';


ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);


export default function AnalysisCard({ result }){
const { summary, chart, table } = result;


const data = {
labels: chart.years,
datasets: [
{ label: 'Average Price', data: chart.price, tension: 0.3 },
{ label: 'Average Demand', data: chart.demand, tension: 0.3 }
]
};


return (
<Card>
<Card.Body>
<Card.Title>Summary</Card.Title>
<Card.Text dangerouslySetInnerHTML={{__html: summary.replace(/\n/g,'<br/>')}} />


<div style={{height: '320px'}}>
<Line data={data} />
</div>


<h6 className="mt-3">Filtered Rows (first 200)</h6>
<div style={{maxHeight: '300px', overflow: 'auto'}}>
<Table striped bordered hover size="sm">
<thead>
<tr>
{table.length > 0 ? Object.keys(table[0]).slice(0,8).map(k => <th key={k}>{k}</th>) : null}
</tr>
</thead>
<tbody>
{table.slice(0,200).map((r, i) => (
<tr key={i}>
{Object.keys(r).slice(0,8).map(k => <td key={k}>{String(r[k])}</td>)}
</tr>
))}
</tbody>
</Table>
</div>
</Card.Body>
</Card>
);
}