from pathlib import Path

from geopy.extra.rate_limiter import RateLimiter
from geopy.geocoders import Nominatim, Photon  # noqa

DELAY_SEC = 2


def process_input_file(filepath: Path, save_filepath: Path, update: bool = True):
    nominatim_service = Nominatim(user_agent="misha.turkin.2000@gmail.com")
    geolocator = RateLimiter(nominatim_service.geocode, min_delay_seconds=DELAY_SEC)
    main_addresses, other_addresses = read_file(filepath)
    len_main_addresses, len_other_addresses = len(main_addresses), len(other_addresses)
    len_total = len_main_addresses + len_other_addresses
    print(
        f"main_addresses: {len_main_addresses}; other_addresses: {len_other_addresses}"
    )
    if update:
        print(f"Estimated time for processing: up to {DELAY_SEC * len_total} seconds")
        update_geo(main_addresses, geolocator)
        update_geo(other_addresses, geolocator)

        save_to_file(main_addresses, other_addresses, save_filepath)


def save_to_file(main_addresses, other_addresses, filepath: Path):
    with open(filepath, mode="w", encoding="utf-8") as file:
        file.writelines([address_rec_to_str(rec) for rec in main_addresses])
        file.write("\n[other]\n")
        file.writelines([address_rec_to_str(rec) for rec in other_addresses])


def address_rec_to_str(address_rec):
    return "{num}. {address}; {found_address}; {lat}; {lon}; {bbox};\n".format(
        **address_rec
    )


def read_file(filepath: Path):
    with open(filepath, encoding="utf-8") as file:
        file_content = file.read()

    lines = file_content.split("\n")
    main_addresses, other_addresses = parse_lines(lines)
    return main_addresses, other_addresses


def parse_lines(lines: list):
    main, other = [], []
    target = main

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line == "[other]":
            target = other
            continue

        try:
            num_str, rest = line.split(".", 1)
            num = int(num_str)
        except ValueError:
            print("Bad line:", line)
            continue

        parts = [p.strip() for p in rest.split(";") if p.strip()]

        rec = {
            "num": num,
            "address": "",
            "found_address": "",
            "lat": "",
            "lon": "",
            "bbox": "",
        }

        if len(parts) == 5:
            rec.update(
                {
                    "address": parts[0],
                    "found_address": parts[1],
                    "lat": parts[2],
                    "lon": parts[3],
                    "bbox": parts[4],
                }
            )

        elif len(parts) == 1:
            rec.update({"address": parts[0]})

        else:
            print("Malformed:", line)
            continue

        target.append(rec)

    return main, other


def update_geo(recs, geolocator):
    for rec in recs:
        if rec["lat"] and rec["lon"]:
            continue

        print("Update:", rec["address"])
        loc = geolocator(rec["address"])
        if not loc:
            print("NOT FOUND:", rec["address"])
            rec.update(
                {
                    "found_address": "",
                    "lat": "",
                    "lon": "",
                    "bbox": "",
                }
            )

        else:
            rec.update(
                {
                    "found_address": loc.address,
                    "lat": loc.latitude,
                    "lon": loc.longitude,
                    "bbox": loc.raw.get("boundingbox"),
                }
            )
