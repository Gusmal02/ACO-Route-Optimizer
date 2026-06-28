# 📊 HALLAZGOS — ACO Route Optimizer

> Presentación ejecutiva de resultados del optimizador de rutas basado en
> Ant Colony Optimization (ACO), evaluado sobre dos datasets de última milla.

---

## 1. Resumen ejecutivo

Se implementó un optimizador de rutas usando ACO y se comparó contra una
ruta naive (vecino más cercano) — que representa cómo opera un repartidor
sin sistema de optimización.

| Dataset             | Mejora en distancia | Tiempo ahorrado  |
|--------------------|:-------------------:|:----------------:|
| Benchmark A-n32-k5 | **9.34%**           | —                |
| Sintético CDMX     | **13.75%**          | **18.2 min/jornada** |

**Conclusión:** el ACO entrega rutas consistentemente más cortas que la
ruta naive en ambos escenarios, con impacto directo en tiempo de jornada
y costo de combustible.

---

## 2. ¿Qué significa esto en términos de negocio?

### Ahorro por repartidor por jornada

| Concepto              | Ruta Naive | Ruta ACO | Ahorro  |
|----------------------|:----------:|:--------:|:-------:|
| Distancia recorrida  | X km       | X-13.75% | 13.75%  |
| Tiempo de jornada    | base       | -18.2 min| 18.2 min|
| Costo de combustible | base       | -13.75%  | proporcional |

### Proyección a escala

Con una flota de **100 repartidores** operando **26 días al mes**:

- **18.2 minutos ahorrados** por repartidor por día equivalen a
  ~**789 horas recuperadas al mes** en toda la flota
- Esas horas representan capacidad adicional de entrega sin costo extra
- A razón de 1 paquete cada 2.5 minutos de servicio:
  **~316 entregas adicionales mensuales** sin aumentar la flota

---

## 3. ¿Cómo funciona el ACO?

Las hormigas depositan **feromonas** en los caminos que recorren.
Las rutas más cortas acumulan más feromona — las hormigas futuras
las prefieren. Las feromonas se evaporan gradualmente, evitando
soluciones mediocres.
Iteración 1:   hormigas exploran rutas aleatorias

Iteración 10:  rutas prometedoras acumulan feromona

Iteración 30:  convergencia hacia la mejor ruta encontrada

Iteración 100: solución estable — mejor ruta del ciclo

**Tiempo de cómputo por solicitud:** ~0.09 segundos.
Viable para uso en tiempo real en producción.

---

## 4. Convergencia observada

El algoritmo encontró su mejor solución entre las iteraciones **30 y 40**
de 100 totales, estabilizándose después.

**Implicación práctica:** en producción se puede operar con 50 iteraciones
sin pérdida significativa de calidad, reduciendo el tiempo de respuesta
del API a la mitad.

---

## 5. Limitaciones actuales

| Limitación | Impacto |
|-----------|---------|
| Distancia Haversine — no considera tráfico real | Rutas subóptimas en horas pico |
| Sin restricciones de capacidad por vehículo | No apto aún para flotas heterogéneas |
| Dataset sintético — no datos reales de operación | Resultados son estimaciones |
| Sin ventanas de tiempo estrictas | No diferencia entregas urgentes |
| Sin re-optimización ante fallos de entrega | Requiere intervención manual |

---

## 6. Línea futura — Deep ACO

La siguiente evolución natural del modelo es **Deep ACO**: una red neuronal
que aprende de datos históricos de rutas para guiar la exploración del ACO,
convergiendo más rápido y con mejor calidad de solución.

| Condición                      | ACO puro | Deep ACO |
|-------------------------------|:--------:|:--------:|
| Sin datos históricos          | ✅        | ❌        |
| Con historial de rutas reales | ✅        | ✅✅       |
| Zonas con patrones complejos  | ⚠️        | ✅        |
| Explicabilidad requerida      | ✅        | ⚠️        |

**Recomendación:** implementar Deep ACO cuando se disponga de al menos
3 meses de datos reales de operación.

Ver referencias técnicas en [TECNICO.md](TECNICO.md).

---

*Proyecto: `aco-route-optimizer` — Gustavo Maldonado*