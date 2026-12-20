"""Delta-time physics helpers with substepped collision resolution."""
from dataclasses import dataclass
import math

@dataclass
class Body:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    radius: float = 19.0
    on_ground: bool = False
    coyote: float = 0.0
    jump_buffer: float = 0.0
    invulnerable: float = 0.0

def clamp_world_bounds(body, world_width):
    """Keep the circular player fully inside the horizontal world limits."""
    minimum = body.radius
    maximum = max(minimum, float(world_width) - body.radius)
    if body.x < minimum:
        body.x = minimum
        if body.vx < 0:
            body.vx = 0.0
    elif body.x > maximum:
        body.x = maximum
        if body.vx > 0:
            body.vx = 0.0
    return body.x


def circle_rect(cx, cy, radius, rect):
    px = max(rect.left, min(cx, rect.right))
    py = max(rect.top, min(cy, rect.bottom))
    dx, dy = cx-px, cy-py
    return dx*dx + dy*dy <= radius*radius

def resolve_circle_rect(body, rect, previous_y=None, one_way=False):
    """Resolve the deepest circle/AABB overlap; returns contact normal or None."""
    if one_way:
        if body.vy < 0 or previous_y is None or previous_y + body.radius > rect.top + 5:
            return None
        if body.y + body.radius < rect.top or body.x+body.radius < rect.left or body.x-body.radius > rect.right:
            return None
        body.y = rect.top-body.radius
        body.vy = 0
        body.on_ground = True
        return (0,-1)
    px=max(rect.left,min(body.x,rect.right)); py=max(rect.top,min(body.y,rect.bottom))
    dx,dy=body.x-px,body.y-py
    d2=dx*dx+dy*dy
    if d2 >= body.radius*body.radius: return None
    if d2 > 1e-8:
        d=math.sqrt(d2); nx,ny=dx/d,dy/d
        penetration=body.radius-d
    else:
        choices=[(abs(body.x-rect.left),-1,0),(abs(rect.right-body.x),1,0),
                 (abs(body.y-rect.top),0,-1),(abs(rect.bottom-body.y),0,1)]
        _,nx,ny=min(choices,key=lambda q:q[0])
        penetration=body.radius+min(abs(body.x-rect.left),abs(rect.right-body.x),abs(body.y-rect.top),abs(rect.bottom-body.y))
    body.x += nx*penetration
    body.y += ny*penetration
    if nx and body.vx*nx < 0: body.vx=0
    if ny and body.vy*ny < 0: body.vy=0
    if ny < -0.45: body.on_ground=True
    return nx,ny
