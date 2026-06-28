"""
prepare_datasets.py
-------------------
Prepara los dos datasets del proyecto:
1. Benchmark clásico CVRP descargado via vrplib
2. Dataset sintético de entregas en CDMX generado con coordenadas reales
"""

import json
import random
import numpy as np
import vrplib
from pathlib import Path

DATA_DIR = Path(__file__).parent
random.seed(42)
np.random.seed(42)

# ── Dataset 1: Benchmark CVRP clásico ────────────────────────────────────────

def download_cvrp_benchmark():
    """
    Descarga la instancia A-n32-k5 del benchmark clásico de Augerat (1995).
    32 nodos, 5 vehículos — tamaño ideal para demostrar el ACO sin saturar
    la máquina. Es el benchmark más citado en la literatura de ruteo.
    """
    print("Descargando benchmark A-n32-k5...")
    try:
        import urllib.request
        url = "https://raw.githubusercontent.com/PyVRP/VRPLIB/main/tests/data/A-n32-k5.vrp"
        urllib.request.urlretrieve(url, DATA_DIR / "A-n32-k5.vrp")
        print("✓ Benchmark descargado: data/A-n32-k5.vrp")
    except Exception as e:
        print(f"✗ Error descargando benchmark: {e}")
        print("  Generando instancia local de respaldo...")
        _generate_fallback_benchmark()


def _generate_fallback_benchmark():
    """Instancia CVRP mínima en formato vrplib por si falla la descarga."""
    content = """NAME : A-n32-k5-local
COMMENT : Instancia de respaldo generada localmente
TYPE : CVRP
DIMENSION : 32
EDGE_WEIGHT_TYPE : EUC_2D
CAPACITY : 100
NODE_COORD_SECTION
1 82 76
2 96 44
3 50 5
4 49 8
5 13 7
6 29 89
7 58 30
8 84 39
9 14 24
10 2 39
11 3 82
12 5 10
13 98 52
14 84 25
15 61 59
16 1 65
17 88 51
18 91 10
19 62 32
20 97 38
21 58 69
22 1 1
23 91 87
24 62 63
25 63 69
26 32 22
27 75 34
28 40 66
29 79 66
30 41 26
31 44 35
32 4 42
DEMAND_SECTION
1 0
2 19
3 21
4 6
5 19
6 7
7 12
8 16
9 6
10 16
11 8
12 14
13 21
14 16
15 3
16 22
17 18
18 19
19 1
20 24
21 8
22 12
23 4
24 8
25 24
26 24
27 2
28 20
29 15
30 2
31 14
32 9
DEPOT_SECTION
1
-1
EOF"""
    with open(DATA_DIR / "A-n32-k5.vrp", "w") as f:
        f.write(content)
    print("✓ Instancia de respaldo generada: data/A-n32-k5.vrp")


# ── Dataset 2: Sintético CDMX ─────────────────────────────────────────────────

# Coordenadas reales de colonias de CDMX relevantes para última milla
# Basadas en experiencia de campo en zonas de reparto real
CDMX_ZONES = {
    "Magdalena_Contreras_Centro": (19.3197, -99.2289),
    "San_Jeronimo_Lidice": (19.3312, -99.2198),
    "Lomas_de_Plateros": (19.3456, -99.2134),
    "Alvaro_Obregon_Centro": (19.3587, -99.1876),
    "San_Angel": (19.3478, -99.1923),
    "Pedregal_de_San_Angel": (19.3398, -99.1998),
    "Tizapan": (19.3523, -99.1845),
    "Florida": (19.3612, -99.1789),
    "Mixcoac": (19.3698, -99.1734),
    "Noche_Buena": (19.3756, -99.1823),
    "Insurgentes_Cuicuilco": (19.3089, -99.1756),
    "Pedregal_de_Carrasco": (19.3134, -99.1698),
    "Villa_Quietud": (19.3198, -99.1623),
    "Xotepingo": (19.3267, -99.1589),
    "Campestre_Churubusco": (19.3334, -99.1512),
    "Lomas_de_Padierna": (19.3023, -99.2134),
    "San_Bernabe_Ocotepec": (19.3089, -99.2267),
    "Eslava": (19.3145, -99.2198),
    "Pueblo_Nuevo_Alto": (19.3212, -99.2312),
    "La_Malinche": (19.3278, -99.2389),
}

