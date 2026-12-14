import pygame

class Canvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.scale = 50.0
        self.origin_x = width // 2
        self.origin_y = height // 2
        self.bg_color = (20, 20, 25)
        self.grid_color = (40, 40, 50)
        self.axis_color = (100, 100, 120)
        self.text_color = (180, 180, 200)
        self.point_color = (0, 200, 255)
        self.point_hover_color = (255, 200, 0)

    def world_to_screen(self, x, y):
        sx = self.origin_x + x * self.scale
        sy = self.origin_y - y * self.scale
        return int(sx), int(sy)

    def screen_to_world(self, sx, sy):
        x = (sx - self.origin_x) / self.scale
        y = (self.origin_y - sy) / self.scale
        return x, y

    def zoom(self, factor, mouse_pos):
        # Zoom toward mouse cursor
        wx, wy = self.screen_to_world(*mouse_pos)
        self.scale = max(15.0, min(200.0, self.scale * factor))
        # Keep cursor world point anchored
        self.origin_x = mouse_pos[0] - wx * self.scale
        self.origin_y = mouse_pos[1] + wy * self.scale

    def draw(self, screen, font):
        screen.fill(self.bg_color)

        step = 1
        while step * self.scale < 25:
            step *= 2

        min_x, max_y = self.screen_to_world(0, 0)
        max_x, min_y = self.screen_to_world(self.width, self.height)

        x = int(min_x // step) * step
        while x <= max_x:
            sx, _ = self.world_to_screen(x, 0)
            pygame.draw.line(screen, self.grid_color, (sx, 0), (sx, self.height), 1)
            if x != 0:
                lbl = font.render(str(x), True, (100, 100, 120))
                screen.blit(lbl, (sx + 3, self.origin_y + 3))
            x += step

        y = int(min_y // step) * step
        while y <= max_y:
            _, sy = self.world_to_screen(0, y)
            pygame.draw.line(screen, self.grid_color, (0, sy), (self.width, sy), 1)
            if y != 0:
                lbl = font.render(str(y), True, (100, 100, 120))
                screen.blit(lbl, (self.origin_x + 3, sy - 15))
            y += step

        ox, oy = self.world_to_screen(0, 0)
        pygame.draw.line(screen, self.axis_color, (0, oy), (self.width, oy), 2)
        pygame.draw.line(screen, self.axis_color, (ox, 0), (ox, self.height), 2)

        label_x = font.render("X", True, self.text_color)
        label_y = font.render("Y", True, self.text_color)
        screen.blit(label_x, (self.width - 25, oy + 5))
        screen.blit(label_y, (ox + 8, 10))

    def draw_point(self, screen, font, point, is_dragging=False):
        sx, sy = self.world_to_screen(point.x, point.y)
        color = self.point_hover_color if is_dragging else self.point_color
        pygame.draw.circle(screen, color, (sx, sy), point.radius)
        pygame.draw.circle(screen, (255, 255, 255), (sx, sy), point.radius, 1)

        label_surf = font.render(point.label, True, (255, 255, 255))
        screen.blit(label_surf, (sx + 10, sy - 10))

    def draw_intersection(self, screen, x, y, font=None):
        sx, sy = self.world_to_screen(x, y)
        pygame.draw.circle(screen, (255, 60, 60), (sx, sy), 8, 2)
        pygame.draw.circle(screen, (255, 230, 0), (sx, sy), 4)
        if font is not None:
            coord_lbl = font.render(f"({x:.2f}, {y:.2f})", True, (255, 220, 100))
            screen.blit(coord_lbl, (sx + 10, sy + 4))

    def resize(self, width, height):
        self.width = width
        self.height = height
        self.origin_x = width // 2
        self.origin_y = height // 2