Pega esto en TECNICO.md:
markdown# 🔧 DOCUMENTACIÓN TÉCNICA — ACO Route Optimizer

---

## 1. Arquitectura del sistema
┌─────────────────────────────────────────────────────┐

│                  Cliente / Consumidor                │

└──────────────────────┬──────────────────────────────┘

│ POST /optimize

┌──────────────────────▼──────────────────────────────┐

│                   FastAPI (api/main.py)              │

│  - Validación Pydantic                               │

│  - Exposición de métricas /metrics                   │

└──────────┬───────────────────────┬──────────────────┘

│                       │

┌──────────▼──────────┐ ┌──────────▼──────────────────┐

│  RouteGraph         │ │  AntColony                   │

│  (src/aco/graph.py) │ │  (src/aco/colony.py)         │

│  - Haversine        │ │  - Feromonas                 │

│  - Matriz NxN       │ │  - Visibilidad               │

└─────────────────────┘ │  - Evaporación               │

│  - Convergencia              │

└──────────────────────────────┘
┌─────────────────────────────────────────────────────┐

│              Observabilidad                          │

│  Prometheus (scrape /metrics cada 15s)               │

│  Grafana (dashboards de métricas ACO)                │

└─────────────────────────────────────────────────────┘

---

## 2. Componentes principales

### `src/aco/graph.py` — RouteGraph

Representa el problema como un grafo completo donde cada nodo es un punto
de entrega y cada arista tiene un peso equivalente a la distancia real
entre dos coordenadas geográficas.

**Distancia Haversine:**
Calcula distancia real entre coordenadas lat/lon considerando la curvatura
de la Tierra. Más precisa que distancia euclidiana para coordenadas geográficas.

```python
RouteGraph(coordinates=[(lat1, lon1), (lat2, lon2), ...])
# → distance_matrix: np.ndarray de forma NxN
```

---

### `src/aco/colony.py` — AntColony

Implementación del algoritmo ACO desde cero.

**Parámetros y su efecto:**

| Parámetro    | Default | Efecto                                          |
|-------------|:-------:|-------------------------------------------------|
| `n_ants`    | 20      | Más hormigas = más exploración, más lento       |
| `n_iterations` | 100  | Más iteraciones = mejor solución, más tiempo    |
| `alpha`     | 1.0     | Peso de feromonas — alto = sigue el historial   |
| `beta`      | 2.0     | Peso de visibilidad — alto = prefiere distancia corta |
| `evaporation` | 0.5   | Alto = olvida rápido, explora más               |
| `q`         | 100.0   | Constante de depósito de feromona               |

**Flujo por iteración:**
Para cada hormiga:

Seleccionar nodo inicial aleatorio
Construir ruta completa via selección probabilística
Calcular distancia total de la ruta

Al final de cada iteración:

4. Evaporar todas las feromonas × (1 - evaporation)

5. Depositar feromona en rutas recorridas (más en rutas cortas)

6. Registrar mejor ruta global

---

### `src/aco/solver.py` — Solver

Puente entre datasets y algoritmo. Implementa:

- `solve_benchmark()` — carga A-n32-k5, corre ACO vs naive
- `solve_cdmx()` — carga dataset sintético CDMX, corre ACO vs naive
- `_naive_route_distance()` — baseline vecino más cercano
- `_calculate_costs()` — convierte distancia a costos operativos MXN

**Parámetros de costo (basados en operación real CDMX):**

| Parámetro                | Valor  |
|-------------------------|:------:|
| Combustible por km      | $1.80 MXN |
| Pago repartidor/paquete | $8.00 MXN |
| Tiempo promedio por km  | 3.5 min   |
| Tiempo de servicio/parada | 2.5 min |

---

### `api/main.py` — FastAPI

Expone el optimizador como servicio REST.

**Endpoints:**

| Método | Ruta        | Descripción                          |
|--------|------------|--------------------------------------|
| GET    | `/health`   | Estado del servicio                  |
| POST   | `/optimize` | Optimiza ruta dado lista de coordenadas |
| GET    | `/metrics`  | Métricas Prometheus                  |
| GET    | `/docs`     | Documentación Swagger interactiva    |

**Ejemplo de request:**
```json
{
  "coordinates": [
    {"lat": 19.3234, "lon": -99.2312, "label": "Hub"},
    {"lat": 19.3312, "lon": -99.2198, "label": "Parada 1"}
  ],
  "n_ants": 20,
  "n_iterations": 100
}
```

**Ejemplo de response:**
```json
{
  "optimized_route": [0, 2, 1],
  "route_labels": ["Hub", "Parada 1", "Parada 2"],
  "total_distance_km": 12.38,
  "duration_seconds": 0.094,
  "n_stops": 2
}
```

---

## 3. Métricas de observabilidad

| Métrica                                  | Tipo      | Descripción                        |
|-----------------------------------------|-----------|------------------------------------|
| `aco_optimization_requests_total`        | Counter   | Total de solicitudes procesadas    |
| `aco_optimization_duration_seconds`      | Histogram | Tiempo de cómputo del ACO          |
| `aco_best_distance_km`                   | Histogram | Distancia de la mejor ruta         |
| `http_request_duration_seconds`          | Histogram | Latencia del API (auto-instrumentado) |

---

## 4. Datasets

### Benchmark A-n32-k5
- **Fuente:** Augerat et al. (1995), descargado vía `vrplib`
- **Nodos:** 32 (1 depósito + 31 clientes)
- **Capacidad:** 100 unidades por vehículo
- **Uso:** validación del algoritmo contra estándar académico

### Dataset sintético CDMX
- **Generado por:** `data/prepare_datasets.py`
- **Entregas:** 50
- **Zonas:** 20 colonias reales de CDMX
- **Carriers:** Amazon (42%), Mercado Libre (44%), Walmart (14%)
- **Seed:** 42 (reproducible)

---

## 5. Seguridad

| Herramienta | Uso                                      |
|------------|------------------------------------------|
| Bandit     | SAST — análisis estático de código Python |
| Trivy      | Escaneo de vulnerabilidades en imagen Docker |
| Usuario no-root | Contenedor corre como `appuser`, no `root` |
| `.env`     | Variables sensibles fuera del código     |

---

## 6. Estructura del proyecto
aco-route-optimizer/

├── src/aco/

│   ├── init.py

│   ├── graph.py

│   ├── colony.py

│   └── solver.py

├── api/

│   └── main.py

├── notebook/

│   └── aco_analysis.qmd

├── monitoring/

│   ├── prometheus.yml

│   └── grafana/provisioning/

├── data/

│   ├── prepare_datasets.py

│   ├── A-n32-k5.vrp

│   └── cdmx_deliveries.json

├── tests/

├── Dockerfile

├── docker-compose.yml

├── pyproject.toml

├── README.md

├── TECNICO.md

└── HALLAZGOS.md

---

## 7. Referencias

- Dorigo, M., & Gambardella, L. M. (1997). Ant colony system.
  *IEEE Transactions on Evolutionary Computation, 1(1), 53–66.*
- Augerat, P. et al. (1995). Computational results with new instances for
  the CVRP. *IMAG, Grenoble, France.*
- He, Y. et al. (2023). Deep Ant Colony Optimization for Vehicle Routing.
  *arXiv:2309.14081*

---

*Proyecto: `aco-route-optimizer` — Gustavo Maldonado*
*github.com/Gusmal02*