import random

# --- Tuning numbers (change these to adjust the feel) ---
BAR_WIDTH = 461          # the fish moves along the same bar as the control bar
HALF_STABILITY = 50      # every +50 true stability halves how often/how far the fish moves
BASE_MOVE_CHANCE = 1.0   # darts per second at stability 0
BASE_MOVE_DISTANCE = 120 # max pixels per dart at stability 0

class Stability:
    """Stability has no limits (can be negative or above 100).
    Lower true stability = the fish darts around more often and farther."""
    def __init__(self, rod_stability, fish_stability, rng=None):
        self.rod_stability = rod_stability
        self.fish_stability = fish_stability
        self.rng = rng or random.Random()

    def true_stability(self):
        return self.rod_stability + self.fish_stability

    def stability_calc(self):
        # Movement factor: 1.0 at stability 0, 0.5 at +50, 2.0 at -50, never reaches 0.
        return 0.5 ** (self.true_stability() / HALF_STABILITY)

    def move_chance(self, dt):
        # Chance the fish darts during this frame (dt = seconds since last frame)
        return min(1.0, BASE_MOVE_CHANCE * self.stability_calc() * dt)

    def move_distance(self):
        # Farthest the fish can dart in one move, in pixels
        return BASE_MOVE_DISTANCE * self.stability_calc()

    def update(self, position, dt, stunned=False):
        """Returns the fish's new position on the bar (0..461). A stunned fish stays put."""
        if stunned:
            return position
        if self.rng.random() < self.move_chance(dt):
            position += self.rng.uniform(-self.move_distance(), self.move_distance())
        return max(0, min(BAR_WIDTH, position))
