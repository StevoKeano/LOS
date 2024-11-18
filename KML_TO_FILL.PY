import os
import numpy as np
import folium
from fastkml import kml
from scipy.interpolate import griddata, NearestNDInterpolator

def read_kml(file_path):
    with open(file_path, 'rb') as file:
        doc = file.read()
    k = kml.KML()
    k.from_string(doc)
    return k

def extract_elevation(kml_data):
    elevations = []
    for feature in kml_data.features():
        for placemark in feature.features():
            if hasattr(placemark, 'geometry'):
                coords = list(placemark.geometry.coords)
                for coord in coords:
                    elevations.append((coord[0], coord[1], coord[2]))  # (longitude, latitude, elevation)
    return elevations

def meters_to_feet(meters):
    return round(meters * 3.28084)  # Convert meters to feet and round

def create_contour_map(elevations, output_path):
    # Extract longitude, latitude, and elevation into separate lists
    longitudes = [e[0] for e in elevations]
    latitudes = [e[1] for e in elevations]
    z_values = [meters_to_feet(e[2]) for e in elevations]  # Convert elevation to feet

    # Create a grid for contouring
    grid_lon = np.linspace(min(longitudes), max(longitudes), 100)
    grid_lat = np.linspace(min(latitudes), max(latitudes), 100)

    # Interpolate elevation data onto the grid
    grid_z = griddata((longitudes, latitudes), z_values, (grid_lon[None, :], grid_lat[:, None]), method='cubic')

    # Fill NaN values in grid_z using nearest neighbor interpolation
    if np.any(np.isnan(grid_z)):
        print("Interpolating NaN values in elevation grid...")
        interpolator = NearestNDInterpolator((longitudes, latitudes), z_values)
        grid_z[np.isnan(grid_z)] = interpolator(grid_lon[None, :], grid_lat[:, None])[np.isnan(grid_z)]

    # Define the northernmost elevation and southernmost elevation
    northernmost_elevation = max(z_values)
    southernmost_elevation = northernmost_elevation - 10  # Sloping down by 10 feet
    
    # Create a plane that is flat at northernmost elevation across all x-coordinates
    plane_z = np.full(grid_z.shape, northernmost_elevation)  # Flat plane at northernmost elevation
    
    # Adjust the southern edge of the plane to be 10 feet lower
    plane_z[-1, :] -= 10  # Lower the southern edge of the plane by 10 feet

    # Calculate area of each cell in square feet
    lon_diff = np.abs(grid_lon[1] - grid_lon[0]) * 69 * 5280 * np.cos(np.radians(np.mean(latitudes)))  # Approximate conversion from degrees to feet
    lat_diff = np.abs(grid_lat[1] - grid_lat[0]) * 69 * 5280  # Approximate conversion from degrees to feet
    cell_area_sqft = lon_diff * lat_diff

    # Calculate volume between plane_z and grid_z
    volume_cells = (plane_z - grid_z) * cell_area_sqft  # Volume for each cell (in cubic feet)
    
    total_volume = np.sum(volume_cells[volume_cells > 0])  # Sum positive volumes only

    # Debugging output for volume calculation
    print("Max elevation in grid_z:", np.nanmax(grid_z))
    print("Min elevation in grid_z:", np.nanmin(grid_z))
    print("Plane elevation at northern edge:", northernmost_elevation)
    print("Plane elevation at southern edge:", southernmost_elevation)
    
    print(f"Calculated total volume between contour and plane: {total_volume:.2f} cubic feet")

    # Create a folium map centered around the average location
    m = folium.Map(location=[np.mean(latitudes), np.mean(longitudes)], zoom_start=13)

    # Add contour lines to the map
    for i in range(len(grid_lon)-1):
        for j in range(len(grid_lat)-1):
            if grid_z[j][i] is not None:
                folium.Polygon(
                    locations=[
                        [grid_lat[j], grid_lon[i]],
                        [grid_lat[j], grid_lon[i+1]],
                        [grid_lat[j+1], grid_lon[i+1]],
                        [grid_lat[j+1], grid_lon[i]],
                    ],
                    color='blue',
                    fill=True,
                    fill_opacity=0.5,
                    popup=f'Elevation: {grid_z[j][i]:.2f} ft'
                ).add_to(m)

    # Draw all four sides of the plane as a polygon on the map for QC check
    plane_coords = [
        [max(latitudes), min(longitudes)],   # NW corner
        [max(latitudes), max(longitudes)],   # NE corner
        [max(latitudes) - (max(latitudes) - min(latitudes)), max(longitudes)],  # SE corner
        [max(latitudes) - (max(latitudes) - min(latitudes)), min(longitudes)],  # SW corner
    ]

    folium.Polygon(
        locations=plane_coords,
        color='red',
        fill=True,
        fill_opacity=0.3,
        popup='Plane from ' + str(northernmost_elevation) + ' ft to ' + str(southernmost_elevation) + ' ft'
    ).add_to(m)

    # Save the map to an HTML file
    m.save(output_path)
    print(f"Contour map has been saved to {output_path}")

# Hardcoded file path for KML
kml_file_path = '/storage/emulated/0/Download/Spicewood Split.kml'

# Specify the output path for the HTML contour map
output_html_path = '/storage/emulated/0/Download/contourmap.html'

# Read KML data
kml_data = read_kml(kml_file_path)

# Extract elevation data from KML
elevation_data = extract_elevation(kml_data)

# Create and save the contour map
create_contour_map(elevation_data, output_html_path)

# Check if the contour map HTML file exists
if os.path.exists(output_html_path):
    print(f"The file {output_html_path} exists.")
    
    # Start a simple HTTP server to serve the HTML file (using port 8003)
    os.chdir('/storage/emulated/0/Download/')
    os.system('python3 -m http.server 8003 &')  # Run this in background

    print("Serving files at http://localhost:8003")
else:
    print(f"The file {output_html_path} does NOT exist.")
