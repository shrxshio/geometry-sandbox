import math
import numpy as np

def numerical_gradient(shape_a, shape_b, x, y, h=1e-4):
    def loss(px, py):
        fa = shape_a.implicit(px, py)
        fb = shape_b.implicit(px, py)
        return fa * fa + fb * fb

    dl_dx = (loss(x + h, y) - loss(x - h, y)) / (2 * h)
    dl_dy = (loss(x, y + h) - loss(x, y - h)) / (2 * h)
    return dl_dx, dl_dy

def find_intersections(
    shape_a, shape_b,
    bounds=(-10, 10, -10, 10),
    grid_n=4, max_iter=50, lr=0.08,
    tol=1e-4, dedup_dist=0.2,
    warm_seeds=None
):
    min_x, max_x, min_y, max_y = bounds
    intersections = []

    # 1. Warm-start seeds (fast convergence from last frame)
    seeds = []
    if warm_seeds:
        seeds.extend(warm_seeds)

    # 2. Coarse grid fallback seeds (in case shapes moved fast)
    xs = np.linspace(min_x, max_x, grid_n)
    ys = np.linspace(min_y, max_y, grid_n)
    for sx in xs:
        for sy in ys:
            seeds.append((float(sx), float(sy)))

    for start_x, start_y in seeds:
        x, y = start_x, start_y

        for _ in range(max_iter):
            gx, gy = numerical_gradient(shape_a, shape_b, x, y)
            grad_norm = math.hypot(gx, gy)

            if grad_norm < 1e-6:
                break
            if grad_norm > 20.0:
                gx /= grad_norm
                gy /= grad_norm

            x -= lr * gx
            y -= lr * gy

            if not (min_x <= x <= max_x and min_y <= y <= max_y):
                break

        fa = shape_a.implicit(x, y)
        fb = shape_b.implicit(x, y)
        loss = fa * fa + fb * fb

        if loss < tol and abs(fa) < 0.05 and abs(fb) < 0.05:
            is_dup = False
            for ix, iy in intersections:
                if math.hypot(x - ix, y - iy) < dedup_dist:
                    is_dup = True
                    break
            if not is_dup:
                intersections.append((x, y))

    return intersections