"""
Módulo de integración con la API Open-Meteo.
Obtiene datos meteorológicos actuales y sugiere parámetros p y f
para la simulación de incendios forestales.
"""

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_coordinates(city: str) -> tuple[float, float]:
    """
    Obtiene las coordenadas geográficas de una ciudad.

    Parámetros:
        city: nombre de la ciudad

    Retorna:
        (latitud, longitud)

    Lanza:
        ValueError si la ciudad no se encuentra
    """
    response = requests.get(
        GEOCODING_URL,
        params={"name": city, "count": 1, "language": "es"},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    if not data.get("results"):
        raise ValueError(f"Ciudad '{city}' no encontrada.")

    result = data["results"][0]
    return result["latitude"], result["longitude"]


def get_weather(lat: float, lon: float) -> dict:
    """
    Obtiene datos meteorológicos actuales para unas coordenadas.

    Parámetros:
        lat: latitud
        lon: longitud

    Retorna:
        dict con temperature, windspeed y relativehumidity
    """
    response = requests.get(
        WEATHER_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current_weather": True,
            "hourly": "relativehumidity_2m",
            "forecast_days": 1,
        },
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    current = data["current_weather"]
    humidity = data["hourly"]["relativehumidity_2m"][0]

    return {
        "temperature": current["temperature"],
        "windspeed": current["windspeed"],
        "relativehumidity": humidity,
    }


def suggest_parameters(weather: dict) -> dict:
    """
    Sugiere los parámetros p y f a partir de los datos meteorológicos.

    Lógica:
        - Viento fuerte (> 30 km/h) → reduce p
        - Humedad alta (> 70%)      → aumenta p y f
        - Temperatura alta (> 35°C) → aumenta f

    Parámetros:
        weather: dict con temperature, windspeed, relativehumidity

    Retorna:
        dict con p, f y los datos meteorológicos usados
    """
    p = 0.05
    f = 0.001

    temp = weather["temperature"]
    wind = weather["windspeed"]
    humidity = weather["relativehumidity"]

    if wind > 30:
        p = max(0.01, p - 0.02)

    if humidity > 70:
        p = min(0.3, p + 0.03)
        f = min(0.05, f + 0.002)

    if temp > 35:
        f = min(0.05, f + 0.003)

    return {
        "p": round(p, 4),
        "f": round(f, 4),
        "weather": weather,
    }


def get_suggested_params(city: str) -> dict:
    """
    Función principal: dada una ciudad, devuelve p y f sugeridos.

    Parámetros:
        city: nombre de la ciudad

    Retorna:
        dict con p, f y datos meteorológicos
    """
    lat, lon = get_coordinates(city)
    weather = get_weather(lat, lon)
    return suggest_parameters(weather)