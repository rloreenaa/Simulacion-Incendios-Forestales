"""
Motor puro de simulación del modelo Drossel-Schwabl.
Sin dependencias de Django. Completamente testeable de forma aislada.
"""

import numpy as np

EMPTY = 0
TREE = 1
FIRE = 2


def create_grid(size: int) -> np.ndarray:
    """Crea una cuadrícula NxN vacía."""
    return np.zeros((size, size), dtype=np.int8)


def step(grid: np.ndarray, p: float, f: float) -> tuple[np.ndarray, int]:
    """
    Avanza la simulación un paso aplicando las reglas de Drossel-Schwabl.

    Parámetros:
        grid: cuadrícula NxN con valores EMPTY=0, TREE=1, FIRE=2
        p: probabilidad de que una celda vacía se convierta en árbol
        f: probabilidad de que un árbol se incendie por rayo

    Retorna:
        (nueva_cuadrícula, tamaño_del_incendio_en_este_paso)
    """
    size = grid.shape[0]
    new_grid = grid.copy()
    fire_size = 0

    # Máscara de vecinos en llamas (4-vecindad: arriba, abajo, izq, der)
    has_burning_neighbor = np.zeros((size, size), dtype=bool)
    has_burning_neighbor[:-1, :] |= (grid[1:, :] == FIRE)
    has_burning_neighbor[1:, :]  |= (grid[:-1, :] == FIRE)
    has_burning_neighbor[:, :-1] |= (grid[:, 1:] == FIRE)
    has_burning_neighbor[:, 1:]  |= (grid[:, :-1] == FIRE)

    rng = np.random.default_rng()

    for i in range(size):
        for j in range(size):
            cell = grid[i, j]
            if cell == FIRE:
                new_grid[i, j] = EMPTY
            elif cell == TREE:
                if has_burning_neighbor[i, j]:
                    new_grid[i, j] = FIRE
                    fire_size += 1
                elif rng.random() < f:
                    new_grid[i, j] = FIRE
                    fire_size += 1
            elif cell == EMPTY:
                if rng.random() < p:
                    new_grid[i, j] = TREE

    return new_grid, fire_size


def grid_to_list(grid: np.ndarray) -> list[list[int]]:
    """Convierte la cuadrícula numpy a lista de listas para serializar a JSON."""
    return grid.tolist()


def list_to_grid(data: list[list[int]]) -> np.ndarray:
    """Convierte lista de listas a cuadrícula numpy."""
    return np.array(data, dtype=np.int8)


def tree_density(grid: np.ndarray) -> float:
    """Calcula la densidad de árboles (proporción de celdas con árbol)."""
    total = grid.size
    trees = int(np.sum(grid == TREE))
    return round(trees / total, 4) if total > 0 else 0.0