# HALLAZGOS Y LÍNEAS FUTURAS DE INVESTIGACIÓN

## aco-route-optimizer

---

## 1. Resultados obtenidos

| Dataset         | Mejora en distancia | Tiempo ahorrado | Algoritmo |
|----------------|--------------------:|----------------:|-----------|
| A-n32-k5       | 9.34%               | —               | ACO puro  |
| CDMX sintético | 13.75%              | 18.2 min/jornada| ACO puro  |

---

## 2. Línea futura — Deep ACO (Neural ACO)

### ¿Qué es?

**Deep ACO** es una extensión del algoritmo ACO clásico donde una red neuronal
aprende a guiar el proceso de exploración de las hormigas.

En el ACO puro, las feromonas se actualizan con reglas matemáticas fijas definidas
por el diseñador. En Deep ACO, una red neuronal entrenada con datos históricos
**predice qué tan prometedora es una conexión** antes de que las hormigas la
exploren, acelerando la convergencia hacia rutas óptimas.

### ¿Cómo funciona la combinación?
Datos históricos de rutas

↓

Red neuronal (aprende patrones de rutas eficientes)

↓

Heurística aprendida → reemplaza o complementa la visibilidad (1/distancia)

↓

ACO usa esa heurística para sesgar la exploración

↓

Convergencia más rápida, mejor calidad de solución

### ¿Cuándo conviene implementarlo?

| Condición                              | ACO puro | Deep ACO |
|---------------------------------------|:--------:|:--------:|
| Dataset pequeño (<100 nodos)          | ✅        | ❌        |
| Dataset grande (>500 nodos)           | ⚠️        | ✅        |
| Sin datos históricos                  | ✅        | ❌        |
| Con historial de rutas reales         | ✅        | ✅✅       |
| Tiempo de cómputo crítico             | ⚠️        | ✅        |
| Explicabilidad requerida              | ✅        | ⚠️        |

### ¿Qué beneficio daría al negocio real?

En el contexto de última milla en CDMX, con datos históricos reales del hub:

- **Mejor personalización por zona** — la red aprende que Contreras tiene
  patrones distintos a Álvaro Obregón (barrancas, vías sin salida, etc.)
- **Convergencia más rápida** — menos iteraciones para encontrar rutas de
  igual o mejor calidad
- **Adaptación dinámica** — si el tráfico cambia por hora del día, la red
  puede incorporar esa señal

### Referencia técnica

> He, Y., Xing, L., Chen, Y., Pedrycz, W., Wang, L., & Wu, G. (2023).
> *A generic deep learning based cuckoo search for combinatorial optimization problems.*
> Knowledge-Based Systems.
>
> Liu, Y., et al. (2023). *Deep Ant Colony Optimization for Vehicle Routing.*
> arXiv:2309.14081

---

## 3. Otras líneas de investigación

- **VRPTW con ACO** — agregar ventanas de tiempo estrictas como restricción
  dura en la construcción de rutas
- **Multi-depot ACO** — múltiples hubs simultáneos, cada hormiga sale de un
  hub diferente
- **ACO dinámico** — re-optimización en tiempo real cuando un paquete falla
  su entrega y se reintegra a la ruta

---

*Documento generado como parte del proyecto aco-route-optimizer*
*Ver README.md para arquitectura general y TECNICO.md para detalles de implementación*