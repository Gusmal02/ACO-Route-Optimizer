"""
solver.py
---------
Puente entre los datasets y el algoritmo ACO.
Carga datos, ejecuta la optimización y regresa
resultados listos para análisis y visualización.
"""

import json
import time
import numpy as np
import vrplib
from pathlib import Path
from .graph import RouteGraph
from .colony import AntColony

DATA_DIR = Path(__file__).parent.parent.parent / "data"


# ── Costo operativo ───────────────────────────────────────────────────────────

# Parámetros realistas para CDMX basados en experiencia de campo
COST_PARAMS = {
    "fuel_cost_per_km": 1.80,       # costo gasolina/km en moto (pesos MXN)
    "rider_pay_per_package": 8.0,   # pago al repartidor por paquete (pesos MXN)
    "time_per_km_minutes": 3.5,     # minutos promedio por km en zona urbana CDMX
    "service_time_minutes": 2.5,    # tiempo promedio de entrega por parada
}


def _calculate_costs(distance_km: float, n_stops: int) -> dict:
    """
    Calcula costos operativos y tiempo estimado para una ruta.

    distance_km : distancia total de la ruta en km
    n_stops     : número de paradas de entrega
    """
    fuel_cost = distance_km * COST_PARAMS["fuel_cost_per_km"]
    rider_cost = n_stops * COST_PARAMS["rider_pay_per_package"]
    total_cost = fuel_cost + rider_cost

    travel_time = distance_km * COST_PARAMS["time_per_km_minutes"]
    service_time = n_stops * COST_PARAMS["service_time_minutes"]
    total_time = travel_time + service_time

    return {
        "fuel_cost_mxn": round(fuel_cost, 2),
        "rider_cost_mxn": round(rider_cost, 2),
        "total_cost_mxn": round(total_cost, 2),
        "travel_time_min": round(travel_time, 1),
        "service_time_min": round(service_time, 1),
        "total_time_min": round(total_time, 1),
        "total_time_hours": round(total_time / 60, 2),
    }


def _naive_route_distance(distance_matrix: np.ndarray) -> tuple[list, float]:
    """
    Genera una ruta naive (vecino más cercano) como baseline de comparación.
    El vecino más cercano es lo que haría un repartidor sin optimización:
    siempre ir al punto más cercano disponible.

    Retorna la ruta y su distancia total.
    """
    n = distance_matrix.shape[0]
    visited = [False] * n
    route = [0]
    visited[0] = True

    for _ in range(n - 1):
        current = route[-1]
        nearest = None
        nearest_dist = np.inf

        for j in range(n):
            if not visited[j] and distance_matrix[current][j] < nearest_dist:
                nearest = j
                nearest_dist = distance_matrix[current][j]

        route.append(nearest)
        visited[nearest] = True

    distance = sum(
        distance_matrix[route[i]][route[i + 1]]
        for i in range(len(route) - 1)
    ) + distance_matrix[route[-1]][route[0]]

    return route, round(distance, 4)


# ── Solvers por dataset ───────────────────────────────────────────────────────

def solve_benchmark(
    n_ants: int = 20,
    n_iterations: int = 100,
) -> dict:
    """
    Carga el benchmark A-n32-k5 y ejecuta ACO vs naive.
    Retorna resultados completos para análisis.
    """
    instance = vrplib.read_instance(str(DATA_DIR / "A-n32-k5.vrp"))
    coords = [(float(x), float(y)) for x, y in instance["node_coord"]]

    graph = RouteGraph(coordinates=coords)

    # Ruta naive (baseline)
    naive_route, naive_distance = _naive_route_distance(graph.distance_matrix)
    naive_costs = _calculate_costs(naive_distance, len(coords) - 1)

    # Ruta ACO
    colony = AntColony(
        distance_matrix=graph.distance_matrix,
        n_ants=n_ants,
        n_iterations=n_iterations,
    )
    start = time.time()
    aco_route, aco_distance = colony.run()
    duration = round(time.time() - start, 3)
    aco_costs = _calculate_costs(aco_distance, len(coords) - 1)

    improvement = round((1 - aco_distance / naive_distance) * 100, 2)

    return {
        "dataset": "benchmark_A-n32-k5",
        "n_stops": len(coords) - 1,
        "naive": {
            "route": naive_route,
            "distance_km": naive_distance,
            "costs": naive_costs,
        },
        "aco": {
            "route": aco_route,
            "distance_km": aco_distance,
            "costs": aco_costs,
            "duration_seconds": duration,
            "convergence": colony.convergence,
        },
        "improvement_pct": improvement,
    }


def solve_cdmx(
    n_ants: int = 20,
    n_iterations: int = 100,
) -> dict:
    """
    Carga el dataset sintético CDMX y ejecuta ACO vs naive.
    Retorna resultados completos para análisis.
    """
    with open(DATA_DIR / "cdmx_deliveries.json", encoding="utf-8") as f:
        data = json.load(f)

    hub = data["hub"]
    deliveries = data["deliveries"]

    # El hub va primero como punto de origen
    coords = [(hub["lat"], hub["lon"])]
    labels = [hub["name"]]

    for d in deliveries:
        coords.append((d["lat"], d["lon"]))
        labels.append(d["id"])

    graph = RouteGraph(coordinates=coords)

    # Ruta naive
    naive_route, naive_distance = _naive_route_distance(graph.distance_matrix)
    naive_costs = _calculate_costs(naive_distance, len(deliveries))

    # Ruta ACO
    colony = AntColony(
        distance_matrix=graph.distance_matrix,
        n_ants=n_ants,
        n_iterations=n_iterations,
    )
    start = time.time()
    aco_route, aco_distance = colony.run()
    duration = round(time.time() - start, 3)
    aco_costs = _calculate_costs(aco_distance, len(deliveries))

    improvement = round((1 - aco_distance / naive_distance) * 100, 2)

    return {
        "dataset": "cdmx_synthetic",
        "n_stops": len(deliveries),
        "hub": hub,
        "labels": labels,
        "naive": {
            "route": naive_route,
            "distance_km": naive_distance,
            "costs": naive_costs,
        },
        "aco": {
            "route": aco_route,
            "distance_km": aco_distance,
            "costs": aco_costs,
            "duration_seconds": duration,
            "convergence": colony.convergence,
        },
        "improvement_pct": improvement,
    }