"""Deterministic collision surface profiles for authored terrain pieces.

Each profile is fitted to the visible grass line of its supplied cut-out
(measured column by column from the sprite alpha), so the ball rolls on the
surface that is actually drawn:

* speed_down / slope_down: item x..x+width is the rim-to-rim span of the bowl;
  height is the visible inner depth (about 0.286 * width for the art).
* speed_bump: height is the visible crown height (about 0.476 * width).
"""
import math

# Exponents fitted to the supplied artwork (max deviation about 3 px).
BOWL_EXPONENT = 1.15
BUMP_EXPONENT = 0.75


def surface_y(item, world_x):
    """Return the walkable grass surface Y for a terrain item."""
    kind, x, y, width = item[:4]
    if kind == "ramp":
        # Straight ramp: ['ramp', x, y_start, width, y_end] (works up or down).
        t = max(0.0, min(1.0, (float(world_x)-float(x))/max(1.0, float(width))))
        return float(y) + (float(item[4]) - float(y)) * t
    height = float(item[4]) if len(item) > 4 else max(42.0, float(width) * 0.38)
    t = max(0.0, min(1.0, (float(world_x)-float(x))/max(1.0, float(width))))
    wave = max(0.0, math.sin(math.pi*t))
    if kind in ("speed_down", "slope_down"):
        # Concave bowl: the rims meet the flat floor and the centre drops.
        return float(y) + height * (wave ** BOWL_EXPONENT)
    if kind == "speed_bump":
        # Convex hump: round crown with smooth transitions into the floor.
        return float(y) - height * (wave ** BUMP_EXPONENT)
    if kind == "going_up":
        return float(y) - height * (0.62 + 0.38*t)
    # The supplied upward-slope cut-out has a short embedded toe and a long rise.
    normalized_rise = 0.74 * (1.0 - (1.0-t) ** 1.3)
    return float(y) - height * normalized_rise
