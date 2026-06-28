"""
test_aco.py
-----------
Tests unitarios e integración para el optimizador ACO.
"""

import pytest
import numpy as np
from fastapi.testclient import TestClient

from src.aco.graph import RouteGraph
from src.aco.colony import AntColony
from src.aco.solver import solve_benchmark, solve_cdmx, _naive_route_distance, _calculate_costs
from api.main import app

client = TestClient(app)

# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def simple_coords():
    """5 coordenadas reales de CDMX para pruebas."""
    return [
        (19.3234, -99.2312),
        (19.3312, -99.2198),
        (19.3456, -99.2134),
        (19.3587, -99.1876),
        (19.3478, -99.1923),
    ]

@pytest.fixture
def simple_graph(simple_coords):
    return RouteGraph(coordinates=simple_coords)

@pytest.fixture
def simple_colony(simple_graph):
    return AntColony(
        distance_matrix=simple_graph.distance_matrix,
        n_ants=10,
        n_iterations=20,
    )

# ── RouteGraph ─────────────────────────────────────────────────────────────────

class TestRouteGraph:

    def test_matrix_shape(self, simple_graph, simple_coords):
        n = len(simple_coords)
        assert simple_graph.distance_matrix.shape == (n, n)

    def test_diagonal_is_zero(self, simple_graph):
        """La distancia de un nodo a sí mismo debe ser cero."""
        diag = np.diag(simple_graph.distance_matrix)
        assert np.all(diag == 0)

    def test_matrix_is_symmetric(self, simple_graph):
        """La distancia de A a B debe ser igual a la de B a A."""
        m = simple_graph.distance_matrix
        assert np.allclose(m, m.T)

    def test_distances_are_positive(self, simple_graph):
        """Todas las distancias entre nodos distintos deben ser positivas."""
        m = simple_graph.distance_matrix
        n = m.shape[0]
        for i in range(n):
            for j in range(n):
                if i != j:
                    assert m[i][j] > 0

    def test_haversine_known_distance(self):
        """
        Distancia conocida: Hub Contreras → San Ángel ≈ 3.5 km en línea recta.
        Validamos que Haversine da un resultado en rango razonable.
        """
        coords = [(19.3234, -99.2312), (19.3478, -99.1923)]
        graph = RouteGraph(coordinates=coords)
        distance = graph.distance_matrix[0][1]
        assert 2.0 < distance < 6.0

# ── AntColony ─────────────────────────────────────────────────────────────────

class TestAntColony:

    def test_run_returns_route_and_distance(self, simple_colony):
        route, distance = simple_colony.run()
        assert isinstance(route, list)
        assert isinstance(distance, float)

    def test_route_visits_all_nodes(self, simple_colony, simple_coords):
        route, _ = simple_colony.run()
        assert sorted(route) == list(range(len(simple_coords)))

    def test_distance_is_positive(self, simple_colony):
        _, distance = simple_colony.run()
        assert distance > 0

    def test_convergence_length(self, simple_colony):
        """El historial de convergencia debe tener una entrada por iteración."""
        simple_colony.run()
        assert len(simple_colony.convergence) == 20

    def test_convergence_is_non_increasing(self, simple_colony):
        """La mejor distancia no puede aumentar entre iteraciones."""
        simple_colony.run()
        for i in range(1, len(simple_colony.convergence)):
            assert simple_colony.convergence[i] <= simple_colony.convergence[i - 1]

    def test_aco_beats_or_ties_naive(self, simple_graph):
        """El ACO debe encontrar una ruta igual o mejor que el naive."""
        _, naive_distance = _naive_route_distance(simple_graph.distance_matrix)
        colony = AntColony(
            distance_matrix=simple_graph.distance_matrix,
            n_ants=20,
            n_iterations=100,
        )
        _, aco_distance = colony.run()
        assert aco_distance <= naive_distance * 1.05  # tolerancia 5%

# ── Solver ────────────────────────────────────────────────────────────────────

