import streamlit as st
import importlib

# List of required packages for Cartopy
required_packages = {
    "cartopy": "Cartopy is a library for cartographic projections and geospatial data visualization.",
    "geos": "GEOS is required for geometric operations.",
    "shapely": "Shapely is used for manipulation and analysis of planar geometric objects.",
    "pyshp": "PyShp is for reading and writing ESRI Shapefiles.",
    "pyproj": "Pyproj is a Python interface to PROJ.",
    "matplotlib": "Matplotlib is required for plotting.",
    "pillow": "Pillow is used for image processing.",
    "scipy": "SciPy is a library for scientific computing.",
    "owslib": "OWSLib is for working with OGC web services.",
    "fiona": "Fiona is for reading and writing vector data.",
}

# Function to check if a package is installed
def check_package(package_name):
    try:
        importlib.import_module(package_name)
        return True
    except ImportError:
        return False

# Streamlit app
st.title("Cartopy Dependency Checker")

st.write("Checking for required packages for Cartopy...")

# Check each package and display the results
for package, description in required_packages.items():
    if check_package(package):
        st.success(f"✅ {package} is installed. {description}")
    else:
        st.error(f"❌ {package} is NOT installed. {description}")

st.write("If any packages are missing, please install them using pip or conda.")