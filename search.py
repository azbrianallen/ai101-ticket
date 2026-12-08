# \projects\ai101\ai101-ticket-triage\search.py

"""Maze search utilities for finding valid neighbor states and paths."""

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

def bfs(
    maze: tuple[list[str], tuple[int, int], tuple[int, int]],
) -> tuple[list[tuple[int, int]] | None, int, int]:
    """Find the shortest path using BFS and return (path, expanded_count, max_frontier_len)."""
    grid, start, goal = maze

    queue = deque([start])
    visited = {start}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    expanded_count = 0
    max_frontier_len = len(queue)

    while queue:
        current = queue.popleft()
        expanded_count += 1

        if current == goal:
            return reconstruct_path(parent, goal), expanded_count, max_frontier_len

        for next_pos in neighbors(grid, current):
            if next_pos not in visited:
                visited.add(next_pos)
                parent[next_pos] = current
                queue.append(next_pos)

        if len(queue) > max_frontier_len:
            max_frontier_len = len(queue)

    return None, expanded_count, max_frontier_len

def dfs(
    maze: tuple[list[str], tuple[int, int], tuple[int, int]],
) -> tuple[list[tuple[int, int]] | None, int, int]:
    """Find a path using DFS (LIFO stack) and return (path, expanded_count, max_frontier_len)."""
    grid, start, goal = maze

    frontier = [start]
    visited = {start}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}

    expanded_count = 0
    max_frontier_len = len(frontier)

    while frontier:
        current = frontier.pop()
        expanded_count += 1

        if current == goal:
            return reconstruct_path(parent, goal), expanded_count, max_frontier_len

        for next_pos in neighbors(grid, current):
            if next_pos not in visited:
                visited.add(next_pos)
                parent[next_pos] = current
                frontier.append(next_pos)

        if len(frontier) > max_frontier_len:
            max_frontier_len = len(frontier)

    return None, expanded_count, max_frontier_len

if __name__ == "__main__":
    maze = load_maze()

    bfs_path, bfs_expanded, bfs_max_frontier = bfs(maze)
    if bfs_path is None:
        print("BFS: No path found.")
    else:
        print(
            f"BFS | steps: {len(bfs_path) - 1} | "
            f"expanded: {bfs_expanded} | max frontier: {bfs_max_frontier}"
        )

    dfs_path, dfs_expanded, dfs_max_frontier = dfs(maze)
    if dfs_path is None:
        print("DFS: No path found.")
    else:
        print(
            f"DFS | steps: {len(dfs_path) - 1} | "
            f"expanded: {dfs_expanded} | max frontier: {dfs_max_frontier}"
        )