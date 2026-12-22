class Progress_Speed:
    def __init__(self, rod_progress,fish_progress):
        self.rod_progress = rod_progress
        self.fish_progress = fish_progress
    def progress_calc(self):
        true_progress = self.rod_progress + self.fish_progress
        finalprogress = 51.875 * (1 + true_progress/100)
        return finalprogress
    """It takes approximately 8 seconds to fill the progress bar when the progress speed is 0, so according to this logic, If i want 
    to make  a progress bar that is rectangular in shape and has a widtth of 461 pxiels so as to fit with the control bar,logically
    the bar can not start at 0 pixels so therefore it should start at 46 pixels so if it is a fish with a very low stability the player does not instantly lose
    the fish. So the progress bas start at 46 and ends at 461 so the rectangle sprite has to start at 46 pixels away from the beginnning of the progress bar
    and if the player loses progress then the bar can reach zero. So for this i will use the true progress which is a sum of
    fish and rod progress and divide 415 pixels by 8 seconds to get the total time at 0 progress. This gives us 51.875 pixels per second
    if the fish has a progress speed of zero. So therefore we can take this value and add it to the value of true progress/10 to get the final progress movement.
    On further review I realized that this would work much better if i used 51.875 multiplied by 1+ true_progress/100 as it gives u a more fufilling progress speed that is not in the negatives at the extreme."""