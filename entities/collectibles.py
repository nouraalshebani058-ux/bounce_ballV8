from dataclasses import dataclass
@dataclass
class Collectible:
    x: float
    y: float
    collected: bool=False
