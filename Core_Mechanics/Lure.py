import time
class Lure:
    def __init__(self,lure):
        self.lure = lure
    def lure_calc(self):
        if self.lure >= 100:
            return True
        else:
            remaining_lure = 100 - self.lure
            time.sleep(remaining_lure/5)
            return True