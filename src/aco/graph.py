import numpy as np


class RouteGraph:
    """
    Representa el problema de ruteo como un grafo completo.
    Cada nodo es un punto de entrega con coordenadas (lat, lon).
    Las aristas representan la distancia entre cada par de nodos.
    """

    def __init__(self, coordinates: list[tuple[float, float]]):
        """
        coordinates: lista de tuplas (latitud, longitud)
        """
        self.coordinates = np.array(coordinates)
        self.n = len(coordinates)
        self.distance_matrix = self._build_distance_matrix()

    def _haversine(self, a: np.ndarray, b: np.ndarray) -> float:
        """
        Calcula la distancia real entre dos coordenadas geográficas en kilómetros.
        No usa distancia euclidiana porque la Tierra es esférica.
        """
        R = 6371.0
        lat1, lon1 = np.radians(a)
        lat2, lon2 = np.radians(b)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a_ = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
        return R * 2 * np.arcsin(np.sqrt(a_))

    def _build_distance_matrix(self) -> np.ndarray:
        """
        Construye la matriz de distancias entre todos los pares de nodos.
        Resultado: matriz NxN donde matrix[i][j] = distancia en km entre nodo i y nodo j.
        """
        matrix = np.zeros((self.n, self.n))
        for i in range(self.n):
            for j in range(self.n):
                if i != j:
                    matrix[i][j] = self._haversine(
                        self.coordinates[i],
                        self.coordinates[j]
                    )
        return matrix