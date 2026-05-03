from dataclasses import dataclass

@dataclass
class Parametros:
    nombre: str

    # Llegadas ~ Exp(λ_arr)
    lambda_arr: float

    # Descargue ~ Normal(μ, σ)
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


INSP_MANUAL = Parametros(
    nombre         = "Monitoreo Manual",
    lambda_arr     = 4.0,   # camiones/hora
    mu_descarga    = 0.50,  # horas
    sigma_descarga = 0.08,  # horas
    lambda_rupt    = 1.20,  # fallos/hora
    a_insp         = 0.30,  # horas
    m_insp         = 0.50,  # horas
    b_insp         = 1.00,  # horas
    p_rechazo      = 0.15,  # probabilidad
    mu_despacho    = 3.00,  # despachos/hora
)

INSP_IOT = Parametros(
    nombre         = "Sensores IoT",
    lambda_arr     = 4.0,   # camiones/hora
    mu_descarga    = 0.50,  # horas
    sigma_descarga = 0.08,  # horas
    lambda_rupt    = 0.25,  # fallos/hora
    a_insp         = 0.10,  # horas
    m_insp         = 0.25,  # horas
    b_insp         = 0.50,  # horas
    p_rechazo      = 0.05,  # probabilidad
    mu_despacho    = 3.00,  # despachos/hora
)
