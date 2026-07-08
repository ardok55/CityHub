import os
import requests


def get_trafic():

    api_key = os.getenv("TOMTOM_API_KEY")

    # Coordonnées centre de Nancy
    lat = 48.6921
    lon = 6.1844

    url = (
        "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json"
        f"?key={api_key}"
        f"&point={lat},{lon}"
    )

    r = requests.get(url)

    print("STATUS =", r.status_code)

    data = r.json()

    print(data)

    return {
        "vitesse": data["flowSegmentData"]["currentSpeed"],
        "vitesse_libre": data["flowSegmentData"]["freeFlowSpeed"],
        "congestion": (
            data["flowSegmentData"]["freeFlowSpeed"]
            - data["flowSegmentData"]["currentSpeed"]
        )
    }
