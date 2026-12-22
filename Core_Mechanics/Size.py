import random
class Size:
    def __init__(self, maxsize,minsize):
        self.maxsize = maxsize
        self.minsize = minsize
    def size_calc(self):
        size = random.uniform(self.minsize,self.maxsize)
        return size
    def money_calc(self):
        size = self.size_calc()
        multiplier = size/self.minsize
        return multiplier