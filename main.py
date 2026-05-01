import streamlit as st
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Port Phillip Bay Marks", layout="wide")

st.title("⚓ Port Phillip Bay Navigation Marks")
st.caption("Mark positions are approximate and for reference only — not for navigational purposes.")

# All marks from the course book (version 9.0)
# Coordinates converted from DMS to decimal degrees
marks = [
    # Name, description, lat, lon
    ("A Mark", "Laid mark set 250m south of Gellibrand Shoal Mark", None, None),
    ("Carrum #2", "Special Purpose Buoy", -38.0511, 145.0814),
    ("Centre Mark", "Special Purpose Buoy – X top mark", -38.0586, 144.8725),
    ("Channel 7 (Ch.7)", "Port of Melbourne Channel Pile", -37.8972, 144.9287),
    ("Channel 9 (Ch.9)", "Port of Melbourne Channel Pile", -37.8865, 144.9296),
    ("Channel 11 (Ch.11)", "Port of Melbourne Channel Pile", -37.8782, 144.9293),
    ("Channel 17a (Ch.17a)", "Port of Melbourne Channel Pile", -37.8590, 144.9197),
    ("Channel 19 (Ch.19)", "Port of Melbourne Channel Pile", -37.8580, 144.9167),
    ("Channel 71 (Ch.71)", "Port of Melbourne Channel Pile", -37.8677, 144.9293),
    ("Channel 72 (Ch.72)", "Port of Melbourne Channel Pile", -37.8620, 144.9278),
    ("Channel 73 (Ch.73)", "Port of Melbourne Channel Pile", -37.8620, 144.9295),
    ("Channel 74 (Ch.740)", "Port of Melbourne Channel Pile", -37.8550, 144.9280),
    ("Channel 75 (Ch.75)", "Port of Melbourne Channel Pile", -37.8549, 144.9300),
    ("Channel 76 (Ch.76)", "Port of Melbourne Channel Pile", -37.8515, 144.9270),
    ("Gellibrand Shoal Mark", "An East Cardinal Mark", -37.8760, 144.9150),
    ("Outer Anchorage", "A pile with a light frame", -37.9485, 144.8582),
    ("P2", "A yellow buoy marked P2", -37.9243, 144.8865),
    ("P3", "A pile with light frame", -37.8897, 144.8808),
    ("Pt Cook East Cardinal Mark", "An East Cardinal Mark", -37.9263, 144.8149),
    ("Pt Cook Sanctuary Limit Mark", "Yellow special purpose beacon", -37.9290, 144.8115),
    ("Pt Cook South Pile", "Yellow Pile, top mark shape - X shape", -37.9290, 144.8115),
    ("R2", "Yellow light Buoy marked R2", -37.9090, 144.9390),
    ("R3", "Yellow light Buoy marked R3", -37.8850, 144.9372),
    ("R4", "Yellow Buoy located", -37.8512, 144.9227),
    ("RMYS A", "Yellow Special Purpose Buoy", -37.8650, 144.9578),
    ("RMYS B", "Yellow Special Purpose Buoy", -37.8863, 144.8700),
    ("RMYS C", "Yellow Special Purpose Buoy", -37.8698, 144.9402),
    ("RMYS D", "Yellow Special Purpose Buoy", -37.8580, 144.9578),
    ("RMYS E", "Yellow Special Purpose Buoy", -37.8692, 144.9632),
    ("RMYS F", "Yellow Special Purpose Buoy", -37.8932, 144.9383),
    ("RMYS G", "Yellow Special Purpose Buoy", -37.8500, 144.9375),
    ("RMYS H", "Yellow Special Purpose Buoy", -37.8641, 144.9615),
    ("SB3", "Special Purpose or General Buoy", -37.8747, 144.9385),
    ("Spoil Ground", "A yellow buoy", -37.9842, 144.8842),
    ("SYC 5", "Special Purpose Buoy – X top mark", -37.9803, 144.8730),
    ("T25", "Yellow Transit Lane Mark", -37.8747, 144.9265),
    ("T28", "Yellow Transit Lane Mark", -37.8719, 144.9200),
    ("Uniform", "RYCV laid mark", -37.9274, 144.9161),
    ("V Mark", "Volvo Finish mark – Yellow Special Purpose Buoy", -37.8633, 144.9250),
    ("Xray", "RYCV laid mark", -37.8547, 144.9162),
    ("Zulu", "RYCV laid mark", -37.9033, 144.8544),
]

# Filter out marks without coordinates
plotted = [(n, d, lat, lon) for n, d, lat, lon in marks if lat is not None]
skipped = [(n, d) for n, d, lat, lon in marks if lat is None]

