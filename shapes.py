import math
import pygame

class Point:
    def __init__(self, x, y, label=""):
        self.x = x
        self.y = y
        self.label = label
        self.radius = 7


class Shape:
    def __init__(self, name="Shape", color=(200, 100, 255)):
        self.name = name
        self.color = color

    def implicit(self, x, y):
        raise NotImplementedError

    def draw(self, canvas, screen, font):
        raise NotImplementedError


class LineShape(Shape):
    def __init__(self, p1: Point, p2: Point, color=(0, 220, 180)):
        super().__init__("Line", color)
        self.p1 = p1
        self.p2 = p2

    def implicit(self, x, y):
        x1, y1 = self.p1.x, self.p1.y
        x2, y2 = self.p2.x, self.p2.y
        dx, dy = x2 - x1, y2 - y1
        len_sq = dx*dx + dy*dy
        if len_sq == 0:
            return math.hypot(x - x1, y - y1)
        t = max(0.0, min(1.0, ((x - x1)*dx + (y - y1)*dy) / len_sq))
        proj_x = x1 + t * dx
        proj_y = y1 + t * dy
        return math.hypot(x - proj_x, y - proj_y)

    def draw(self, canvas, screen, font):
        sx1, sy1 = canvas.world_to_screen(self.p1.x, self.p1.y)
        sx2, sy2 = canvas.world_to_screen(self.p2.x, self.p2.y)
        pygame.draw.line(screen, self.color, (sx1, sy1), (sx2, sy2), 3)


class CircleShape(Shape):
    def __init__(self, center: Point, radius: float, color=(255, 120, 180)):
        super().__init__("Circle", color)
        self.center = center
        self.radius = radius

    def implicit(self, x, y):
        return math.hypot(x - self.center.x, y - self.center.y) - self.radius

    def draw(self, canvas, screen, font):
        sx, sy = canvas.world_to_screen(self.center.x, self.center.y)
        sr = int(self.radius * canvas.scale)
        if sr > 1:
            pygame.draw.circle(screen, self.color, (sx, sy), sr, 3)


class EllipseShape(Shape):
    def __init__(self, center: Point, rx: float, ry: float, color=(180, 140, 255)):
        super().__init__("Ellipse", color)
        self.center = center
        self.rx = rx
        self.ry = ry

    def implicit(self, x, y):
        # Approximate signed boundary distance via scaled radius
        dx = (x - self.center.x) / max(self.rx, 1e-6)
        dy = (y - self.center.y) / max(self.ry, 1e-6)
        return (math.hypot(dx, dy) - 1.0) * min(self.rx, self.ry)

    def draw(self, canvas, screen, font):
        sx, sy = canvas.world_to_screen(self.center.x, self.center.y)
        srx = int(self.rx * canvas.scale)
        sry = int(self.ry * canvas.scale)
        if srx > 1 and sry > 1:
            rect = pygame.Rect(sx - srx, sy - sry, srx * 2, sry * 2)
            pygame.draw.ellipse(screen, self.color, rect, 3)


class PolygonShape(Shape):
    def __init__(self, vertices, color=(255, 200, 80)):
        super().__init__("Polygon", color)
        self.vertices = vertices  # list of Point objects

    def implicit(self, x, y):
        # Distance to nearest polygon edge
        min_dist = float("inf")
        n = len(self.vertices)
        for i in range(n):
            p1 = self.vertices[i]
            p2 = self.vertices[(i + 1) % n]
            x1, y1 = p1.x, p1.y
            x2, y2 = p2.x, p2.y
            dx, dy = x2 - x1, y2 - y1
            len_sq = dx*dx + dy*dy
            if len_sq == 0:
                d = math.hypot(x - x1, y - y1)
            else:
                t = max(0.0, min(1.0, ((x - x1)*dx + (y - y1)*dy) / len_sq))
                px = x1 + t * dx
                py = y1 + t * dy
                d = math.hypot(x - px, y - py)
            if d < min_dist:
                min_dist = d
        return min_dist

    def draw(self, canvas, screen, font):
        screen_pts = [canvas.world_to_screen(p.x, p.y) for p in self.vertices]
        if len(screen_pts) >= 3:
            pygame.draw.polygon(screen, self.color, screen_pts, 3)