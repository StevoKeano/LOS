import streamlit as st
from utils import load_last_settings, save_settings  # Load and save settings
from pages.coordinate_picker import map_point_picker  # Import the map point picker function
from pages.process_coordinates import plot_cross_section  # Import the plot cross-section function

def main():
    # Initialize session state for debug mode
    if 'debug_mode' not in st.session_state:
        st.session_state.debug_mode = False

    # Create a toggle for debug mode in the sidebar
    st.sidebar.header("Settings")  # Optional: Add a header for clarity
    st.session_state.debug_mode = st.sidebar.checkbox("Enable Debug Mode", value=st.session_state.debug_mode)    # Load last settings
    last_settings = load_last_settings()

    # Initialize session state for debug mode
    st.title("Line of Sight Analysis Tool")    

    # Option to pick points from a map or input manually
    use_map = st.radio("Do you want to pick points from a map?", ("Yes", "No"))

    if use_map == "Yes":
        map_point_picker(last_settings)  # This will handle the point selection and plotting
    else:
        # Input for Point 1
        st.subheader("Enter details for Point 1:")
        lat1 = st.number_input(
            f"Enter latitude (default {last_settings['point1']['lat']}):", 
            value=last_settings['point1']['lat'], 
            key="lat1"  # Unique key for latitude input
        )
        lon1 = st.number_input(
            f"Enter longitude (default {last_settings['point1']['lon']}):", 
            value=last_settings['point1']['lon'], 
            key="lon1"  # Unique key for longitude input
        )
        height1 = st.number_input(
            f"Enter height above ground in meters (default {last_settings['point1']['height']}):", 
            value=last_settings['point1']['height'], 
            key="height1"  # Unique key for height input
        )

        # Input for Point 2
        st.subheader("Enter details for Point 2:")
        lat2 = st.number_input(
            f"Enter latitude (default {last_settings['point2']['lat']}):", 
            value=last_settings['point2']['lat'], 
            key="lat2"  # Unique key for latitude input
        )
        lon2 = st.number_input(
            f"Enter longitude (default {last_settings['point2']['lon']}):", 
            value=last_settings['point2']['lon'], 
            key="lon2"  # Unique key for longitude input
        )
        height2 = st.number_input(
            f"Enter height above ground in meters (default {last_settings['point2']['height']}):", 
            value=last_settings['point2']['height'], 
            key="height2"  # Unique key for height input
        )

        # Update settings
        point1 = {
            'lat': lat1,
            'lon': lon1,
            'height': height1
        }
        point2 = {
            'lat': lat2,
            'lon': lon2,
            'height': height2
        }

        # Save the new settings
        save_settings({"point1": point1, "point2": point2})

        # Generate the cross-section
        if st.button("Generate Cross Section"):
            with st.spinner("Generating cross section..."):
                plot_cross_section(point1, point2)

if __name__ == "__main__":
    main()