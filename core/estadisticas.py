import math
from statistics import mean, stdev
from typing import List, Dict, Tuple

import simpy
from scipy.stats import t
from core.gcm import GeneradorCongruencialMixto
from core.variables_aleatorias import GeneradorVA
from model.metricas import Metricas
from model.simulacion import fuente_camiones


def _t_critico(n: int, confianza: float = 0.95) -> float:
    """Calcula el valor t exacto para cualquier cantidad de réplicas."""
    if n <= 1:
        return 0.0 
        
    return t.ppf((1 + confianza) / 2, df=n - 1)


def ic_95(valores: List[float]) -> Tuple[float, float]:
    """Retorna (media, margen_error) con 95% de confianza."""
    n = len(valores)
    if n < 2:
        return (valores[0] if valores else 0.0), 0.0
    m = mean(valores)
    s = stdev(valores)
    t = _t_critico(n)
    margen = t * s / math.sqrt(n)
    return m, margen

def correr_replicas(params, n_replicas: int = 50, duracion_h: float = 24.0) -> List[Dict]:
    resultados = []
    for i in range(n_replicas):
        semilla = 100 + i          # semillas 100–129, reproducibles
        gcm = GeneradorCongruencialMixto(semilla)
        gen = GeneradorVA(gcm)
        env = simpy.Environment()
        m = Metricas(nombre=params.nombre)
        muelles    = simpy.Resource(env, capacity=params.num_muelles)
        inspectores = simpy.Resource(env, capacity=params.num_inspectores)
        env.process(fuente_camiones(env, params, muelles, inspectores, m, gen))
        env.run(until=duracion_h)
        resultados.append({
            'pct_rupturas':    m.pct_rupturas,
            'pct_rechazados':  m.pct_rechazados,
            'pct_entregados':  m.pct_entregados,
            'avg_sistema_min': m.avg_tiempo_sistema_min,
        })
    return resultados


_METRICAS = [
    ('Ruptura cadena de frio',    'pct_rupturas',    '%'  ),
    ('Rechazo en QC',             'pct_rechazados',  '%'  ),
    ('Entrega exitosa',           'pct_entregados',  '%'  ),
    ('Tiempo prom. sistema (min)','avg_sistema_min', 'min'),
]

def imprimir_replicas(res_manual: List[Dict], res_iot: List[Dict]) -> None:
    n = len(res_manual)
    ancho = 85

    print(f"\n{'=' * ancho}")
    print(f"  ANALISIS ESTADISTICO — {n} réplicas | IC 95% de la Diferencia")
    print(f"{'=' * ancho}")
    print(f"  {'Métrica':<28}  {'Diferencia Media':>18}  {'IC 95% Diferencia':>22}  {'Sig.?':>8}")
    print(f"  {'-' * (ancho - 2)}")

    for label, key, unidad in _METRICAS:
        vals_m = [r[key] for r in res_manual]
        vals_i = [r[key] for r in res_iot]
        
        # 1. Calcular las diferencias pareadas (Manual - IoT)
        diferencias = [m - i for m, i in zip(vals_m, vals_i)]
        
        # 2. Calcular media y desviación de las diferencias
        media_dif = mean(diferencias)
        s_dif = stdev(diferencias)
        
        # 3. Calcular el Margen de Error
        t = _t_critico(n)
        margen = t * s_dif / math.sqrt(n)
        
        # 4. Construir el Intervalo de Confianza
        lim_inf = media_dif - margen
        lim_sup = media_dif + margen
        
        # 5. Evaluar si el 0 está dentro del intervalo
        es_significativo = "NO" if lim_inf <= 0 <= lim_sup else "SI"

        str_dif = f"{media_dif:6.2f} {unidad}"
        str_ic = f"[{lim_inf:6.2f}, {lim_sup:6.2f}]"
        
        print(f"  {label:<28}  {str_dif:>18}  {str_ic:>22}  {es_significativo:>8}")

    print(f"{'=' * ancho}")
    print(f"  'SI' = El cero (0) NO está en el IC -> Diferencia estadísticamente significativa")
    print(f"{'=' * ancho}")