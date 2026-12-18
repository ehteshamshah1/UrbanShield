"""Real Karachi GIS view powered by OpenStreetMap and public OSRM routing.
Facility coverage depends on OpenStreetMap community mapping; this is not an emergency dispatch service.
"""
from __future__ import annotations

import requests
import streamlit as st
import folium
from streamlit_folium import st_folium

KHI_CENTER = (24.8607, 67.0011)
KHI_BOUNDS = (24.70, 66.80, 25.15, 67.35)  # south, west, north, east
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
OSRM_URL = "https://router.project-osrm.org/route/v1/driving"

@st.cache_data(ttl=86400, show_spinner=False)
def load_osm_facilities():
    south, west, north, east = KHI_BOUNDS
    query = f"""
    [out:json][timeout:45];
    (
      node[amenity~"^(hospital|clinic|doctors|police|fire_station)$"]({south},{west},{north},{east});
      way[amenity~"^(hospital|clinic|doctors|police|fire_station)$"]({south},{west},{north},{east});
      relation[amenity~"^(hospital|clinic|doctors|police|fire_station)$"]({south},{west},{north},{east});
    );
    out center tags;
    """
    response = requests.post(OVERPASS_URL, data={"data": query}, timeout=55,
                             headers={"User-Agent": "UrbanShieldAcademic/1.0"})
    response.raise_for_status()
    elements = response.json().get("elements", [])
    records = []
    for el in elements:
        tags = el.get("tags", {})
        lat = el.get("lat", el.get("center", {}).get("lat"))
        lon = el.get("lon", el.get("center", {}).get("lon"))
        if lat is None or lon is None:
            continue
        amenity = tags.get("amenity", "facility")
        category = {"hospital":"Hospital", "clinic":"Clinic", "doctors":"Medical",
                    "police":"Police", "fire_station":"Fire Station"}.get(amenity, amenity.title())
        name = tags.get("name") or tags.get("name:en") or f"Unnamed {category}"
        records.append({"name": name, "category": category, "lat": float(lat),
                        "lon": float(lon), "address": tags.get("addr:street", "")})
    # Remove duplicate node/way representations at identical coordinates/name.
    unique = {}
    for item in records:
        unique[(item["name"], round(item["lat"], 5), round(item["lon"], 5))] = item
    return list(unique.values())

@st.cache_data(ttl=300, show_spinner=False)
def get_osrm_route(start_lat, start_lon, end_lat, end_lon):
    url = f"{OSRM_URL}/{start_lon},{start_lat};{end_lon},{end_lat}"
    response = requests.get(url, params={"overview":"full", "geometries":"geojson",
                                         "steps":"true"}, timeout=25,
                            headers={"User-Agent":"UrbanShieldAcademic/1.0"})
    response.raise_for_status()
    payload = response.json()
    if payload.get("code") != "Ok" or not payload.get("routes"):
        raise ValueError("No road route was returned by the routing service.")
    route = payload["routes"][0]
    return route["geometry"]["coordinates"], route["distance"] / 1000, route["duration"] / 60

