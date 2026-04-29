"""Weather service - fetches live data with safe fallback."""
import requests

# Note: Replace with a valid key. Free tier from openweathermap.org
API_KEY = "d9342513565c9925c51925df1440f515"

# Seasonal defaults by rough climate zone
CITY_DEFAULTS = {
    "delhi": {"temperature": 28, "rainfall": 10},
    "mumbai": {"temperature": 30, "rainfall": 80},
    "bangalore": {"temperature": 24, "rainfall": 30},
    "chennai": {"temperature": 32, "rainfall": 20},
    "kolkata": {"temperature": 30, "rainfall": 50},
    "hyderabad": {"temperature": 27, "rainfall": 15},
    "pune": {"temperature": 26, "rainfall": 20},
}


def get_weather(city: str) -> dict:
    """
    Try to fetch live weather. Return safe defaults on failure.
    """
    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric"
        )
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "temperature": round(data["main"]["temp"], 1),
                "humidity": data["main"]["humidity"],
                "rainfall": data.get("rain", {}).get("1h", 0),
            }
        print(f"Weather API status {response.status_code} for '{city}'")
    except Exception as e:
        print(f"Weather fetch error: {e}")

    # Fallback: city lookup or global default
    defaults = CITY_DEFAULTS.get(city.lower().strip(), {"temperature": 25, "rainfall": 0})
    return {**defaults, "humidity": 60, "source": "default"}