# Sidebar filters
st.sidebar.header("Filter Marks")
search = st.sidebar.text_input("Search by name or type", "")

mark_types = {
    "RYCV Marks": ["Uniform", "Xray", "Zulu"],
    "RMYS Buoys": [n for n, *_ in plotted if n.startswith("RMYS")],
    "Channel Piles": [n for n, *_ in plotted if "Channel" in n],
    "Racing Marks (R/P)": [n for n, *_ in plotted if n.startswith(("R", "P")) and len(n) <= 3],
}

selected_types = st.sidebar.multiselect(
    "Filter by category",
    options=list(mark_types.keys()),
    default=[]
)

# Apply filters
def should_show(name, desc):
    if search and search.lower() not in name.lower() and search.lower() not in desc.lower():
        return False
    if selected_types:
        matched = any(name in mark_types[t] for t in selected_types)
        if not matched:
            return False
    return True

filtered = [(n, d, lat, lon) for n, d, lat, lon in plotted if should_show(n, d)]

st.sidebar.markdown(f"**Showing {len(filtered)} of {len(plotted)} marks**")

# Colour coding by type
def marker_color(name, desc):
    if name.startswith("RMYS"):
        return "orange"
    if "Channel" in name:
        return "blue"
    if name in ["Uniform", "Xray", "Zulu"]:
        return "purple"
    if "Cardinal" in desc:
        return "black"
    if name.startswith(("R2","R3","R4","P2","P3")):
        return "red"
    if "Transit" in desc:
        return "green"
    return "cadetblue"

# Build map centred on Port Phillip Bay
# Base layer: ESRI Ocean basemap — colourful nautical-style chart
m = folium.Map(
    location=[-37.93, 144.93],
    zoom_start=11,
    tiles=None,
)

# ESRI Ocean (colourful nautical basemap — depth shading, reefs, soundings style)
folium.TileLayer(
    tiles="https://services.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{z}/{y}/{x}",
    attr="ESRI Ocean Basemap",
    name="🌊 ESRI Ocean (default)",
    overlay=False,
    control=True,
).add_to(m)

# OpenSeaMap overlay — adds nautical symbols, buoys, depth contours on top
folium.TileLayer(
    tiles="https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png",
    attr="OpenSeaMap contributors",
    name="⚓ OpenSeaMap Overlay",
    overlay=True,
    control=True,
    opacity=0.9,
).add_to(m)

# ESRI Ocean Reference (labels on top of the ocean base)
folium.TileLayer(
    tiles="https://services.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Reference/MapServer/tile/{z}/{y}/{x}",
    attr="ESRI Ocean Reference",
    name="🗺️ ESRI Ocean Labels",
    overlay=True,
    control=True,
    opacity=1.0,
).add_to(m)

# Alternative: OpenStreetMap for comparison
folium.TileLayer("OpenStreetMap", name="OpenStreetMap", overlay=False, control=True).add_to(m)

folium.LayerControl(collapsed=False).add_to(m)

for name, desc, lat, lon in filtered:
    color = marker_color(name, desc)
    folium.Marker(
        location=[lat, lon],
        popup=folium.Popup(f"<b>{name}</b><br>{desc}<br><small>{lat:.4f}S, {lon:.4f}E</small>", max_width=220),
        tooltip=name,
        icon=folium.Icon(color=color, icon="anchor", prefix="fa"),
    ).add_to(m)

# Legend
legend_html = """
<div style="position:fixed;bottom:30px;left:30px;z-index:1000;background:white;
     padding:12px 16px;border-radius:8px;border:1px solid #ccc;font-size:13px;line-height:1.8">
  <b>Legend</b><br>
  🔵 Channel Piles<br>
  🟠 RMYS Buoys<br>
  🟣 RYCV Marks<br>
  ⚫ Cardinal Marks<br>
  🔴 R / P Marks<br>
  🟢 Transit Marks<br>
  🔷 Other
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

col1, col2 = st.columns([3, 1])

with col1:
    st_folium(m, width=None, height=680, returned_objects=[])

with col2:
    st.subheader("Mark List")
    for name, desc, lat, lon in filtered:
        with st.expander(name):
            st.write(f"**Type:** {desc}")
            st.write(f"**Lat:** {lat:.4f}°S")
            st.write(f"**Lon:** {lon:.4f}°E")

    if skipped:
        st.divider()
        st.caption("⚠️ Marks without coordinates (not plotted):")
        for name, desc in skipped:
            st.caption(f"• {name} — {desc}")