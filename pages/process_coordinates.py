import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.io.img_tiles as cimgt
from matplotlib.patches import Circle
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
import matplotlib.colors as colors
import srtm  # Import the SRTM module
from tqdm import tqdm
# Assuming srtm is imported from your module 
# pip install https://files.pythonhosted.org/packages/e6/07/1dc35011d5e68b6c873632fe07a517a1ad484bf4757ae4736320c4cab8ef/SRTM.py-0.3.7.tar.gz
# process_coordinates.py


import numpy as np
import math
import streamlit as st

def find_intersection(ray_start, ray_end, elevations, distances):
    """
    Find the intersection between a ray and an elevation profile.
    
    :param ray_start: (x, y) coordinates of the ray's start point
    :param ray_end: (x, y) coordinates of the ray's end point
    :param elevations: array of elevation values
    :param distances: array of corresponding distances
    :return: (x, y) coordinates of the intersection point and the horizontal component,
             or None if no intersection
    """
    x1, y1 = ray_start
    x2, y2 = ray_end
    
    # Calculate the slope (m) and y-intercept (b) of the ray
    m = (y2 - y1) / (x2 - x1)
    b = y1 - m * x1
    
    if st.session_state.debug_mode:    # Debugging output
        st.write(f"Ray Start: ({x1}, {y1}), Ray End: ({x2}, {y2})")
        st.write(f"Slope (m): {m}, Intercept (b): {b}")

    # Calculate the y-values of the ray at each distance
    ray_y = m * distances + b
    
    # Check for sign changes to find intersections
    signs = np.sign(ray_y - elevations)
    sign_changes = np.where(np.diff(signs) != 0)[0]
    
    if st.session_state.debug_mode:    # Debugging output
        st.write(f"Signs: {signs}")
        st.write(f"Sign Changes Indices: {sign_changes}")

    if len(sign_changes) > 0:
         # Get the index just before the intersection
        idx = sign_changes[0]
        
        # Calculate intersection point
        x_intersect = distances[idx] + (distances[idx + 1] - distances[idx]) * \
                      (ray_y[idx] - elevations[idx]) / \
                      ((elevations[idx + 1] - elevations[idx]) - (ray_y[idx + 1] - ray_y[idx]))
        y_intersect = m * x_intersect + b
        
        # Calculate lengths
        ray_length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        intersection_length = math.sqrt((x_intersect - x1)**2 + (y_intersect - y1)**2)
        horizontal_component = x_intersect - x1
        
        if st.session_state.debug_mode:    # Debugging output        # Debugging output for intersection details
            st.write(f"Intersection Point: ({x_intersect:.2f}, {y_intersect:.2f})")
            st.write(f"Ray Length: {ray_length:.2f}, Intersection Length: {intersection_length:.2f}, Horizontal Component: {horizontal_component:.2f}")
        
        return x_intersect, y_intersect, horizontal_component
    
    if st.session_state.debug_mode:    # Debugging output        # Debugging output for intersection details
        st.write("No intersection found.")
    return None

