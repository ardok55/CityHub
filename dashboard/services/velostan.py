import requests


def get_stations():

    infos_url = (
        "https://api.cyclocity.fr/contracts/nancy/gbfs/v2/"
        "station_information.json"
    )

    status_url = (
        "https://api.cyclocity.fr/contracts/nancy/gbfs/v2/"
        "station_status.json"
    )

    infos = requests.get(infos_url).json()
    status = requests.get(status_url).json()

    stations = {}

    for station in infos["data"]["stations"]:
        stations[station["station_id"]] = {
            "nom": station["name"],
            "lat": station["lat"],
            "lon": station["lon"],
        }

    for station in status["data"]["stations"]:

        station_id = station["station_id"]

        if station_id in stations:

            stations[station_id]["velos"] = (
                station["num_bikes_available"]
            )

            stations[station_id]["places"] = (
                station["num_docks_available"]
            )

    return list(stations.values())