HUB_LOCATION = {
    "name": "Hub_Contreras",
    "lat": 19.3234,
    "lon": -99.2312,
    "description": "Hub principal Magdalena Contreras"
}


def generate_cdmx_dataset(n_deliveries: int = 50):
    """
    Genera un dataset sintético de entregas en CDMX.

    Parámetros realistas basados en experiencia de campo:
    - Peso por paquete: 0.5 a 15 kg (paquetes pequeños de ecommerce)
    - Ventana de tiempo: mañana (9-13h) o tarde (13-18h)
    - Prioridad: normal o express
    - Intentos previos: mayoría primeros intentos, algunos reintentos

    n_deliveries: número de paquetes a generar (default 50,
    consistente con carga real de un repartidor en zona densa)
    """
    print(f"\nGenerando dataset sintético CDMX ({n_deliveries} entregas)...")

    zone_names = list(CDMX_ZONES.keys())
    deliveries = []

    for i in range(n_deliveries):
        zone = random.choice(zone_names)
        base_lat, base_lon = CDMX_ZONES[zone]

        # Variación pequeña dentro de la colonia (~200m radio)
        lat = base_lat + random.uniform(-0.002, 0.002)
        lon = base_lon + random.uniform(-0.002, 0.002)

        delivery = {
            "id": f"PKG-CDMX-{i+1:03d}",
            "zone": zone,
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "weight_kg": round(random.uniform(0.5, 15.0), 2),
            "volume_cm3": random.randint(500, 8000),
            "priority": random.choices(
                ["normal", "express"],
                weights=[0.75, 0.25]
            )[0],
            "time_window": random.choices(
                ["morning", "afternoon", "any"],
                weights=[0.35, 0.35, 0.30]
            )[0],
            "attempt_number": random.choices(
                [1, 2, 3],
                weights=[0.80, 0.15, 0.05]
            )[0],
            "requires_signature": random.random() < 0.3,
            "carrier": random.choices(
                ["amazon", "mercadolibre", "walmart"],
                weights=[0.45, 0.40, 0.15]
            )[0],
        }
        deliveries.append(delivery)

    dataset = {
        "hub": HUB_LOCATION,
        "metadata": {
            "city": "Ciudad de Mexico",
            "zones_covered": list(CDMX_ZONES.keys()),
            "total_deliveries": n_deliveries,
            "generated_by": "aco-route-optimizer/data/prepare_datasets.py",
            "note": "Dataset sintético generado con coordenadas reales de colonias CDMX"
        },
        "deliveries": deliveries
    }

    output_path = DATA_DIR / "cdmx_deliveries.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"✓ Dataset CDMX generado: data/cdmx_deliveries.json")
    print(f"  Zonas: {len(CDMX_ZONES)}")
    print(f"  Entregas: {n_deliveries}")

    _print_summary(deliveries)
    return dataset


def _print_summary(deliveries: list):
    """Imprime un resumen estadístico del dataset generado."""
    weights = [d["weight_kg"] for d in deliveries]
    carriers = {}
    priorities = {}

    for d in deliveries:
        carriers[d["carrier"]] = carriers.get(d["carrier"], 0) + 1
        priorities[d["priority"]] = priorities.get(d["priority"], 0) + 1

    print(f"\n  Resumen estadístico:")
    print(f"  Peso promedio:  {np.mean(weights):.2f} kg")
    print(f"  Peso máximo:    {max(weights):.2f} kg")
    print(f"  Peso mínimo:    {min(weights):.2f} kg")
    print(f"  Por carrier:    {carriers}")
    print(f"  Por prioridad:  {priorities}")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("ACO Route Optimizer — Preparación de datasets")
    print("=" * 50)

    download_cvrp_benchmark()
    generate_cdmx_dataset(n_deliveries=50)

    print("\n✓ Datasets listos en /data")