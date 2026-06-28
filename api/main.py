import time
import sys
from pathlib import Path

# Para que el API encuentre el módulo src/aco
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Histogram, Counter
from src.aco import RouteGraph, AntColony

app = FastAPI(
    title="ACO Route Optimizer",
    description="Optimizador de rutas de última milla usando Ant Colony Optimization",
    version="0.1.0",
)

# ── Métricas personalizadas para Grafana ──────────────────────────────────────

aco_duration = Histogram(
    "aco_optimization_duration_seconds",
    "Tiempo que tarda el ACO en encontrar la ruta óptima",
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)

aco_distance = Histogram(
    "aco_best_distance_km",
    "Distancia total de la mejor ruta encontrada en km",
    buckets=[1, 5, 10, 20, 50, 100, 200],
)

aco_requests = Counter(
    "aco_optimization_requests_total",
    "Total de solicitudes de optimización procesadas",
)

# ── Prometheus instrumentator (métricas automáticas de FastAPI) ───────────────

Instrumentator().instrument(app).expose(app)

# ── Schemas ───────────────────────────────────────────────────────────────────

class Coordinate(BaseModel):
    lat: float = Field(..., ge=-90, le=90, description="Latitud")
    lon: float = Field(..., ge=-180, le=180, description="Longitud")
    label: str = Field(default="", description="Nombre o referencia del punto")


class OptimizeRequest(BaseModel):
    coordinates: list[Coordinate] = Field(
        ..., min_length=2, description="Lista de puntos de entrega"
    )
    n_ants: int = Field(default=20, ge=5, le=100)
    n_iterations: int = Field(default=100, ge=10, le=500)


class OptimizeResponse(BaseModel):
    optimized_route: list[int]
    route_labels: list[str]
    total_distance_km: float
    duration_seconds: float
    n_stops: int


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health", tags=["Sistema"])
def health():
    """Verifica que el servicio esté activo."""
    return {"status": "ok", "service": "aco-route-optimizer"}


@app.post("/optimize", response_model=OptimizeResponse, tags=["Optimización"])
def optimize_route(request: OptimizeRequest):
    """
    Recibe coordenadas de puntos de entrega y regresa
    la ruta optimizada usando Ant Colony Optimization.
    """
    if len(request.coordinates) < 2:
        raise HTTPException(
            status_code=422,
            detail="Se necesitan al menos 2 puntos de entrega"
        )

    coords = [(c.lat, c.lon) for c in request.coordinates]
    labels = [c.label or f"Parada {i}" for i, c in enumerate(request.coordinates)]

    start = time.time()

    graph = RouteGraph(coordinates=coords)
    colony = AntColony(
        distance_matrix=graph.distance_matrix,
        n_ants=request.n_ants,
        n_iterations=request.n_iterations,
    )
    best_route, best_distance = colony.run()

    duration = time.time() - start

    # Registrar métricas
    aco_requests.inc()
    aco_duration.observe(duration)
    aco_distance.observe(best_distance)

    return OptimizeResponse(
        optimized_route=best_route,
        route_labels=[labels[i] for i in best_route],
        total_distance_km=round(best_distance, 4),
        duration_seconds=round(duration, 4),
        n_stops=len(best_route),
    )