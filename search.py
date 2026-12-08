# \projects\ai101\ai101-ticket-triage\search.py

"""Maze search utilities for finding valid neighbor states and shortest paths."""

from collections import deque
from maze import load_maze

def neighbors(maze, state: tuple[int, int]) -> list[tuple[int, int]]:
    """Return valid (row, col) moves from state in up, down, left, right order."""
    # Support passing either the full (grid, start, goal) tuple or just grid
    grid = maze[0] if isinstance(maze, tuple) else maze

    row, col = state
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    candidates = [
        (row - 1, col),  # up
        (row + 1, col),  # down
        (row, col - 1),  # left
        (row, col + 1),  # right
    ]

    valid_neighbors = []
    for next_row, next_col in candidates:
        in_bounds = 0 <= next_row < rows and 0 <= next_col < cols
        if in_bounds and grid[next_row][next_col] != "#":
            valid_neighbors.append((next_row, next_col))

    return valid_neighbors

def reconstruct_path(
    parent: dict[tuple[int, int], tuple[int, int] | None],
    goal: tuple[int, int],
) -> list[tuple[int, int]]:
    """Walk backward through parent pointers from goal to start and reverse."""
    path: list[tuple[int, int]] = []
    current: tuple[int, int] | None = goal
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()
    return path

def bfs(maze: tuple[list[str], tuple[int, int], tuple[int, int]]) -> list[tuple[int, int]] | None:
    """Find the shortest path from start to goal using Breadth-First Search."""
    grid, start, goal = maze

    queue = deque([start])
    visited = {start}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    while queue:
        current = queue.popleft()

        if current == goal:
            return reconstruct_path(parent, goal)

        for next_pos in neighbors(grid, current):
            if next_pos not in visited:
                visited.add(next_pos)
                parent[next_pos] = current
                queue.append(next_pos)

    return None

if __name__ == "__main__":
    maze = load_maze()
    print("Neighbors of (1, 1):", neighbors(maze, (1, 1)))
    print("Neighbors of (1, 3):", neighbors(maze, (1, 3)))

    path = bfs(maze)
    if path is None:
        print("No path found.")
    else:
        print(f"\nShortest path found ({len(path) - 1} steps):")
        print(path)