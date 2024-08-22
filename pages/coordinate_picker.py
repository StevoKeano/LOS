import streamlit as st
import folium
from streamlit_folium import folium_static, st_folium
import json
import os
import streamlit as st
import folium
from streamlit_folium import st_folium
from utils import save_settings, load_last_settings # Import the save_settings function
from pages.process_coordinates import plot_cross_section  # Import the plot_cross_section function

def map_point_picker(last_settings):
    st.title("Map Point Picker")

    # Initialize session state
    if 'point1' not in st.session_state:
        st.session_state.point1 = last_settings['point1']
    if 'point2' not in st.session_state:
        st.session_state.point2 = last_settings['point2']
    if 'selected_point' not in st.session_state:
        st.session_state.selected_point = "Point 1"
    if 'last_clicked' not in st.session_state:
        st.session_state.last_clicked = None

    # Point selection with a unique key
    st.session_state.selected_point = st.radio("Select Point", ["Point 1", "Point 2"], key=f"point_selector_{st.session_state.selected_point}")

    # Create a folium map
    m = folium.Map(location=[st.session_state.point1['lat'], st.session_state.point1['lon']], zoom_start=10)

    # Add markers for both points
    folium.Marker([st.session_state.point1['lat'], st.session_state.point1['lon']], popup="Point 1").add_to(m)
    folium.Marker([st.session_state.point2['lat'], st.session_state.point2['lon']], popup="Point 2").add_to(m)

    # Display the map
    map_data = st_folium(m, width=700, height=500, key="map")

    # Handle map clicks
    if map_data['last_clicked'] and map_data['last_clicked'] != st.session_state.last_clicked:
        st.session_state.last_clicked = map_data['last_clicked']
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        if st.session_state.selected_point == "Point 1":
            st.session_state.point1['lat'] = clicked_lat
            st.session_state.point1['lon'] = clicked_lon
        else:
            st.session_state.point2['lat'] = clicked_lat
            st.session_state.point2['lon'] = clicked_lon
        st.success(f"{st.session_state.selected_point} coordinates updated!")

    # Display current coordinates
    st.write(f"Point 1: {st.session_state.point1['lat']:.6f}, {st.session_state.point1['lon']:.6f}")
    st.write(f"Point 2: {st.session_state.point2['lat']:.6f}, {st.session_state.point2['lon']:.6f}")

    # Manual coordinate input
    col1, col2 = st.columns(2)
    with col1:
        new_lat = st.number_input("Latitude", value=st.session_state.point1['lat'] if st.session_state.selected_point == "Point 1" else st.session_state.point2['lat'], format="%.6f")
    with col2:
        new_lon = st.number_input("Longitude", value=st.session_state.point1['lon'] if st.session_state.selected_point == "Point 1" else st.session_state.point2['lon'], format="%.6f")

    # Create columns for buttons
    col1, col2 = st.columns(2)

    # Update button
    if col1.button("Update"):
        if st.session_state.selected_point == "Point 1":
            st.session_state.point1['lat'] = new_lat
            st.session_state.point1['lon'] = new_lon
        else:
            st.session_state.point2['lat'] = new_lat
            st.session_state.point2['lon'] = new_lon
        st.success("Coordinates updated successfully!")

    # Done button
    if col2.button("DONE"):
        new_settings = {
            "point1": {"lat": st.session_state.point1['lat'], "lon": st.session_state.point1['lon'], "height": st.session_state.point1['height']},
            "point2": {"lat": st.session_state.point2['lat'], "lon": st.session_state.point2['lon'], "height": st.session_state.point2['height']}
        }
        save_settings(new_settings)
        st.success("Settings saved successfully!")

        # Call plot_cross_section directly
        plot_cross_section(st.session_state.point1, st.session_state.point2)  # Call the function with the updated points
        st.session_state.coordinates_picked = True  # Indicate that coordinates have been picked

        return st.session_state.point1, st.session_state.point2  # Return the updated points

    return None, None  # Return None if not done yet
st.set_page_config(page_title="Coordinate Picker", layout="wide")

initial_settings = load_last_settings()

if 'point1' not in st.session_state:
    st.session_state.point1 = initial_settings['point1']
if 'point2' not in st.session_state:
    st.session_state.point2 = initial_settings['point2']

done = map_point_picker(initial_settings)

if done:
    st.write("Coordinates have been picked and saved. You can now proceed to the next page.")