def plot_cross_section(point1, point2):
    st.write("Starting plot_cross_section function...")

    # Generate elevation profile
    latitudes = np.linspace(point1['lat'], point2['lat'], num=100)
    longitudes = np.linspace(point1['lon'], point2['lon'], num=100)

    # Get SRTM data
    elevation_data = srtm.get_data()  # Get the SRTM data object
    elevations = [elevation_data.get_elevation(lat, lon) for lat, lon in zip(latitudes, longitudes)]

    st.write("Elevation profile generated.")

    # Calculate the total distance between the two points
    distance_km = haversine_distance(point1['lat'], point1['lon'], point2['lat'], point2['lon'])
    st.write(f"Total distance between points: {distance_km:.2f} km")

    # Create the cross-section plot
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 15), gridspec_kw={'height_ratios': [2, 1]})

    # Plot the street map
    ax1 = plt.subplot(211, projection=ccrs.PlateCarree())
    map_tiles = cimgt.OSM()
    ax1.add_image(map_tiles, 12)

    # Set map extent
    buffer = 0.02
    ax1.set_extent([
        min(point1['lon'], point2['lon']) - buffer,
        max(point1['lon'], point2['lon']) + buffer,
        min(point1['lat'], point2['lat']) - buffer,
        max(point1['lat'], point2['lat']) + buffer
    ])

    # Plot Points 1 and 2
    ax1.plot(point1['lon'], point1['lat'], 'ro', markersize=10, transform=ccrs.PlateCarree(), label='Point 1')
    ax1.plot(point2['lon'], point2['lat'], 'bo', markersize=10, transform=ccrs.PlateCarree(), label='Point 2')

    # Add markers for points
    ax1.add_patch(Circle((point1['lon'], point1['lat']), 0.01, fill=False, edgecolor='red'))
    ax1.add_patch(Circle((point2['lon'], point2['lat']), 0.01, fill=False, edgecolor='blue'))

    # Plot elevation profile
    ax2.plot(np.linspace(0, distance_km, num=100), elevations, color='blue', label='Elevation Profile')

    # Get the height of Point 1 and Point 2
    p1_elevation = point1['height'] + elevation_data.get_elevation(point1['lat'], point1['lon'])
    p2_elevation = point2['height'] + elevation_data.get_elevation(point2['lat'], point2['lon'])

    st.write(f"Point 1 elevation: {p1_elevation:.2f} m")
    st.write(f"Point 2 elevation: {p2_elevation:.2f} m")

    # Draw the line between Point 1 and Point 2
    ax2.plot([0, distance_km], [p1_elevation, p2_elevation], color='black', label='Line from Point 1 to Point 2')
    step = 5 * distance_km / 5
    ray_info = []

    # Generate distance array
    distances = np.linspace(0, distance_km, num=100)

    # Draw subsequent lines from Point 1 to 50 feet below Point 2 until elevation reaches 0
    current_elevation = p2_elevation
    ray_number = 0  # Initialize ray number
    angle = 0  # Initialize

    st.write("Starting ray tracing...")

    # Use tqdm to create a progress bar
    with tqdm(total=90, desc="Processing rays") as pbar:
        while angle > -89.9:
            # Calculate the angle for the ray
            angle = np.degrees(np.arctan2(current_elevation - p1_elevation, distance_km))  # Angle in degrees

            if st.session_state.debug_mode:    # Debugging output
                st.write(f"Processing ray {ray_number + 1} at angle {angle:.2f} degrees")

            # Calculate ray end point
            ray_end = (distance_km, current_elevation)

            # Find intersection
            intersection_point = find_intersection((0, p1_elevation), ray_end, elevations, distances)
            current_km = distance_km
            if intersection_point:
                x_intersect, y_intersect, horizontal_component = intersection_point
                # Plot the ray up to the intersection point
                ax2.plot([0, x_intersect], [p1_elevation, y_intersect], color='black', alpha=0.3)
                # Store ray information
                ray_info.append((ray_number + 1, angle, horizontal_component))
                if st.session_state.debug_mode:    # Debugging output
                    st.write(f"Ray {ray_number + 1} intersects at {x_intersect:.2f} km")
                current_km = x_intersect
            else:
                # If no intersection, plot the full ray
                ax2.plot([0, distance_km], [p1_elevation, current_elevation], color='black', alpha=0.3)
                ray_info.append((ray_number + 1, angle, distance_km))
                if st.session_state.debug_mode:    # Debugging output                
                    st.write(f"Ray {ray_number + 1} does not intersect")
                current_km = distance_km
            
            # Decrease current elevation by 50 feet (converted to meters)
            current_elevation -= step * distance_km / current_km

            ray_number += 1  # Increment ray number
            pbar.update(1)  # Update progress bar

    st.write("Ray tracing completed.")

    ax2.axhline(y=p1_elevation, color='red', linestyle='--', label='Point 1 Height')
    ax2.axhline(y=p2_elevation, color='green', linestyle='--', label='Point 2 Height')

    # Add labels for Point 1 and Point 2 with coordinates
    ax2.text(0, p1_elevation + 5, f'Point 1\n({point1["lat"]:.6f}, {point1["lon"]:.6f})', 
             color='red', fontsize=10, ha='center')
    ax2.text(distance_km, 
             p2_elevation + 5, f'Point 2\n({point2["lat"]:.6f}, {point2["lon"]:.6f})', 
             color='green', fontsize=10, ha='center')

    ax2.set_title('Elevation Profile with Rays Towards Point 2')
    ax2.set_xlabel('Distance (km)')
    ax2.set_ylabel('Elevation (m)')
    ax2.grid()
    ax2.legend()

    # Plot intersection points on the map
    for _, _, intersection_distance in ray_info:
        # Calculate the position of the intersection point
        frac = intersection_distance / distance_km
        lat = point1['lat'] + frac * (point2['lat'] - point1['lat'])
        lon = point1['lon'] + frac * (point2['lon'] - point1['lon'])
        ax1.plot(lon, lat, 'ko', markersize=3, transform=ccrs.PlateCarree())

    ax1.set_title('Map with Intersection Points')
    ax1.legend()

    # Print the ray information table
    if st.session_state.debug_mode:    # Debugging output
        st.write("\nRay Number | Angle (degrees) | Intersection Distance (km)")
        st.write("---------------------------------------------------------")
        for ray_num, angle, intersection_distance in ray_info:
            st.write(f"{ray_num:>10} | {angle:>15.2f} | {intersection_distance:>25.2f}")

    plt.tight_layout()
    st.pyplot(fig)

    st.write("plot_cross_section function completed.")
    
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth's radius in kilometers
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
    return R * c

def line_of_sight(start_lat, start_lon, end_lat, end_lon, start_height, end_height):
    try:
        start_elev = srtm.get_elevation(start_lat, start_lon)
        end_elev = srtm.get_elevation(end_lat, end_lon)
        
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
            inter_elev = srtm.get_elevation(inter_lat, inter_lon)
            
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

