import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

APP_DIR = Path(__file__).parent
TITLE = os.getenv("APP_TITLE", "Exoplanet Explorer")
TEAM_NAME = os.getenv("TEAM_NAME", "IT-390 Exoplanet Team")

app = FastAPI(title=TITLE)


class Planet(BaseModel):
    id: str
    name: str
    host_star: str
    discovery_method: str
    discovery_year: int
    source: str


PLANETS = [
    Planet.model_validate(row)
    for row in json.loads((APP_DIR / "planets.json").read_text(encoding="utf-8"))
]
PLANETS_BY_ID = {planet.id: planet for planet in PLANETS}


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(APP_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/config")
def config() -> dict[str, str]:
    return {"title": TITLE, "team_name": TEAM_NAME}


@app.get("/api/planets")
def list_planets(
    method: str | None = Query(default=None, description="Filter by discovery method"),
) -> list[Planet]:
    if method is None:
        return PLANETS
    normalized_method = method.strip().casefold()
    return [
        planet for planet in PLANETS
        if planet.discovery_method.casefold() == normalized_method
    ]


@app.get("/api/planets/{planet_id}")
def planet_detail(planet_id: str) -> Planet:
    planet = PLANETS_BY_ID.get(planet_id)
    if planet is None:
        raise HTTPException(status_code=404, detail="Planet not found")
    return planet
