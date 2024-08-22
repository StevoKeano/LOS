import streamlit as st
from utils import load_last_settings, save_settings  # Load and save settings
from pages.coordinate_picker import map_point_picker  # Import the map point picker function
from pages.process_coordinates import plot_cross_section  # Import the plot cross-section function

def main():
    # Load last settings
    last_settings = load_last_settings()
    
    st.title("Line of Sight Analysis Tool")
    
    # Option to pick points from a map or input manually
    use_map = st.radio("Do you want to pick points from a map?", ("Yes", "No"))

    if use_map == "Yes":
        # Use the map point picker function
        point1, point2 = map_point_picker(last_settings)
        if point1 and point2:  # Check if points were returned
            if st.button("Generate Cross Section"):
                st.write("Button clicked!")  # Debugging output
                with st.spinner("Generating cross section..."):
                    plot_cross_section(point1, point2)
    else:
        # Input for Point 1
        st.subheader("Enter details for Point 1:")
        lat1 = st.number_input(f"Enter latitude (default {last_settings['point1']['lat']}):", 
                                value=last_settings['point1']['lat'])
        lon1 = st.number_input(f"Enter longitude (default {last_settings['point1']['lon']}):", 
                                value=last_settings['point1']['lon'])
        height1 = st.number_input(f"Enter height above ground in meters (default {last_settings['point1']['height']}):", 
                                   value=last_settings['point1']['height'])

        # Input for Point 2
        st.subheader("Enter details for Point 2:")
        lat2 = st.number_input(f"Enter latitude (default {last_settings['point2']['lat']}):", 
                                value=last_settings['point2']['lat'])
        lon2 = st.number_input(f"Enter longitude (default {last_settings['point2']['lon']}):", 
                                value=last_settings['point2']['lon'])
        height2 = st.number_input(f"Enter height above ground in meters (default {last_settings['point2']['height']}):", 
                                   value=last_settings['point2']['height'])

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
            st.write("Button clicked!")  # Debugging output
            with st.spinner("Generating cross section..."):
                plot_cross_section(point1, point2)

if __name__ == "__main__":
    main()