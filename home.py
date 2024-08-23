import streamlit as st
import folium
from streamlit_folium import st_folium
import json
import os
from los_analysis import line_of_sight, plot_cross_section
from utils import get_elevation_data

def load_last_settings():
    """Load the last used settings from a JSON file."""
    if os.path.exists('last_settings.json'):
        with open('last_settings.json', 'r') as f:
            return json.load(f)
    return {
        "point1": {"lat": 40.7128, "lon": -74.0060, "height": 10.0},
        "point2": {"lat": 40.7484, "lon": -73.9857, "height": 10.0}
    }

def save_settings(settings):
    """Save the current settings to a JSON file."""
    with open('last_settings.json', 'w') as f:
        json.dump(settings, f)

def main():
    st.title("Line of Sight Analysis")  # Static component

    # Load last settings
    last_settings = load_last_settings()

    # Initialize session state variables
    if 'debug_mode' not in st.session_state:
        st.session_state.debug_mode = False
    if 'analysis_done' not in st.session_state:
        st.session_state.analysis_done = False
    if 'point1' not in st.session_state:
        st.session_state.point1 = last_settings['point1']
    if 'point2' not in st.session_state:
        st.session_state.point2 = last_settings['point2']
    if 'elevation_data' not in st.session_state:  # Initialize elevation_data in session state
        st.session_state.elevation_data = None
    if 'map' not in st.session_state:  # Initialize map in session state
        st.session_state.map = None

    # Debug mode toggle
    st.checkbox("Debug Mode", value=st.session_state.debug_mode, key="debug_mode")  # Correct implementation

    # Radio buttons to select which point to edit
    point_selection = st.radio("Select Point to Edit", ("Point 1", "Point 2"), key="point_selection")

    # Coordinate Picker for Point 1 and Point 2
    if point_selection == "Point 1":
        st.subheader("Point 1")  # Static component
        st.session_state.point1['lat'] = st.number_input("Latitude", value=st.session_state.point1['lat'], key="lat1")
        st.session_state.point1['lon'] = st.number_input("Longitude", value=st.session_state.point1['lon'], key="lon1")
        st.session_state.point1['height'] = st.number_input("Height (m)", value=st.session_state.point1['height'], key="height1")
    else:
        st.subheader("Point 2")  # Static component
        st.session_state.point2['lat'] = st.number_input("Latitude", value=st.session_state.point2['lat'], key="lat2")
        st.session_state.point2['lon'] = st.number_input("Longitude", value=st.session_state.point2['lon'], key="lon2")
        st.session_state.point2['height'] = st.number_input("Height (m)", value=st.session_state.point2['height'], key="height2")

    # Calculate the map center
    map_center = [(st.session_state.point1['lat'] + st.session_state.point2['lat']) / 2, 
                  (st.session_state.point1['lon'] + st.session_state.point2['lon']) / 2]

    # Show map with markers for Point 1 and Point 2
    if st.session_state.map is None:  # Create the map only if it doesn't exist
        st.session_state.map = folium.Map(location=map_center, zoom_start=12)

        # Add markers for Point 1 and Point 2
        folium.Marker([st.session_state.point1['lat'], st.session_state.point1['lon']], 
                      popup='Point 1', icon=folium.Icon(color='red')).add_to(st.session_state.map)
        folium.Marker([st.session_state.point2['lat'], st.session_state.point2['lon']], 
                      popup='Point 2', icon=folium.Icon(color='blue')).add_to(st.session_state.map)

    # Capture mouse click coordinates
    clicked_coords = st_folium(st.session_state.map, width=700, height=500, returned_objects=["last_clicked"])

    # Update coordinates based on mouse click
    if clicked_coords is not None and "last_clicked" in clicked_coords:
        last_clicked = clicked_coords["last_clicked"]
        if last_clicked is not None:  # Check if last_clicked is not None
            lat = last_clicked.get("lat")
            lon = last_clicked.get("lng")
            if lat is not None and lon is not None:  # Ensure lat and lon are valid
                if point_selection == "Point 1":
                    st.session_state.point1['lat'] = lat
                    st.session_state.point1['lon'] = lon
                else:
                    st.session_state.point2['lat'] = lat
                    st.session_state.point2['lon'] = lon

    # Button to generate analysis
    if st.button("Generate Analysis", key="generate_analysis"):  # Optional key for button
        # Debugging output before analysis
        if st.session_state.debug_mode:
            st.write("Generating analysis...")
            st.write("Point 1:", st.session_state.point1)
            st.write("Point 2:", st.session_state.point2)

        # Perform line of sight analysis
        st.session_state.elevation_data = get_elevation_data()  # Store elevation data in session state
        los_result = line_of_sight(st.session_state.point1['lat'], st.session_state.point1['lon'], 
                                   st.session_state.point2['lat'], st.session_state.point2['lon'], 
                                   st.session_state.point1['height'], st.session_state.point2['height'], 
                                   st.session_state.elevation_data)
        st.session_state.analysis_done = True
        st.session_state.los_result = los_result  # Store result in session state

        # Save settings after analysis
        settings_to_save = {
            "point1": st.session_state.point1,
            "point2": st.session_state.point2
        }
        save_settings(settings_to_save)

    # Display results if analysis has been done
    if st.session_state.analysis_done:
        st.subheader("Analysis Results")  # Static component
        st.write(f"Line of Sight: {'Clear' if st.session_state.los_result else 'Obstructed'}")
        
        # Debugging output after analysis
        if st.session_state.debug_mode:
            st.write("Analysis completed.")
            st.write("Elevation Data:", st.session_state.elevation_data)
            st.write("Line of Sight Result:", st.session_state.los_result)

        # Update the existing map with the new points
        if st.session_state.map is not None:
            # Clear previous markers if necessary
            if st.session_state.debug_mode:
                st.write("            # Clear previous markers if necessary")
            st.session_state.map = folium.Map(location=map_center, zoom_start=12)  # Reset map if needed
            if st.session_state.debug_mode:
                st.write("folium.Marker([st.session_state.point1['lat'], st.session_state.point1['lon']], popup='Point 1', icon=folium.Icon(color='red')).add_to(st.session_state.map)")
            folium.Marker([st.session_state.point1['lat'], st.session_state.point1['lon']], 
                          popup='Point 1', icon=folium.Icon(color='red')).add_to(st.session_state.map)
            if st.session_state.debug_mode:
                st.write("            folium.Marker([st.session_state.point2['lat'], st.session_state.point2['lon']], popup='Point 2', icon=folium.Icon(color='blue')).add_to(st.session_state.map)")
            folium.Marker([st.session_state.point2['lat'], st.session_state.point2['lon']], 
                          popup='Point 2', icon=folium.Icon(color='blue')).add_to(st.session_state.map)
            if st.session_state.debug_mode:
                st.write("            # Display the updated map")
            # Display the updated map
            st_folium(st.session_state.map, width=700, height=500)
            if st.session_state.debug_mode:
                st.write("successfully # Display the updated map")

        if st.session_state.debug_mode:
            st.subheader("Debug Information")  # Static component
            st.write("Debug Mode is ON")
            st.write("Current Session State:")
            st.write(st.session_state)

if __name__ == "__main__":
    main()