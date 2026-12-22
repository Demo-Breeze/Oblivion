import random
# --- Tuning numbers ---
MAX_STUN = 100           # stun is confined to 0..100
MAX_STUN_SECONDS = 3.0   # how long a stun lasts at stun = 100
CHECK_INTERVAL = 5.0     # seconds between stun rolls while the fish is not stunned

class Stun:
    """Stun is 0..100. Higher stun = a stun is more likely and lasts longer."""
    def __init__(self, stun, rng=None):
        self.stun = max(0, min(MAX_STUN, stun))
        self.rng = rng or random.Random()
        self.remaining = 0.0     # seconds of stun left
        self.since_check = 0.0

    def stun_calc(self):
        # Chance (0..1) that a roll stuns the fish
        return self.stun / MAX_STUN

    def stun_duration(self):
        return MAX_STUN_SECONDS * self.stun / MAX_STUN

    def is_stunned(self):
        return self.remaining > 0

    def update(self, dt):
        """Call every frame. Returns True while the fish is stunned."""
        if self.is_stunned():
            self.remaining -= dt
            if self.remaining <= 0:
                self.remaining = 0.0
                self.since_check = 0.0
            return self.is_stunned()
        self.since_check += dt
        if self.since_check >= CHECK_INTERVAL:
            self.since_check = 0.0
            if self.rng.random() < self.stun_calc():
                self.remaining = self.stun_duration()
        return self.is_stunned()

