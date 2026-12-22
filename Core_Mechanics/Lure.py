import time
class Lure:
    def __init__(self,lure):
        self.lure = lure
        self.elapsed = 0.0
    def wait_time(self):
        if self.lure >= 100:
            return 0.0
        return (100-self.lure)/5
    def start(self):
        self.elapsed = 0.0

    def update(self,dt):
        self.elapsed+= dt
        return self.elapsed >= self.wait_time()