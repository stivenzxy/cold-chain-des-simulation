"""
Procesos DES con SimPy — Cadena de Frio
"""

import simpy
from model.parametros import Parametros
from model.metricas import Metricas
from core.variables_aleatorias import GeneradorVA


def proceso_lote(
    env: simpy.Environment,
    lote_id: int,
    muelles: simpy.Resource,
    inspectores: simpy.Resource,
    params: Parametros,
    metricas: Metricas,
    gen: GeneradorVA,
):
    t_llegada = env.now
    metricas.log_eventos.append((env.now, 'llegada'))

    with muelles.request() as req:
        yield req
        t_descarga = max(0.0, gen.normal(params.mu_descarga, params.sigma_descarga))
        yield env.timeout(t_descarga)

    t_entrada_camara = env.now

    with inspectores.request() as req:
        yield req
        t_espera_camara = env.now - t_entrada_camara

        t_fallo = gen.exponencial(params.lambda_rupt)
        if t_fallo <= t_espera_camara:
            metricas.rupturas += 1
            metricas.total_lotes += 1
            metricas.log_eventos.append((env.now, 'ruptura'))
            return

        t_inspeccion = gen.triangular(params.a_insp, params.m_insp, params.b_insp)
        yield env.timeout(t_inspeccion)

    if gen.bernoulli(params.p_rechazo):
        metricas.rechazados += 1
        metricas.total_lotes += 1
        metricas.log_eventos.append((env.now, 'rechazo'))
        return

    t_despacho = gen.exponencial(params.mu_despacho)
    yield env.timeout(t_despacho)

    metricas.entregados += 1
    metricas.total_lotes += 1
    metricas.tiempos_sistema.append(env.now - t_llegada)
    metricas.tiempos_despacho.append(t_despacho)
    metricas.log_eventos.append((env.now, 'entrega'))


def fuente_camiones(
    env: simpy.Environment,
    params: Parametros,
    muelles: simpy.Resource,
    inspectores: simpy.Resource,
    metricas: Metricas,
    gen: GeneradorVA,
):
    lote_id = 0
    while True:
        yield env.timeout(gen.exponencial(params.lambda_arr))
        lote_id += 1
        env.process(proceso_lote(env, lote_id, muelles, inspectores, params, metricas, gen))
