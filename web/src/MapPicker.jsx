import React,{useEffect,useRef,useState}from'react';
import L from'leaflet';
import'leaflet/dist/leaflet.css';
export default function MapPicker({position,onChange}){
 const node=useRef(null),map=useRef(null),marker=useRef(null),[locating,setLocating]=useState(false),[message,setMessage]=useState('');
 useEffect(()=>{
  if(!node.current||map.current)return;
  const m=L.map(node.current,{scrollWheelZoom:true}).setView([24.8607,67.0011],11);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap contributors'}).addTo(m);
  marker.current=L.circleMarker([position.lat,position.lng],{radius:9,color:'#fff',weight:3,fillColor:'#e34d5c',fillOpacity:1}).addTo(m);
  m.on('click',e=>{marker.current.setLatLng(e.latlng);onChange({lat:Number(e.latlng.lat.toFixed(6)),lng:Number(e.latlng.lng.toFixed(6))});setMessage('Incident pin updated.')});
  map.current=m;const timer=setTimeout(()=>m.invalidateSize(),120);
  return()=>{clearTimeout(timer);m.remove();map.current=null;marker.current=null};
 },[]);
 useEffect(()=>{if(marker.current&&position){marker.current.setLatLng([position.lat,position.lng]);map.current?.panTo([position.lat,position.lng])}},[position.lat,position.lng]);
 function locate(){if(!navigator.geolocation){setMessage('Location is not supported by this browser.');return}setLocating(true);setMessage('');navigator.geolocation.getCurrentPosition(p=>{const lat=Number(p.coords.latitude.toFixed(6)),lng=Number(p.coords.longitude.toFixed(6));map.current?.setView([lat,lng],16);marker.current?.setLatLng([lat,lng]);onChange({lat,lng});setMessage('Your current position is selected. Check the pin before submitting.');setLocating(false)},e=>{setMessage(e.code===1?'Location permission was denied. You can still pin the map manually.':'Could not get your location. Please pin the map manually.');setLocating(false)},{enableHighAccuracy:true,timeout:12000,maximumAge:30000})}
 return <div className="map-picker"><div className="map-picker-toolbar"><span><b>Incident location</b><small>Tap the map to move the pin</small></span><button type="button" onClick={locate} disabled={locating}><span>⌖</span> {locating?'Locating…':'Use my location'}</button></div><div ref={node} className="map-picker-canvas"/><div className="map-picker-hint">{message||'Select the incident location. Your browser will ask permission before sharing your current position.'}</div></div>
}