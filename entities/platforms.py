import math
class PlatformMotion:
    def __init__(self, data):
        self.data=data; self.base=data["x"]; self.phase=0
    def update(self,dt):
        d=self.data
        if d.get("type")=="moving":
            self.phase+=dt*d.get("speed",1.0)
            d["x"]=self.base+math.sin(self.phase)*d.get("range",90)
