# This will be a class that I will use to determine min and max luck values for specific fishes.
class Luck:
    def __init__(self, min_luck,rarity):
        self.min_luck = min_luck
        self.rarity = rarity
        self.hookable = False
        self.chance = 1
    def luck_calc(self, rod_luck):
        # Calculate the luck value based on the base luck and minimum luck
        if self.min_luck <= 0:
            luck = float('inf')  # If min_luck is 0 or negative, luck is infinite
        else:
            luck = rod_luck/self.min_luck
        self.hookable = rod_luck>= self.min_luck
        return luck
    def hook(self):
        if self.rarity== "Secret":
            self.chance=1/5
        elif self.rarity == "Mythical":
            self.chance=1/2
        else:
            self.chance = 1
        return self.chance