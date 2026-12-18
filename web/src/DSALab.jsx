import React, { useEffect, useState } from 'react';
import { GitBranch, Layers, Search, Route, Link2, RefreshCw, Code2 } from 'lucide-react';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const LOCATIONS = ['Saddar','Clifton','DHA','PECHS','Gulshan','Gulistan-e-Johar','North Nazimabad','Liaquatabad','Korangi','Malir'];

export default function DSALab() {
  const [token] = useState(localStorage.us_token || '');
  const [tab, setTab] = useState('Priority Queue');
  const [priority, setPriority] = useState(null);
  const [lookupKey, setLookupKey] = useState('');
  const [hashData, setHashData] = useState(null);
  const [graphStart, setGraphStart] = useState('Saddar');
  const [graphData, setGraphData] = useState(null);
  const [routeEnd, setRouteEnd] = useState('Malir');
  const [routeData, setRouteData] = useState(null);
  const [linkedData, setLinkedData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const headers = { Authorization: 'Bearer ' + token };

  async function request(path) {
    const response = await fetch(API + path, { headers });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Unable to load DSA result');
    return data;
  }
  async function run(action) {
    setLoading(true); setError('');
    try { await action(); } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }
  async function loadPriority() { setPriority(await request('/api/dsa/priority-queue')); }
  async function loadHash(key = '') { setHashData(await request('/api/dsa/hash-lookup?key=' + encodeURIComponent(key))); }
  async function loadGraph() { setGraphData(await request('/api/dsa/graph-traversal?start=' + encodeURIComponent(graphStart))); }
  async function loadRoute() { setRouteData(await request('/api/dsa/dijkstra?start=' + encodeURIComponent(graphStart) + '&end=' + encodeURIComponent(routeEnd))); }
  async function loadLinked() { setLinkedData(await request('/api/dsa/linked-list')); }

  useEffect(() => { run(loadPriority); }, []);
  useEffect(() => {
    if (tab === 'Hash Map') run(() => loadHash());
    if (tab === 'Graph Algorithms') run(loadGraph);
    if (tab === 'Linked List') run(loadLinked);
  }, [tab]);

  const tabs = ['Priority Queue', 'Hash Map', 'Graph Algorithms', 'Linked List'];
  return <div className="dsa-lab">
    <div className="db-intro"><div><small>PYTHON DATA STRUCTURES & ALGORITHMS · LIVE APPLICATION DATA</small><h2>DSA Laboratory</h2><p>Every algorithm below executes in the Python FastAPI backend. This React screen only displays the returned result.</p></div><button className="tool" onClick={() => run(tab === 'Priority Queue' ? loadPriority : tab === 'Hash Map' ? () => loadHash(lookupKey) : tab === 'Graph Algorithms' ? loadGraph : loadLinked)}><RefreshCw/></button></div>
    <div className="dsa-tabs">{tabs.map(x=><button key={x} className={tab===x?'chosen':''} onClick={()=>setTab(x)}>{x}</button>)}</div>
    {error && <div className="citizen-error">{error}</div>}
    {loading && <div className="empty">Running Python algorithm…</div>}
    {tab==='Priority Queue' && <section className="panel dsa-panel">
      <h3><Layers/> Emergency Priority Queue</h3><p>Python custom binary min-heap ranks incidents by severity and then arrival time. Critical incidents appear first.</p>
      <button className="tool" onClick={()=>run(loadPriority)}>Run heap again</button>
      <div className="dsa-queue">{(priority?.items||[]).map((x,i)=><div className="dsa-node" key={x.id}><b>{i+1}</b><div><strong>{x.id} · {x.title}</strong><small>{x.type} · {x.location} · {x.status}</small></div><label className={'pill '+x.severity}>{x.severity}</label></div>)}{priority && !priority.items.length && <div className="empty">No incidents available. Submit a demonstration report to populate this queue.</div>}</div>
      {priority && <><small className="dsa-complexity">Python implementation: {priority.implementation}</small><small className="dsa-complexity">Insert {priority.complexity.insert} · Peek {priority.complexity.peek} · Extract {priority.complexity.extract}</small></>}
    </section>}
    {tab==='Hash Map' && <section className="panel dsa-panel">
      <h3><Search/> Incident Hash Table</h3><p>Search incident references using a custom Python hash table with separate chaining for collisions.</p>
      <div className="graph-controls"><input value={lookupKey} onChange={e=>setLookupKey(e.target.value)} placeholder="Enter exact ID, e.g. CIT-1234ABCD"/><button className="primary" onClick={()=>run(()=>loadHash(lookupKey))}><Search/> Search Python Hash Table</button></div>
      {hashData && <><div className="hash-result">{hashData.found ? <><b>Key found: {hashData.found.id}</b><span>{hashData.found.title} · {hashData.found.status} · {hashData.found.location}</span></> : <span>{lookupKey ? 'No matching key found.' : 'Enter an incident ID and run search.'}</span>}</div><div className="hash-buckets">{hashData.buckets.map(bucket=><div key={bucket.index}><small>Bucket {bucket.index}</small><b>{bucket.keys.join(', ')}</b></div>)}</div><small className="dsa-complexity">Capacity: {hashData.capacity} · Records: {hashData.items} · Load factor: {hashData.load_factor}</small><small className="dsa-complexity">Average lookup {hashData.complexity.average_lookup} · Worst case {hashData.complexity.worst_lookup} · {hashData.implementation}</small></>}
    </section>}
    {tab==='Graph Algorithms' && <section className="panel dsa-panel">
      <h3><GitBranch/> City Road Graph</h3><p>Python Graph class stores districts as vertices and roads as weighted edges. BFS, DFS and Dijkstra all execute on the backend.</p>
      <div className="graph-controls"><label>Start<select value={graphStart} onChange={e=>setGraphStart(e.target.value)}>{LOCATIONS.map(x=><option key={x}>{x}</option>)}</select></label><label>Destination<select value={routeEnd} onChange={e=>setRouteEnd(e.target.value)}>{LOCATIONS.map(x=><option key={x}>{x}</option>)}</select></label><button className="primary" onClick={()=>run(async()=>{await loadGraph();await loadRoute();})}><Route/> Run Python Graph Algorithms</button></div>
      {graphData && <div className="graph-results"><div><b>BFS traversal</b><p>{graphData.bfs.join(' → ')}</p><small>Python queue-based BFS · {graphData.complexity.bfs}</small></div><div><b>DFS traversal</b><p>{graphData.dfs.join(' → ')}</p><small>Python recursive DFS · {graphData.complexity.dfs}</small></div></div>}
      {routeData && <div className="graph-results"><div><b>Dijkstra shortest path · {routeData.minutes} illustrative minutes</b><p>{routeData.path.join(' → ')}</p><small>{routeData.source} · {routeData.complexity}</small></div></div>}
      <small className="dsa-complexity">Backend source: UrbanShield/backend/algorithms/graph.py</small>
    </section>}
    {tab==='Linked List' && <section className="panel dsa-panel">
      <h3><Link2/> Incident Activity Linked List</h3><p>Python builds a singly linked list from the incident audit trail. Each node stores one event and points to the next node.</p>
      <button className="primary" onClick={()=>run(loadLinked)}><RefreshCw/> Load audit events into Python linked list</button>
      {linkedData && <><div className="linked-chain">{linkedData.nodes.map((node,i)=><React.Fragment key={node.id}><div className="linked-node"><b>{node.action}</b><small>{node.actor}</small><small>{new Date(node.created_at).toLocaleString()}</small></div>{i<linkedData.nodes.length-1&&<span>→</span>}</React.Fragment>)}{!linkedData.nodes.length&&<div className="empty">No audit events yet. Submit or update a demonstration incident first.</div>}</div><small className="dsa-complexity">Nodes: {linkedData.length} · Append {linkedData.complexity.append_current_implementation} · Search {linkedData.complexity.search} · Traversal {linkedData.complexity.traversal}</small><small className="dsa-complexity">{linkedData.implementation}</small></>}
    </section>}
    <div className="panel dsa-panel"><h3><Code2/> Viva note</h3><p>Python performs the heap operations, hash calculation and collision handling, graph traversals, shortest-path calculation, and linked-list construction. The browser does not calculate these results.</p></div>
  </div>;
}
