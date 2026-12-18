import React,{useEffect,useRef}from'react';
import L from'leaflet';
import'leaflet/dist/leaflet.css';
export default function MapPicker({position,onChange}){
 const node=useRef(null),map=useRef(null),marker=useRef(null);
 useEffect(()=>{
  if(!node.current||map.current)return;
  const m=L.map(node.current,{scrollWheelZoom:true}).setView([24.8607,67.0011],11);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap contributors'}).addTo(m);
  marker.current=L.circleMarker([position.lat,position.lng],{radius:9,color:'#fff',weight:3,fillColor:'#e34d5c',fillOpacity:1}).addTo(m);
  m.on('click',e=>{marker.current.setLatLng(e.latlng);onChange({lat:Number(e.latlng.lat.toFixed(6)),lng:Number(e.latlng.lng.toFixed(6))})});
  map.current=m;setTimeout(()=>m.invalidateSize(),100);
  return()=>{m.remove();map.current=null;marker.current=null};
 },[]);
 useEffect(()=>{if(marker.current&&position){marker.current.setLatLng([position.lat,position.lng]);map.current?.panTo([position.lat,position.lng])}},[position.lat,position.lng]);
 return <div className="map-picker"><div ref={node} className="map-picker-canvas"/><div className="map-picker-hint">Click anywhere on the map to place or move the incident pin.</div></div>
}