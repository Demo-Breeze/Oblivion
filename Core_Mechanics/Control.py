#Height of control bar is 73, maximum width is 461
#control is measured using a float value between 0 and 1, where 0 is no control and 1 is full control
class Control:
    def __init__(self, control):
        self.control = control
    def control_width(self):
        control_width = (self.control)*461
        return control_width