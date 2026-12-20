import math
class AnimationState:
    def __init__(self):
        self.squash=1.0; self.stretch=1.0; self.phase=0.0
    def update(self, dt, speed, grounded, landed=False):
        self.phase += dt*(5+abs(speed)*.035)
        target_s,target_t=(1.0,1.0)
        if not grounded: target_s,target_t=.88,1.16
        if landed: target_s,target_t=1.24,.78
        self.squash += (target_s-self.squash)*min(1,dt*14)
        self.stretch += (target_t-self.stretch)*min(1,dt*14)
