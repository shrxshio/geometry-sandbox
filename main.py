import pygame
import sys
from canvas import Canvas
from shapes import Point, LineShape, CircleShape, EllipseShape, PolygonShape
from intersection import find_intersections

WIDTH, HEIGHT = 1000, 700

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Geometry Sandbox Tool")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 16)

    canvas = Canvas(WIDTH, HEIGHT)

    pA = Point(-4, 2, "A")
    pB = Point(4, -1, "B")
    pO = Point(0, 0, "O")

    pP1 = Point(-3, -3, "P1")
    pP2 = Point(-1, -4, "P2")
    pP3 = Point(-2, -1, "P3")

    points = [pA, pB, pO, pP1, pP2, pP3]

    shapes = [
        LineShape(pA, pB),
        CircleShape(pO, 2.5),
        EllipseShape(pO, 4.0, 2.0),
        PolygonShape([pP1, pP2, pP3]),
    ]

    dragging_item = None
    cached_intersections = []
    pair_cache = {}  # (i, j) -> list of last intersections
    needs_recompute = True

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                W, H = event.w, event.h
                screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
                canvas.resize(W, H)
                needs_recompute = True

            elif event.type == pygame.MOUSEWHEEL:
                factor = 1.1 if event.y > 0 else 0.9
                canvas.zoom(factor, pygame.mouse.get_pos())
                needs_recompute = True

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    canvas.origin_x = WIDTH // 2
                    canvas.origin_y = HEIGHT // 2
                    canvas.scale = 50.0
                    needs_recompute = True

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mx, my = event.pos
                    for p in reversed(points):
                        px, py = canvas.world_to_screen(p.x, p.y)
                        if (mx - px)**2 + (my - py)**2 <= (p.radius + 5)**2:
                            dragging_item = p
                            break

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging_item = None

            elif event.type == pygame.MOUSEMOTION:
                if dragging_item is not None:
                    wx, wy = canvas.screen_to_world(*event.pos)
                    dragging_item.x = round(wx, 2)
                    dragging_item.y = round(wy, 2)
                    needs_recompute = True

        canvas.draw(screen, font)

        for s in shapes:
            s.draw(canvas, screen, font)

        for p in points:
            canvas.draw_point(screen, font, p, is_dragging=(p == dragging_item))

        if needs_recompute:
            cached_intersections = []
            min_x, max_y = canvas.screen_to_world(0, 0)
            max_x, min_y = canvas.screen_to_world(WIDTH, HEIGHT)
            bounds = (min_x, max_x, min_y, max_y)

            for i in range(len(shapes)):
                for j in range(i + 1, len(shapes)):
                    key = (i, j)
                    warm = pair_cache.get(key, [])
                    pts = find_intersections(
                        shapes[i], shapes[j],
                        bounds=bounds,
                        grid_n=4,
                        max_iter=50,
                        warm_seeds=warm
                    )
                    pair_cache[key] = pts
                    cached_intersections.extend(pts)

            # Deduplicate
            unique = []
            for ix, iy in cached_intersections:
                dup = False
                for ux, uy in unique:
                    if ((ix - ux)**2 + (iy - uy)**2) ** 0.5 < 0.2:
                        dup = True
                        break
                if not dup:
                    unique.append((ix, iy))
            cached_intersections = unique
            needs_recompute = False

        for ix, iy in cached_intersections:
            canvas.draw_intersection(screen, ix, iy, font=font)

        legend = font.render(
            "Drag points | Scroll: Zoom | R: Reset View | Yellow/Red = Gradient Descent Intersections",
            True, (200, 200, 220)
        )
        screen.blit(legend, (15, 15))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()