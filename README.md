# Geometry Sandbox Tool

![Geometry Sandbox](screenshot.png)

An interactive Python/Pygame geometry application supporting real-time dragging, custom shape generation, and dynamic intersection finding via gradient descent.

## Features
- **Resizable & Zoomable Coordinate Plane:** Scroll to zoom, press `R` to reset.
- **Custom Shape Generation:** Supports Line segments, Circles, Ellipses, and Polygons.
- **Draggable Points & Labels:** Direct manipulation of control points with live updates.
- **Gradient Descent Intersection Solver:** Finds intersections between arbitrary shapes by minimizing `L(x,y) = F_A(x,y)^2 + F_B(x,y)^2` using numerical gradients, multi-seed initialization, warm-start caching, and deduplication.

## Tech Stack
- Python 3
- Pygame
- NumPy
- Git

## How to Run
```bash
pip install -r requirements.txt
python main.py