import React,{useEffect,useState}from'react';
import{GitBranch,Layers,Search,Route,Link2,RefreshCw}from'lucide-react';
const API=import.meta.env.VITE_API_URL||'http://localhost:8000';
export default function DSALab(){
 const[token]=useState(localStorage.us_token||''),[data,D]=useState(null),[tab,T]=useState('Priority Queue'),[search,S]=useState(''),[start,A]=useState('Saddar'),[end,B]=useState('Malir'),[path,P]=useState(null),[error,E]=useState(''),[busy,Q]=useState(false);
 const headers={Authorization:'Bearer '+token};
 async function load(){
  Q(true);E('');
  try{const url=API+'/api/dsa/lab?start='+encodeURIComponent(start)+'&search='+encodeURIComponent(search);const r=await fetch(url,{headers});const d=await r.json();if(!r.ok)throw Error(d.detail||'Could not load Python DSA results');D(d)}
  catch(e){E(e.message)}finally{Q(false)}
 }
 useEffect(()=>{load()},[start,search]);
 async function dijkstra(){
  E('');P(null);
  try{const r=await fetch(API+'/api/route?start='+encodeURIComponent(start)+'&end='+encodeURIComponent(end),{headers});const d=await r.json();if(!r.ok)throw Error(d.detail||'No path found');P(d)}
  catch(e){E(e.message)}
 }
 const tabs=['Priority Queue','Hash Map','Graph Algorithms','Linked List'];
 const graph=data?.graph_vertices||[];
 return <div className="dsa-lab">
  <div className="db-intro"><div><small>DATA STRUCTURES & ALGORITHMS · PYTHON BACKEND</small><h2>DSA Laboratory</h2><p>Algorithms execute in Python on the FastAPI server. This interface displays their results using current demonstration records.</p></div><button className="tool" onClick={load} disabled={busy}><RefreshCw/></button></div>
  <div className="dsa-tabs">{tabs.map(x=><button key={x} className={tab===x?'chosen':''} onClick={()=>T(x)}>{x}</button>)}</div>
  {error&&<div className="citizen-error">{error}</div>}
  {!data&&!error&&<div className="empty">Loading Python DSA results…</div>}
  {data&&tab==='Priority Queue'&&<section className="panel dsa-panel"><h3><Layers/> Emergency Priority Queue</h3><p>Python BinaryMinHeap orders incidents by severity first, then arrival time.</p><div className="dsa-queue">{data.priority_queue.map((x,i)=><div className="dsa-node" key={x.id}><b>{i+1}</b><div><strong>{x.id} · {x.title}</strong><small>{x.type} · {x.location} · {x.status}</small></div><label className={'pill '+x.severity}>{x.severity}</label></div>)}{!data.priority_queue.length&&<div className="empty">No incidents available. Submit a citizen report to populate this queue.</div>}</div><small className="dsa-complexity">Python implementation · {data.complexities.heap}</small></section>}
  {data&&tab==='Hash Map'&&<section className="panel dsa-panel"><h3><Search/> Incident Hash Table</h3><p>Python separate-chaining hash table uses incident references as keys.</p><input value={search} onChange={e=>S(e.target.value)} placeholder="Search exact incident ID, e.g. CIT-1234ABCD"/>{search&&<div className="hash-result">{data.hash_result?<><b>Key found: {data.hash_result.id}</b><span>{data.hash_result.title} · {data.hash_result.status} · {data.hash_result.location}</span></>:<span>No matching key in the Python hash table.</span>}</div>}<div className="hash-buckets">{data.hash_buckets.map(x=><div key={x.bucket}><small>Bucket {x.bucket}</small><b>{x.keys.length?x.keys.join(', '):'—'}</b></div>)}</div><small className="dsa-complexity">Python implementation · {data.complexities.hash}</small></section>}
  {data&&tab==='Graph Algorithms'&&<section className="panel dsa-panel"><h3><GitBranch/> City Road Graph</h3><p>Python Graph class stores districts as vertices and roads as weighted edges. BFS and DFS run on the server; Dijkstra uses the weighted road network.</p><div className="graph-controls"><label>Start<select value={start} onChange={e=>A(e.target.value)}>{graph.map(x=><option key={x}>{x}</option>)}</select></label><label>Destination<select value={end} onChange={e=>B(e.target.value)}>{graph.map(x=><option key={x}>{x}</option>)}</select></label><button className="primary" onClick={dijkstra}><Route/> Run Dijkstra</button></div><div className="graph-results"><div><b>BFS traversal · Python</b><p>{data.bfs.join(' → ')}</p><small>Queue-based breadth-first search · O(V + E)</small></div><div><b>DFS traversal · Python</b><p>{data.dfs.join(' → ')}</p><small>Depth-first search · O(V + E)</small></div>{path&&<div><b>Dijkstra shortest path · {path.minutes} illustrative minutes</b><p>{path.path.join(' → ')}</p><small>{path.source}</small></div>}</div></section>}
  {data&&tab==='Linked List'&&<section className="panel dsa-panel"><h3><Link2/> Incident Activity Chain</h3><p>Python SinglyLinkedList builds a linked chain from current incident records. Each node points to the next event.</p><div className="dsa-queue">{data.linked_list.map((x,i)=><div className="dsa-node" key={x.id}><b>{i+1}</b><div><strong>{x.id} · {x.title}</strong><small>{x.status}</small></div></div>)}{!data.linked_list.length&&<div className="empty">No incident nodes yet.</div>}</div><small className="dsa-complexity">Python implementation · {data.complexities.linked_list}</small></section>}
 </div>
}
