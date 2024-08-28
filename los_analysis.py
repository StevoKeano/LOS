import numpy as np
import matplotlib.pyplot as plt
import folium
from streamlit_folium import st_folium
from branca.colormap import LinearColormap
import streamlit as st
from utils import haversine_distance

def line_of_sight(start_lat, start_lon, end_lat, end_lon, start_height, end_height, elevation_data):
    try:
        start_elev = elevation_data.get_elevation(start_lat, start_lon)
        end_elev = elevation_data.get_elevation(end_lat, end_lon)
        
        if start_elev is None or end_elev is None:
            st.write("start_elev is None or end_elev is None")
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
    st.write("Starting plot_cross_section function...")

    # Generate elevation profile
    latitudes = np.linspace(point1['lat'], point2['lat'], num=100)
    longitudes = np.linspace(point1['lon'], point2['lon'], num=100)
    elevations = [elevation_data.get_elevation(lat, lon) for lat, lon in zip(latitudes, longitudes)]

    # Calculate the total distance between the two points
    distance_km = haversine_distance(point1['lat'], point1['lon'], point2['lat'], point2['lon'])
    st.write(f"Total distance between points: {distance_km:.2f} km")

    # Create a Folium map
    center_lat = (point1['lat'] + point2['lat']) / 2
    center_lon = (point1['lon'] + point2['lon']) / 2
    m = folium.Map(location=[center_lat, center_lon], zoom_start=10)

    # Add markers for Point 1 and Point 2
    folium.Marker([point1['lat'], point1['lon']], popup='Point 1', icon=folium.Icon(color='red')).add_to(m)
    folium.Marker([point2['lat'], point2['lon']], popup='Point 2', icon=folium.Icon(color='blue')).add_to(m)

    # Draw a line between Point 1 and Point 2
    folium.PolyLine(locations=[[point1['lat'], point1['lon']], [point2['lat'], point2['lon']]], color="red", weight=2, opacity=0.8).add_to(m)

    # Create the cross-section plot
    fig, ax = plt.subplots(figsize=(15, 7))

    # Plot elevation profile
    ax.plot(np.linspace(0, distance_km, num=100), elevations, color='blue', label='Elevation Profile')

    elevation = elevation_data.get_elevation(point1['lat'], point1['lon'])
    if elevation is None:
         elevation = 0.0  # or some other default value
    # Get the height of Point 1 and Point 2
    p1_elevation = point1['height'] + elevation
    elevation =  elevation_data.get_elevation(point2['lat'], point2['lon']) 
    if elevation is None:
         elevation = 0.0  # or some other default value
    p2_elevation = point2['height'] + elevation

    st.write(f"Point 1 elevation: {p1_elevation:.2f} m")
    st.write(f"Point 2 elevation: {p2_elevation:.2f} m")

    # Draw the line between Point 1 and Point 2
    ax.plot([0, distance_km], [p1_elevation, p2_elevation], color='black', label='Line from Point 1 to Point 2')

    ax.set_title('Elevation Profile')
    ax.set_xlabel('Distance (km)')
    ax.set_ylabel('Elevation (m)')
    ax.grid()
    ax.legend()

    # Display the Folium map
    st_folium(m, width=700, height=500)

    # Display the matplotlib figure
    st.pyplot(fig)

    st.write("plot_cross_section function completed.")
