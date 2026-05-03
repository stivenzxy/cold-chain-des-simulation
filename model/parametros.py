"""
Parámetros de los escenarios de simulación.
Todas las unidades de tiempo en HORAS.
"""

from dataclasses import dataclass


@dataclass
class Parametros:
    """Configuración completa de un escenario."""

    nombre: str

    # Llegadas — inter-arrivals ~ Exp(λ_arr)
    lambda_arr: float

    # Descargue — Normal(μ, σ)
    mu_descarga: float
    sigma_descarga: float

    # Cámara de frío — fallo ~ Exp(λ_rupt)
    lambda_rupt: float

    # Control de calidad — Triangular(a, m, b)
    a_insp: float
    m_insp: float
    b_insp: float

    # Rechazo — Bernoulli(p)
    p_rechazo: float

    # Despacho — Exp(μ)
    mu_despacho: float

    # Recursos
    num_muelles: int = 2
    num_inspectores: int = 2


# ── Escenario 1: Monitoreo Manual ────────────────────────────────────────────

ESCENARIO_1 = Parametros(
    nombre         = "Escenario 1 — Monitoreo Manual",
    lambda_arr     = 4.0,
    mu_descarga    = 0.50,
    sigma_descarga = 0.08,
    lambda_rupt    = 1.20,
    a_insp         = 0.30,
    m_insp         = 0.50,
    b_insp         = 1.00,
    p_rechazo      = 0.15,
    mu_despacho    = 3.00,
)

# ── Escenario 2: Sensores IoT ────────────────────────────────────────────────

ESCENARIO_2 = Parametros(
    nombre         = "Escenario 2 — Sensores IoT",
    lambda_arr     = 4.0,
    mu_descarga    = 0.50,
    sigma_descarga = 0.08,
    lambda_rupt    = 0.25,
    a_insp         = 0.10,
    m_insp         = 0.25,
    b_insp         = 0.50,
    p_rechazo      = 0.05,
    mu_despacho    = 3.00,
)