@st.cache_data
def generate_los_map(point1, point2, radius_miles=10):
    radius_km = radius_miles * 1.60934
    resolution = 1500
    los_map = np.zeros((resolution, resolution))
    elevations = np.zeros((resolution, resolution))

    center_lat = point1['lat']
    center_lon = point1['lon']

    st.write(f"Center coordinates: {center_lat}, {center_lon}")
    st.write(f"Starting LOS map generation for {resolution}x{resolution} grid")

    total_iterations = resolution * resolution
    start_time = time.time()

    try:
        progress_bar = st.progress(0)
        for i in range(resolution):
            for j in range(resolution):
                angle = 2 * np.pi * i / resolution
                distance = radius_km * (j / (resolution - 1)) ** 2

                target_lat = center_lat + (distance / 111.32) * np.cos(angle)
                target_lon = center_lon + (distance / (111.32 * np.cos(np.radians(center_lat)))) * np.sin(angle)

                if haversine_distance(point1['lat'], point1['lon'], target_lat, target_lon) <= radius_km:
                    elevation = srtm.get_elevation(target_lat, target_lon)
                    elevations[i, j] = elevation if elevation is not None else 0

                    if line_of_sight(point1['lat'], point1['lon'], target_lat, target_lon, point1['height'], 0):
                        los_map[i, j] = 1
                    else:
                        los_map[i, j] = 0
                else:
                    los_map[i, j] = 0
                
                progress = (i * resolution + j + 1) / total_iterations
                progress_bar.progress(progress)

    except Exception as e:
        st.error(f"Error occurred at i={i}, j={j}")
        st.error(f"Current target: lat={target_lat}, lon={target_lon}")
        st.error(f"Exception: {str(e)}")
        raise

    end_time = time.time()
    total_time = end_time - start_time

    st.write("\nLOS map statistics:")
    st.write(f"Total cells: {los_map.size}")
    st.write(f"Visible cells: {np.sum(los_map == 1)}")
    st.write(f"Non-visible cells: {np.sum(los_map == 0)}")
    st.write(f"Total computation time: {total_time:.2f} seconds")

    return los_map, elevations, center_lat, center_lon

def plot_los_map(los_map, elevations, center_lat, center_lon, point1, point2, map_type='street'):
    fig = plt.figure(figsize=(15, 15))
    ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())

    extent_km = 6
    ax.set_extent([point1['lon'] - (extent_km / 111.32), point1['lon'] + (extent_km / 111.32), 
                   point1['lat'] - (extent_km / 111.32), point1['lat'] + (extent_km / 111.32)], 
                  crs=ccrs.PlateCarree())

    if map_type == 'street':
        map_tiles = cimgt.OSM()
    else:
        map_tiles = cimgt.Stamen('terrain')
    
    ax.add_image(map_tiles, 12)

    cmap = colors.ListedColormap(['black', 'none'])
    bounds = [0, 1]
    norm = colors.BoundaryNorm(bounds, cmap.N)

    circle_radius = 10 / 111.32
    ax.add_patch(Circle((point1['lon'], point1['lat']), circle_radius, 
                        fill=False, edgecolor='green', linewidth=2, 
                        transform=ccrs.PlateCarree(), zorder=3, label='10 km Radius'))    

    los_plot = ax.imshow(los_map, cmap=cmap, norm=norm, 
                         extent=[point1['lon'] - (extent_km / 111.32), point1['lon'] + (extent_km / 111.32), 
                                 point1['lat'] - (extent_km / 111.32), point1['lat'] + (extent_km / 111.32)], 
                         transform=ccrs.PlateCarree(), alpha=1.0, zorder=2)

    ax.text(point1['lon'], point1['lat'], 'Point 1', color='red', fontweight='bold', 
            ha='right', va='bottom', transform=ccrs.PlateCarree())
    ax.text(point2['lon'], point2['lat'], 'Point 2', color='blue', fontweight='bold', 
            ha='left', va='top', transform=ccrs.PlateCarree())

    plt.title('Line of Sight Map ({} Background)'.format('Street' if map_type == 'street' else 'Topographic'))
    
    gl = ax.gridlines(draw_labels=True, linestyle='--', color='gray', alpha=0.5, zorder=4)
    gl.top_labels = False
    gl.right_labels = False
    gl.xformatter = LONGITUDE_FORMATTER
    gl.yformatter = LATITUDE_FORMATTER

    ax.plot([], [], color='red', linewidth=2, label='Point 1 (1km radius)')
    ax.plot([], [], color='blue', linewidth=2, label='Point 2 (1km radius)')
    ax.plot([], [], color='black', linewidth=5, label='No line of sight')
    ax.plot([], [], color='orange', linewidth=2, label='10 km Radius')
    ax.legend(loc='upper right')

    return fig