def render_karachi_map():
    st.markdown("Explore Karachi on a real OpenStreetMap basemap. Facility markers are sourced from OpenStreetMap; completeness and operating status are not guaranteed.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Geographic coverage", "Karachi", "OpenStreetMap basemap")
    c2.metric("Facility source", "OSM", "Community mapped")
    c3.metric("Routing", "OSRM", "Road-network estimate")

    try:
        facilities = load_osm_facilities()
        st.success(f"Loaded {len(facilities):,} mapped facilities from OpenStreetMap.")
    except Exception as exc:
        facilities = []
        st.warning(f"Live facility lookup is temporarily unavailable: {exc}. The Karachi basemap remains available.")

    categories = ["Hospital", "Clinic", "Medical", "Police", "Fire Station"]
    selected = st.multiselect("Show facilities", categories, default=["Hospital", "Police", "Fire Station"], key="osm_facility_filters")
    shown = [f for f in facilities if f["category"] in selected]

    st.markdown("#### Route planner")
    left, right = st.columns(2)
    with left:
        st.caption("Enter the incident origin coordinates below; use the map to inspect the city and mapped facilities.")
        start_lat = st.number_input("Start latitude", value=24.8607, format="%.6f", key="osm_start_lat")
        start_lon = st.number_input("Start longitude", value=67.0011, format="%.6f", key="osm_start_lon")
    with right:
        destinations = [f for f in facilities if f["category"] in ("Hospital","Clinic","Medical")]
        dest_names = [f"{f['name']} · {f['category']}" for f in destinations]
        chosen = st.selectbox("Destination facility", dest_names, key="osm_destination_facility") if dest_names else None
        if chosen:
            dest = destinations[dest_names.index(chosen)]
            st.caption(f"Destination coordinates: {dest['lat']:.5f}, {dest['lon']:.5f}")
        else:
            dest_lat = st.number_input("Destination latitude", value=24.8730, format="%.6f", key="osm_custom_dest_lat")
            dest_lon = st.number_input("Destination longitude", value=67.0300, format="%.6f", key="osm_custom_dest_lon")
    if chosen:
        dest_lat, dest_lon = dest["lat"], dest["lon"]
    route_coords = None
    if st.button("Calculate real road route", type="primary", key="calculate_osm_road_route"):
        try:
            with st.spinner("Requesting road route from OSRM…"):
                coords, km, minutes = get_osrm_route(start_lat, start_lon, dest_lat, dest_lon)
            st.session_state["osm_route"] = {"coords": coords, "km": km, "minutes": minutes,
                                             "destination": chosen or "Custom destination",
                                             "start_lat": start_lat, "start_lon": start_lon,
                                             "dest_lat": dest_lat, "dest_lon": dest_lon}
            st.toast("Road route calculated.", icon="🧭")
        except Exception as exc:
            st.error(f"Routing unavailable: {exc}")
            st.session_state.pop("osm_route", None)
    route = st.session_state.get("osm_route")
    if route and (route.get("start_lat") != start_lat or route.get("start_lon") != start_lon
                  or route.get("dest_lat") != dest_lat or route.get("dest_lon") != dest_lon):
        route = None
        st.info("Route inputs changed. Calculate again to refresh the route.")
    if route:
        if st.button("Clear displayed route", key="clear_osm_route"):
            st.session_state.pop("osm_route", None)
            st.rerun()
        a, b, c = st.columns(3)
        a.metric("Road distance", f"{route['km']:.1f} km")
        b.metric("Estimated drive", f"{route['minutes']:.0f} min")
        c.metric("Destination", route["destination"])
        st.caption("OSRM road-network estimate; not live traffic-aware and not suitable for dispatch decisions.")
        route_coords = route["coords"]

    m = folium.Map(location=KHI_CENTER, zoom_start=10, tiles="OpenStreetMap",
                   control_scale=True, prefer_canvas=True)
    folium.Rectangle(bounds=[[KHI_BOUNDS[0],KHI_BOUNDS[1]],[KHI_BOUNDS[2],KHI_BOUNDS[3]]],
                     color="#2dd4bf", weight=1, fill=False, tooltip="Karachi coverage query area").add_to(m)
    folium.Marker([start_lat,start_lon], tooltip="Route origin",
                  icon=folium.Icon(color="red", icon="flag")).add_to(m)
    for f in shown:
        color = {"Hospital":"red","Clinic":"orange","Medical":"orange",
                 "Police":"blue","Fire Station":"darkred"}.get(f["category"],"gray")
        popup = f"<b>{f['name']}</b><br>{f['category']}<br>{f['lat']:.5f}, {f['lon']:.5f}"
        folium.Marker([f["lat"],f["lon"]], popup=folium.Popup(popup, max_width=260),
                      tooltip=f"{f['category']}: {f['name']}",
                      icon=folium.Icon(color=color, icon="plus-sign")).add_to(m)
    if route_coords:
        folium.PolyLine([(lat,lon) for lon,lat in route_coords],
                        color="#12cdb5", weight=6, opacity=.9,
                        tooltip="OSRM road route").add_to(m)
        folium.Marker([dest_lat,dest_lon], tooltip="Destination",
                      icon=folium.Icon(color="green",icon="flag")).add_to(m)
        m.fit_bounds([[start_lat,start_lon],[dest_lat,dest_lon]])
    st_folium(m, use_container_width=True, height=610, returned_objects=[])
    st.caption("Basemap © OpenStreetMap contributors · Facilities from OSM community data · Routing by OSRM demo service.")
    if facilities:
        with st.expander("Mapped facilities list"):
            import pandas as pd
            st.dataframe(pd.DataFrame(shown, columns=["name","category","lat","lon","address"]),
                         use_container_width=True, hide_index=True)
