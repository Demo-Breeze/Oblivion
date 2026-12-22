import random
class Stability:
    def __init__(self, rod_stability, fish_stability):
        self.rod_stability = rod_stability
        self.fish_stability = fish_stability
    def stability_calc(self):
        true_stability = self.rod_stability + self.fish_stability
        #The idea is that the lower the true stability the more likely the fish moves around the control screen and the farther it moves