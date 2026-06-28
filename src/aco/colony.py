import numpy as np


class AntColony:
    """
    Implementación de Ant Colony Optimization (ACO) para ruteo de última milla.

    Parámetros:
    -----------
    distance_matrix : matriz NxN de distancias entre nodos
    n_ants          : número de hormigas por iteración
    n_iterations    : cuántas rondas corre el algoritmo
    alpha           : peso de las feromonas (qué tanto importa el historial)
    beta            : peso de la visibilidad (qué tanto importa la distancia)
    evaporation     : tasa de evaporación de feromonas (0-1)
    q               : constante de depósito de feromonas
    """

    def __init__(
        self,
        distance_matrix: np.ndarray,
        n_ants: int = 20,
        n_iterations: int = 100,
        alpha: float = 1.0,
        beta: float = 2.0,
        evaporation: float = 0.5,
        q: float = 100.0,
    ):
        self.distances = distance_matrix
        self.n = distance_matrix.shape[0]
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation = evaporation
        self.q = q

        # Inicializamos feromonas con un valor pequeño uniforme
        self.pheromones = np.ones((self.n, self.n)) / self.n

        # Visibilidad = inverso de la distancia (más cerca = más visible)
        with np.errstate(divide="ignore"):
            self.visibility = np.where(
                self.distances > 0, 1.0 / self.distances, 0.0
            )

        # Historial de la mejor ruta por iteración (para graficar convergencia)
        self.convergence = []

    def _select_next(self, current: int, visited: set) -> int:
        """
        Una hormiga en el nodo `current` elige su próximo nodo.
        La probabilidad de ir a cada nodo depende de feromonas y visibilidad.
        """
        unvisited = [i for i in range(self.n) if i not in visited]

        attractiveness = np.array([
            (self.pheromones[current][j] ** self.alpha) *
            (self.visibility[current][j] ** self.beta)
            for j in unvisited
        ])

        total = attractiveness.sum()
        if total == 0:
            return np.random.choice(unvisited)

        probabilities = attractiveness / total
        return np.random.choice(unvisited, p=probabilities)

    def _route_distance(self, route: list) -> float:
        """Calcula la distancia total de una ruta."""
        return sum(
            self.distances[route[i]][route[i + 1]]
            for i in range(len(route) - 1)
        ) + self.distances[route[-1]][route[0]]

    def _build_route(self, start: int) -> list:
        """Una hormiga construye su ruta completa desde el nodo inicial."""
        route = [start]
        visited = {start}
        while len(visited) < self.n:
            next_node = self._select_next(route[-1], visited)
            route.append(next_node)
            visited.add(next_node)
        return route

    def _update_pheromones(self, all_routes: list, all_distances: list):
        """
        Actualiza las feromonas:
        1. Evapora todas las feromonas existentes
        2. Deposita nueva feromona en las rutas recorridas
           (más feromona donde la ruta fue más corta)
        """
        self.pheromones *= (1 - self.evaporation)

        for route, distance in zip(all_routes, all_distances):
            deposit = self.q / distance
            for i in range(len(route) - 1):
                self.pheromones[route[i]][route[i + 1]] += deposit
                self.pheromones[route[i + 1]][route[i]] += deposit

    def run(self) -> tuple[list, float]:
        """
        Ejecuta el algoritmo completo.
        Retorna la mejor ruta encontrada y su distancia total.
        """
        best_route = None
        best_distance = np.inf

        for iteration in range(self.n_iterations):
            all_routes = []
            all_distances = []

            for ant in range(self.n_ants):
                start = np.random.randint(0, self.n)
                route = self._build_route(start)
                distance = self._route_distance(route)
                all_routes.append(route)
                all_distances.append(distance)

                if distance < best_distance:
                    best_distance = distance
                    best_route = route

            self._update_pheromones(all_routes, all_distances)
            self.convergence.append(best_distance)

        return best_route, best_distance