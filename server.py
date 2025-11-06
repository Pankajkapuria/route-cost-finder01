# route_cost_finder.py
import pygame
import heapq
import time
import sys

# ---------- Configuration ----------
WIDTH, HEIGHT = 900, 600
NODE_RADIUS = 18
FPS = 60
ANIMATION_DELAY = 0.25  # seconds between node visits during animation

# ---------- Sample Graph (positions + adjacency list with weights) ----------
# Nodes are labeled 'A','B',... with positions for visualization
positions = {
    'A': (120, 120),
    'B': (300, 80),
    'C': (500, 120),
    'D': (700, 100),
    'E': (220, 300),
    'F': (420, 300),
    'G': (620, 320),
    'H': (480, 480),
}

graph = {
    'A': [('B', 2), ('E', 4)],
    'B': [('A', 2), ('C', 3), ('E', 2)],
    'C': [('B', 3), ('D', 4), ('F', 3)],
    'D': [('C', 4), ('G', 2)],
    'E': [('A', 4), ('B', 2), ('F', 4), ('H', 6)],
    'F': [('E', 4), ('C', 3), ('G', 2), ('H', 3)],
    'G': [('D', 2), ('F', 2), ('H', 4)],
    'H': [('E', 6), ('F', 3), ('G', 4)],
}

# ---------- Dijkstra Implementation ----------
def dijkstra(graph, source, target):
    dist = {node: float('inf') for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0
    pq = [(0, source)]
    visited_order = []  # To animate order of visits

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        visited_order.append(u)
        if u == target:
            break
        for v, w in graph[u]:
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                heapq.heappush(pq, (alt, v))

    # reconstruct path
    if dist[target] == float('inf'):
        return None, visited_order, dist
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path, visited_order, dist

# ---------- Pygame Visualization ----------
def draw_graph(screen, positions, graph, visited=set(), path=set(), font=None):
    screen.fill((30, 30, 30))
    # draw edges
    for u, edges in graph.items():
        for v, w in edges:
            pygame.draw.line(screen, (100, 100, 100), positions[u], positions[v], 2)
            # draw weight near middle
            mx = (positions[u][0] + positions[v][0]) // 2
            my = (positions[u][1] + positions[v][1]) // 2
            if font:
                txt = font.render(str(w), True, (200, 200, 200))
                screen.blit(txt, (mx - txt.get_width()//2, my - txt.get_height()//2))

    # draw path edges thicker and highlighted
    if path:
        path_nodes = list(path)
        for i in range(len(path_nodes)-1):
            u, v = path_nodes[i], path_nodes[i+1]
            pygame.draw.line(screen, (50, 200, 50), positions[u], positions[v], 6)

    # draw nodes
    for node, pos in positions.items():
        color = (200, 200, 200)
        if node in visited:
            color = (200, 160, 60)  # visited color
        if node in path:
            color = (50, 200, 50)   # path color
        pygame.draw.circle(screen, color, pos, NODE_RADIUS)
        pygame.draw.circle(screen, (20, 20, 20), pos, NODE_RADIUS, 2)
        if font:
            label = font.render(node, True, (10, 10, 10))
            screen.blit(label, (pos[0] - label.get_width()//2, pos[1] - label.get_height()//2))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Route Cost Finder - Dijkstra Visualizer")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 16)
    small = pygame.font.SysFont("Arial", 14)

    source = 'A'
    target = 'H'
    path = []
    visited = set()
    running = True
    animating = False
    visited_order = []
    last_step_time = 0
    step_index = 0
    dist_info = {}

    instructions = [
        "SPACE: Run Dijkstra's and animate",
        "R: Reset",
        f"Source: {source}, Target: {target}"
    ]

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not animating:
                    # run dijkstra and get visit order
                    path, visited_order, dist_info = dijkstra(graph, source, target)
                    animating = True
                    visited = set()
                    step_index = 0
                    last_step_time = time.time()
                elif event.key == pygame.K_r:
                    path = []
                    visited = set()
                    animating = False
                    visited_order = []
                    step_index = 0

        # animation handling
        if animating and visited_order:
            now = time.time()
            if step_index < len(visited_order) and now - last_step_time >= ANIMATION_DELAY:
                visited.add(visited_order[step_index])
                step_index += 1
                last_step_time = now
            # stop animating when done
            if step_index >= len(visited_order):
                animating = False

        # draw everything
        draw_graph(screen, positions, graph, visited=visited, path=set(path) if path else set(), font=small)

        # show legend/text
        y = 10
        for line in instructions:
            txt = font.render(line, True, (230, 230, 230))
            screen.blit(txt, (10, y))
            y += 22

        # show distances if computed
        if dist_info:
            y += 10
            for node in sorted(dist_info.keys()):
                d = dist_info[node]
                s = f"{node}: {'∞' if d==float('inf') else d}"
                txt = small.render(s, True, (200, 200, 200))
                screen.blit(txt, (WIDTH - 140, y))
                y += 18

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
