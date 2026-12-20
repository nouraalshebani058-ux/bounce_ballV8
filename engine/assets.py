"""Central asset registry with cached image transforms."""
from pathlib import Path
import pygame
ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "assets"
_CACHE = {}

def image(key, size=None):
    path = ASSET / key
    cache_key = (str(path), size)
    if cache_key not in _CACHE:
        surf = pygame.image.load(str(path)).convert_alpha()
        if size:
            surf = pygame.transform.smoothscale(surf, size)
        _CACHE[cache_key] = surf
    return _CACHE[cache_key]

def optional_image(*candidates, size=None):
    for candidate in candidates:
        p = ASSET / candidate
        if p.exists():
            return image(candidate, size)
    return None
