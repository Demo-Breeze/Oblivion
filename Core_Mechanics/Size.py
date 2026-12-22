import random
class Size:
    def __init__(self, maxsize,minsize):
        self.maxsize = maxsize
        self.minsize = minsize
        self.size = None
    def size_calc(self):
        self.size = random.uniform(self.minsize,self.maxsize)
        return self.size
    def money_calc(self,size=None):
        if size is None:
            size = self.size if self.size is not None else self.size_calc()
        return size/self.minsize