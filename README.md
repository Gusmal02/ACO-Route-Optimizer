# ACO Route Optimizer

[![CI/CD Pipeline](https://github.com/Gusmal02/ACO-Route-Optimizer/actions/workflows/ci.yml/badge.svg)](https://github.com/Gusmal02/ACO-Route-Optimizer/actions)

Optimizador de rutas de última milla basado en **Ant Colony Optimization (ACO)**, expuesto como API REST y con observabilidad integrada (Prometheus + Grafana).

## Problema que resuelve

En operaciones de última milla, los repartidores planifican rutas de forma manual o con el algoritmo del vecino más cercano — un baseline ingenuo que no considera el orden óptimo de visitas. El resultado: kilómetros extra, tiempo perdido y mayor costo de combustible por jornada.

Este sistema calcula automáticamente la ruta óptima para una lista arbitraria de coordenadas, devolviendo el resultado en milisegundos.

## Resultados

| Dataset | Mejora en distancia vs. ruta naive | Tiempo ahorrado |
|---|:---:|:---:|
| Benchmark A-n32-k5 (estándar académico) | **9.34%** | — |
| Sintético CDMX (50 entregas, 20 colonias) | **13.75%** | **18.2 min/jornada** |

### Proyección a escala — flota de 100 repartidores

- **789 horas/mes recuperadas** (18.2 min × 100 repartidores × 26 días)
- **~316 entregas adicionales/mes** sin aumentar la flota (a 2.5 min por parada)
- Reducción proporcional en costo de combustible (~$1.80 MXN/km)

**Tiempo de cómputo:** ~0.09 segundos por solicitud — viable en producción en tiempo real.

## Arquitectura

```
Cliente
  │
  │ POST /optimize
  ▼
FastAPI (api/main.py)
  │  Validación Pydantic · Métricas /metrics
  │
  ├──▶ RouteGraph (src/aco/graph.py)
  │      Haversine · Matriz de distancias NxN
  │
  └──▶ AntColony (src/aco/colony.py)
         Feromonas · Visibilidad · Evaporación · Convergencia
              │
              ▼
         Solver (src/aco/solver.py)
         ACO vs. naive · Costo operativo MXN

Observabilidad: Prometheus (scrape /metrics) + Grafana (dashboards)
```

## Stack

| Componente | Tecnología |
|---|---|
| Algoritmo | ACO — implementación desde cero |
| Distancia geográfica | Haversine (lat/lon reales) |
| API REST | FastAPI + Uvicorn |
| Validación | Pydantic v2 |
| Visualización de rutas | Folium |
| Observabilidad | Prometheus + Grafana |
| Datasets VRP | vrplib |
| Contenedorización | Docker (usuario no-root) + Docker Compose |
| SAST | Bandit + Trivy |
| Testing | pytest |
| Gestión de entorno | uv (Astral) |
| Python | 3.12 |

## Instalación rápida

```bash
# 1. Clonar
git clone https://github.com/Gusmal02/ACO-Route-Optimizer.git
cd ACO-Route-Optimizer

# 2. Instalar dependencias
uv venv && uv pip install -e ".[dev]"

# 3. Levantar con Docker (recomendado)
docker compose up

# API disponible en: http://localhost:8000
# Métricas Prometheus: http://localhost:8000/metrics
# Documentación Swagger: http://localhost:8000/docs
```

## Uso de la API

```bash
POST /optimize
Content-Type: application/json

{
  "coordinates": [
    {"lat": 19.3234, "lon": -99.2312, "label": "Hub"},
    {"lat": 19.3312, "lon": -99.2198, "label": "Parada 1"},
    {"lat": 19.3289, "lon": -99.2401, "label": "Parada 2"}
  ],
  "n_ants": 20,
  "n_iterations": 100
}
```

```json
{
  "optimized_route": [0, 2, 1],
  "route_labels": ["Hub", "Parada 2", "Parada 1"],
  "total_distance_km": 12.38,
  "duration_seconds": 0.094,
  "n_stops": 2
}
```

## Parámetros del algoritmo

| Parámetro | Default | Efecto |
|---|:---:|---|
| `n_ants` | 20 | Más hormigas = más exploración |
| `n_iterations` | 100 | Más iteraciones = mejor solución |
| `alpha` | 1.0 | Peso de feromonas (historial) |
| `beta` | 2.0 | Peso de visibilidad (distancia corta) |
| `evaporation` | 0.5 | Alto = olvida rápido, explora más |

> **Nota de producción:** el algoritmo converge entre las iteraciones 30–40.
> Con `n_iterations=50` se obtiene calidad equivalente a la mitad del tiempo de cómputo.

## Pruebas

```bash
pytest tests/ -v
```

## Documentación adicional

- [`TECNICO.md`](TECNICO.md) — arquitectura interna, componentes y observabilidad
- [`HALLAZGOS.md`](HALLAZGOS.md) — análisis ejecutivo de resultados y proyección de impacto
- [`notebook/aco_analysis.qmd`](notebook/aco_analysis.qmd) — análisis exploratorio y visualizaciones

## Evolución futura — Deep ACO

La siguiente iteración natural es **Deep ACO**: una red neuronal que aprende de datos históricos de rutas para guiar la exploración del algoritmo, convergiendo más rápido y con mejor calidad en zonas con patrones complejos de tráfico.

Recomendado cuando se disponga de ≥3 meses de datos reales de operación.

---

*Gustavo Alfonso Maldonado Vallejo — github.com/Gusmal02*
