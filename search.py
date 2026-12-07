# \projects\ai101\ai101-ticket-triage\search.py

"""Maze search utilities for finding valid neighbor states and paths."""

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

if __name__ == "__main__":
    maze = load_maze()
    print("Neighbors of (1, 1):", neighbors(maze, (1, 1)))
    print("Neighbors of (1, 3):", neighbors(maze, (1, 3)))

