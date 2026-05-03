class GeneradorCongruencialMixto:
    def __init__(self, semilla: int, a: int = 1664525, c: int = 1013904223, m: int = 2**32):
        self.x = semilla
        self.a = a
        self.c = c
        self.m = m

    def sig(self) -> float:
        """Genera el próximo valor U ∈ (0, 1)."""
        self.x = (self.a * self.x + self.c) % self.m
        return self.x / self.m