class TestSolver:

    def test_calculate_costs_structure(self):
        costs = _calculate_costs(distance_km=10.0, n_stops=20)
        assert "fuel_cost_mxn" in costs
        assert "rider_cost_mxn" in costs
        assert "total_cost_mxn" in costs
        assert "total_time_min" in costs

    def test_calculate_costs_values(self):
        costs = _calculate_costs(distance_km=10.0, n_stops=20)
        assert costs["fuel_cost_mxn"] == pytest.approx(18.0, rel=0.01)
        assert costs["rider_cost_mxn"] == pytest.approx(160.0, rel=0.01)

    def test_naive_route_visits_all_nodes(self, simple_graph):
        route, _ = _naive_route_distance(simple_graph.distance_matrix)
        assert sorted(route) == list(range(simple_graph.n))

    def test_solve_benchmark_structure(self):
        result = solve_benchmark(n_ants=10, n_iterations=20)
        assert "naive" in result
        assert "aco" in result
        assert "improvement_pct" in result
        assert result["n_stops"] > 0

    def test_solve_cdmx_structure(self):
        result = solve_cdmx(n_ants=10, n_iterations=20)
        assert result["n_stops"] == 50
        assert result["aco"]["distance_km"] > 0
        assert "convergence" in result["aco"]

# ── API ───────────────────────────────────────────────────────────────────────

class TestAPI:

    def test_health_endpoint(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_optimize_returns_200(self):
        payload = {
            "coordinates": [
                {"lat": 19.3234, "lon": -99.2312, "label": "Hub"},
                {"lat": 19.3312, "lon": -99.2198, "label": "Parada1"},
                {"lat": 19.3456, "lon": -99.2134, "label": "Parada2"},
            ],
            "n_ants": 10,
            "n_iterations": 20,
        }
        response = client.post("/optimize", json=payload)
        assert response.status_code == 200

    def test_optimize_response_structure(self):
        payload = {
            "coordinates": [
                {"lat": 19.3234, "lon": -99.2312, "label": "Hub"},
                {"lat": 19.3312, "lon": -99.2198, "label": "Parada1"},
                {"lat": 19.3456, "lon": -99.2134, "label": "Parada2"},
            ],
            "n_ants": 10,
            "n_iterations": 20,
        }
        response = client.post("/optimize", json=payload)
        data = response.json()
        assert "optimized_route" in data
        assert "total_distance_km" in data
        assert "duration_seconds" in data
        assert "n_stops" in data

    def test_optimize_visits_all_stops(self):
        coords = [
            {"lat": 19.3234, "lon": -99.2312, "label": "Hub"},
            {"lat": 19.3312, "lon": -99.2198, "label": "P1"},
            {"lat": 19.3456, "lon": -99.2134, "label": "P2"},
            {"lat": 19.3587, "lon": -99.1876, "label": "P3"},
        ]
        response = client.post("/optimize", json={
            "coordinates": coords,
            "n_ants": 10,
            "n_iterations": 20,
        })
        data = response.json()
        assert data["n_stops"] == len(coords)
        assert sorted(data["optimized_route"]) == list(range(len(coords)))

    def test_optimize_rejects_single_coordinate(self):
        payload = {
            "coordinates": [
                {"lat": 19.3234, "lon": -99.2312, "label": "Solo"}
            ],
            "n_ants": 10,
            "n_iterations": 20,
        }
        response = client.post("/optimize", json=payload)
        assert response.status_code == 422

    def test_optimize_rejects_invalid_coordinates(self):
        payload = {
            "coordinates": [
                {"lat": 999.0, "lon": -99.2312, "label": "Invalido"},
                {"lat": 19.3312, "lon": -99.2198, "label": "Valido"},
            ],
            "n_ants": 10,
            "n_iterations": 20,
        }
        response = client.post("/optimize", json=payload)
        assert response.status_code == 422

    def test_metrics_endpoint(self):
        response = client.get("/metrics")
        assert response.status_code == 200