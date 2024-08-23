import numpy as np
import matplotlib.pyplot as plt
import folium
from streamlit_folium import st_folium
from utils import haversine_distance
import streamlit as st

def ray_tracing(start, end, elevations, distances):
    intersections = []
    x1, y1 = start
    x2, y2 = end
    
    # Calculate the slope (m) and y-intercept (b) of the ray
    m = (y2 - y1) / (x2 - x1)
    b = y1 - m * x1
    
    # Calculate ray y-values at each distance
    ray_y = m * distances + b
    
    # Check for intersections
    for i in range(len(elevations) - 1):
        if (ray_y[i] >= elevations[i] and ray_y[i + 1] < elevations[i + 1]) or (ray_y[i] < elevations[i] and ray_y[i + 1] >= elevations[i + 1]):
            intersection_x = distances[i] + (distances[i + 1] - distances[i]) * (ray_y[i] - elevations[i]) / ((elevations[i + 1] - elevations[i]) - (ray_y[i + 1] - ray_y[i]))
            intersection_y = m * intersection_x + b
            intersections.append((intersection_x, intersection_y))
    
    return intersections

def line_of_sight(start_lat, start_lon, end_lat, end_lon, start_height, end_height, elevation_data):
    try:
        start_elev = elevation_data.get_elevation(start_lat, start_lon)
        end_elev = elevation_data.get_elevation(end_lat, end_lon)
        
        if start_elev is None or end_elev is None:
            return False

        distance = haversine_distance(start_lat, start_lon, end_lat, end_lon)
        start_total_height = start_elev + start_height
        end_total_height = end_elev + end_height

        steps = 100
        for i in range(steps + 1):
            fraction = i / steps
            inter_lat = start_lat + fraction * (end_lat - start_lat)
            inter_lon = start_lon + fraction * (end_lon - start_lon)
            inter_elev = elevation_data.get_elevation(inter_lat, inter_lon)
            
            if inter_elev is None:
                continue
            
            los_height = start_total_height + fraction * (end_total_height - start_total_height)
            
            if inter_elev > los_height:
                return False

        return True
    except Exception as e:
        st.error(f"Error in line_of_sight: {str(e)}")
        st.error(f"Start: {start_lat}, {start_lon}, End: {end_lat}, {end_lon}")
        return False

def plot_cross_section(point1, point2, elevation_data):
    # Debugging output for points
    if st.session_state.debug_mode:
        st.write("Plotting cross section...")
        st.write("Point 1:", point1)
        st.write("Point 2:", point2)

    # Generate elevation profile
    latitudes = np.linspace(point1['lat'], point2['lat'], num=100)
    longitudes = np.linspace(point1['lon'], point2['lon'], num=100)
    elevations = [elevation_data.get_elevation(lat, lon) for lat, lon in zip(latitudes, longitudes)]

    # Debugging output for elevations
    if st.session_state.debug_mode:
        st.write("Elevations:", elevations)

    # Calculate the total distance between the two points
    distance_km = haversine_distance(point1['lat'], point1['lon'], point2['lat'], point2['lon'])

    # Create a Folium map
    center_lat = (point1['lat'] + point2['lat']) / 2
    center_lon = (point1['lon'] + point2['lon']) / 2
    m = folium.Map(location=[center_lat, center_lon], zoom_start=12)

    # Add markers for Point 1 and Point 2
    folium.Marker([point1['lat'], point1['lon']], popup='Point 1', icon=folium.Icon(color='red')).add_to(m)
    folium.Marker([point2['lat'], point2['lon']], popup='Point 2', icon=folium.Icon(color='blue')).add_to(m)

    # Perform ray tracing
    distances = np.linspace(0, distance_km, num=100)
    intersections = ray_tracing((point1['lat'], point1['lon']), (point2['lat'], point2['lon']), elevations, distances)

    # Debugging output for intersections
    if st.session_state.debug_mode:
        st.write("Intersections found:", intersections)

    # Plot intersections on the map
    for (x, y) in intersections:
        if st.session_state.debug_mode:
            st.write("Intersections found:", x,y)        # Convert distance back to latitude and longitude
        frac = x / distance_km
        lat = point1['lat'] + frac * (point2['lat'] - point1['lat'])
        lon = point1['lon'] + frac * (point2['lon'] - point1['lon'])
        folium.CircleMarker([lat, lon], radius=5, color='green', fill=True, fill_opacity=0.6).add_to(m)

    # Plot elevation profile
    if st.session_state.debug_mode:
        st.write("fig, ax = plt.subplots(figsize=(15, 7))")
    fig, ax = plt.subplots(figsize=(15, 7))
    ax.plot(np.linspace(0, distance_km, num=100), elevations, color='blue', label='Elevation Profile')

    if st.session_state.debug_mode:
        st.write("    # Draw rays")
    # Draw rays
    for (x, y) in intersections:
        if st.session_state.debug_mode:
            st.write("ax.plot([0, x], [point1['height'], y], color='black', alpha=0.5)")
        ax.plot([0, x], [point1['height'], y], color='black', alpha=0.5)

    ax.set_title('Elevation Profile with Rays')
    ax.set_xlabel('Distance (km)')
    ax.set_ylabel('Elevation (m)')
    ax.grid()
    ax.legend()
    if st.session_state.debug_mode:
        st.write(" # Display the Folium map")
    # Display the Folium map
    st_folium(m, width=700, height=500)

    if st.session_state.debug_mode:
        st.write("# Folium map displayed, now Display the matplotlib figure")
    # Display the matplotlib figure
    st.pyplot(fig)
    if st.session_state.debug_mode:
        st.write("# Displayed the matplotlib figure")
    st.write("plot_cross_section function completed.")