import json
import os
import folium
import streamlit as st
from streamlit_folium import st_folium
from los_analysis import line_of_sight, plot_cross_section
from utils import get_elevation_data

APP_VERSION = "v0.1.0"
EDIT_MODES = ("Edit Point 1", "Edit Point 2", "Read Only (No Edit)")

DEFAULT_SETTINGS = {
    "point1": {"lat": 30.341325, "lon": -98.015857, "height": 10.0},
    "point2": {"lat": 30.356805, "lon": -97.991695, "height": 15.0},
}

st.set_page_config(
    page_title="Line of Sight Analysis",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://lineofsite.streamlit.app",
        "Report a bug": "https://github.com/StevoKeano/LOS/issues/1",
        "About": (
            "# Line of Sight Analysis\n"
            "Choose **Edit Point 1** or **Edit Point 2**, click the map to set "
            "coordinates, or switch to **Read Only (No Edit)** to lock changes."
        ),
    },
)


def load_last_settings():
    """Load the last used settings from a JSON file."""
    if os.path.exists("last_settings.json"):
        with open("last_settings.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "point1": dict(DEFAULT_SETTINGS["point1"]),
        "point2": dict(DEFAULT_SETTINGS["point2"]),
    }


def save_settings(settings):
    """Save the current settings to a JSON file."""
    with open("last_settings.json", "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


def sync_point_widget_keys(point_num: int, point_data: dict):
    """Keep keyed number_input session values aligned with point state."""
    st.session_state[f"lat{point_num}"] = float(point_data["lat"])
    st.session_state[f"lon{point_num}"] = float(point_data["lon"])
    st.session_state[f"height{point_num}"] = float(point_data["height"])


def main():
    st.title("Line of Sight Analysis")
    st.markdown(
        "[ⓘ](https://github.com/StevoKeano/LOS)",
        help="https://github.com/StevoKeano/LOS",
    )

    last_settings = load_last_settings()

    # Initialize session state variables
    if "debug_mode" not in st.session_state:
        st.session_state.debug_mode = False
    if "analysis_done" not in st.session_state:
        st.session_state.analysis_done = False
    if "point1" not in st.session_state:
        st.session_state.point1 = {
            "lat": float(last_settings["point1"]["lat"]),
            "lon": float(last_settings["point1"]["lon"]),
            "height": float(last_settings["point1"]["height"]),
        }
    if "point2" not in st.session_state:
        st.session_state.point2 = {
            "lat": float(last_settings["point2"]["lat"]),
            "lon": float(last_settings["point2"]["lon"]),
            "height": float(last_settings["point2"]["height"]),
        }
    if "elevation_data" not in st.session_state:
        st.session_state.elevation_data = None
    if "last_click_signature" not in st.session_state:
        st.session_state.last_click_signature = None

    # Initialize widget keys on first load
    for idx, pt in ((1, st.session_state.point1), (2, st.session_state.point2)):
        if f"lat{idx}" not in st.session_state:
            sync_point_widget_keys(idx, pt)

    # Top controls: edit mode & debug toggle
    ctrl_col1, ctrl_col2 = st.columns([3, 1])
    with ctrl_col1:
        edit_mode = st.radio(
            "Map & Coordinate Edit Mode",
            EDIT_MODES,
            horizontal=True,
            key="edit_mode",
        )
    with ctrl_col2:
        st.session_state.debug_mode = st.checkbox(
            "Debug Mode", value=st.session_state.debug_mode
        )

    is_read_only = edit_mode == "Read Only (No Edit)"

    # Build map first so a click updates state before rendering number inputs
    map_center = [
        (st.session_state.point1["lat"] + st.session_state.point2["lat"]) / 2,
        (st.session_state.point1["lon"] + st.session_state.point2["lon"]) / 2,
    ]
    m = folium.Map(location=map_center, zoom_start=12, tiles="OpenStreetMap")

    folium.TileLayer(
        tiles=(
            "https://server.arcgisonline.com/ArcGIS/rest/services/"
            "World_Imagery/MapServer/tile/{z}/{y}/{x}"
        ),
        attr="Esri",
        name="Satellite",
        overlay=False,
        control=True,
    ).add_to(m)

    folium.Marker(
        [st.session_state.point1["lat"], st.session_state.point1["lon"]],
        popup="Point 1",
        tooltip="Point 1",
        icon=folium.Icon(color="red"),
    ).add_to(m)
    folium.Marker(
        [st.session_state.point2["lat"], st.session_state.point2["lon"]],
        popup="Point 2",
        tooltip="Point 2",
        icon=folium.Icon(color="blue"),
    ).add_to(m)
    folium.PolyLine(
        locations=[
            [st.session_state.point1["lat"], st.session_state.point1["lon"]],
            [st.session_state.point2["lat"], st.session_state.point2["lon"]],
        ],
        color="red",
        weight=2,
        opacity=0.8,
    ).add_to(m)

    folium.LayerControl().add_to(m)

    map_col, form_col = st.columns([1.3, 1])

    with map_col:
        if is_read_only:
            st.caption("Read Only mode active: map clicks will not change coordinates.")
        else:
            st.caption(
                f"Click anywhere on the map to update **{edit_mode.replace('Edit ', '')}**."
            )

        clicked_data = st_folium(
            m,
            width=700,
            height=480,
            returned_objects=["last_clicked"],
            key="los_map",
        )

        if clicked_data and clicked_data.get("last_clicked"):
            lat = clicked_data["last_clicked"].get("lat")
            lon = clicked_data["last_clicked"].get("lng")
            if lat is not None and lon is not None:
                click_sig = (round(float(lat), 7), round(float(lon), 7))
                if click_sig != st.session_state.last_click_signature:
                    st.session_state.last_click_signature = click_sig
                    if edit_mode == "Edit Point 1":
                        st.session_state.point1["lat"] = float(lat)
                        st.session_state.point1["lon"] = float(lon)
                        sync_point_widget_keys(1, st.session_state.point1)
                    elif edit_mode == "Edit Point 2":
                        st.session_state.point2["lat"] = float(lat)
                        st.session_state.point2["lon"] = float(lon)
                        sync_point_widget_keys(2, st.session_state.point2)

    with form_col:
        st.subheader("Point 1 (Red)")
        p1_c1, p1_c2, p1_c3 = st.columns(3)
        with p1_c1:
            st.session_state.point1["lat"] = st.number_input(
                "Lat 1", format="%.6f", disabled=is_read_only, key="lat1"
            )
        with p1_c2:
            st.session_state.point1["lon"] = st.number_input(
                "Lon 1", format="%.6f", disabled=is_read_only, key="lon1"
            )
        with p1_c3:
            st.session_state.point1["height"] = st.number_input(
                "Height 1 (m)", min_value=0.0, disabled=is_read_only, key="height1"
            )

        st.subheader("Point 2 (Blue)")
        p2_c1, p2_c2, p2_c3 = st.columns(3)
        with p2_c1:
            st.session_state.point2["lat"] = st.number_input(
                "Lat 2", format="%.6f", disabled=is_read_only, key="lat2"
            )
        with p2_c2:
            st.session_state.point2["lon"] = st.number_input(
                "Lon 2", format="%.6f", disabled=is_read_only, key="lon2"
            )
        with p2_c3:
            st.session_state.point2["height"] = st.number_input(
                "Height 2 (m)", min_value=0.0, disabled=is_read_only, key="height2"
            )

    if st.button("Generate Analysis", type="primary"):
        st.session_state.elevation_data = get_elevation_data()
        los_result = line_of_sight(
            st.session_state.point1["lat"],
            st.session_state.point1["lon"],
            st.session_state.point2["lat"],
            st.session_state.point2["lon"],
            st.session_state.point1["height"],
            st.session_state.point2["height"],
            st.session_state.elevation_data,
        )
        st.session_state.analysis_done = True
        st.session_state.los_result = los_result

        save_settings(
            {
                "point1": st.session_state.point1,
                "point2": st.session_state.point2,
            }
        )

    if st.session_state.analysis_done:
        st.subheader("Analysis Results")
        status_text = "Clear" if st.session_state.los_result else "Obstructed"
        st.write(f"**Line of Sight:** {status_text}")

        plot_cross_section(
            st.session_state.point1,
            st.session_state.point2,
            st.session_state.elevation_data,
        )

        if st.session_state.debug_mode:
            st.subheader("Debug Information")
            st.write("Edit Mode:", edit_mode)
            st.write("Point 1:", st.session_state.point1)
            st.write("Point 2:", st.session_state.point2)
            st.write("Line of Sight Result:", st.session_state.los_result)

    st.divider()
    st.caption(
        f"Version `{APP_VERSION}` — Notice: When new versions are pushed to "
        "[StevoKeano/LOS](https://github.com/StevoKeano/LOS), Streamlit "
        "Community Cloud automatically rebuilds and updates; refresh your browser "
        "tab if you still see an older build."
    )


if __name__ == "__main__":
    main()