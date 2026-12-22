# This will be a class that I will use to determine min and max luck values for specific fishes.
class Luck:
    def __init__(self, min_luck,rarity):
        self.min_luck = min_luck
        self.rarity = rarity
        self.hookable = False
        self.chance = 1
    def luck_calc(self, rod_luck):
        # Calculate the luck value based on the base luck and minimum luck
        luck = rod_luck/self.min_luck
    def hook(self):
        if self.rarity== "Secret":
            self.chance/=5
        elif self.rarity == "Mythical":
            self.chance/=2
        else:
            pass
        return self.chance