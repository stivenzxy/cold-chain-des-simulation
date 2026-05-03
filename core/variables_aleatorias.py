"""
Métodos:
    Transformada Inversa  → Exponencial, Triangular, Bernoulli
    Aceptación-Rechazo    → Normal (Ross, Cap. 5)
"""

import math
from core.gcm import GeneradorCongruencialMixto


class GeneradorVA:
    def __init__(self, gcm: GeneradorCongruencialMixto):
        self.gcm = gcm

    # Transformada Inversa ---------------------------------------------

    def exponencial(self, lam: float) -> float:
        """
        X ~ Exp(λ) — Transformada Inversa.
        F⁻¹(U) = −ln(1 − U) / λ
        """
        U = self.gcm.sig()
        return -math.log(1.0 - U) / lam

    def triangular(self, a: float, m: float, b: float) -> float:
        """
        X ~ Triangular(a, m, b) — Transformada Inversa piecewise.
        Quiebre en Fc = (m−a)/(b−a).
        """
        U = self.gcm.sig()
        Fc = (m - a) / (b - a)
        if U <= Fc:
            return a + math.sqrt(U * (b - a) * (m - a))
        else:
            return b - math.sqrt((1.0 - U) * (b - a) * (b - m))

    def bernoulli(self, p: float) -> int:
        """
        X ~ Bernoulli(p) — Comparación directa.
        U ≤ p → 1 (evento),  U > p → 0.
        """
        return 1 if self.gcm.sig() <= p else 0

    # Aceptación-Rechazo -----------------------------------------------

    def normal(self, mu: float, sigma: float) -> float:
        """
        X ~ Normal(μ, σ) — Aceptación-Rechazo con distribución doblada |Z|.

        Envolvente: g(x) = e^(−x), es decir Exp(1).
        Criterio:   Y₂ − (Y₁ − 1)² / 2 > 0
        Signo:      U ≤ 0.5 → +Y₁, sino −Y₁
        """
        while True:
            Y1 = self.exponencial(1.0)
            Y2 = self.exponencial(1.0)
            if Y2 - (Y1 - 1.0) ** 2 / 2.0 > 0:
                Z = Y1 if self.gcm.sig() <= 0.5 else -Y1
                return mu + sigma * Z
