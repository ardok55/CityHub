import os
import requests


def get_weather():
    api_key = os.getenv("OPENWEATHER_API_KEY")

    url = (
        "https://api.openweathermap.org/data/2.5/weather"
        "?q=Nancy,FR"
        "&units=metric"
        f"&appid={api_key}"
    )

    r = requests.get(url)
    data = r.json()

    if r.status_code != 200:
        raise Exception(f"Erreur API météo : {data}")

    return {
        "temperature": data["main"]["temp"],
        "humidite": data["main"]["humidity"],
    }