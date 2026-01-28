import folium
from folium.features import DivIcon
import ast
import numpy as np
from geopy import distance

colormap_red = {"main": "#ff7f00", "second": "black"}

colormap_blue = {"main": "#1f78b4", "second": "black"}


def get_map_center(records):
    coords = np.array([[float(p["lat"]), float(p["lon"])] for p in records])
    return (coords.min(axis=0) + coords.max(axis=0)) / 2


def calc_bbox_sides(lat_min, lat_max, lon_min, lon_max):
    lat_dist = distance.geodesic((lat_min, lon_min), (lat_max, lon_min)).meters
    lon_dist = distance.geodesic((lat_min, lon_min), (lat_min, lon_max)).meters
    return lat_dist, lon_dist


def simple_clusters(records):
    coords = np.array(
        [[float(record["lat"]), float(record["lon"])] for record in records]
    )
    return {
        row["address"]: np.where(np.abs((coord - coords).sum(axis=1).ravel()) < 0.001)[
            0
        ]
        for row, coord in zip(records, coords)
    }


def add_records_to_map(m, records, colormap):
    for p in records:
        if p["bbox"]:
            lat_min, lat_max, lon_min, lon_max = map(float, ast.literal_eval(p["bbox"]))
            lat_dist, lon_dist = calc_bbox_sides(lat_min, lat_max, lon_min, lon_max)
            if (lat_dist > 200) or (lon_dist > 200):
                folium.Rectangle(
                    bounds=[[lat_min, lon_min], [lat_max, lon_max]],
                    color=colormap["main"],
                    weight=2,
                    fill=False,
                    opacity=0.9,
                ).add_to(m)

        folium.CircleMarker(
            radius=10,
            location=[p["lat"], p["lon"]],
            color=colormap["main"],
            fill=True,
            weight=2,
            fill_opacity=0.5,
            popup=p["address"],
            tooltip=p["found_address"]
        ).add_to(m)

        # if dist < 100m -> comma sep
        folium.Marker(
            location=[p["lat"], p["lon"]],
            icon=DivIcon(
                icon_size=(20, 20),
                icon_anchor=(-5, np.random.randint(0, 20)),
                html=f"""
                <div style="
                    font-size: 16pt;
                    font-weight: bold;
                    color: {colormap["second"]};
                    -webkit-text-stroke: 0.5px white;
                ">{p["num"]}</div>""",
            ),
        ).add_to(m)


def plot(main_records, other_records, tiles="OpenStreetMap"):
    center_lat, center_lon = get_map_center(main_records)

    # all_records = main_records + other_records
    # clusters = simple_clusters(all_records)

    m = folium.Map(location=[center_lat, center_lon], zoom_start=12, tiles=tiles)

    add_records_to_map(m, main_records, colormap_red)
    add_records_to_map(m, other_records, colormap_blue)

    m.save("map.html")
