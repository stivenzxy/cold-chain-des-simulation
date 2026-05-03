import simpy
from core.gcm import GeneradorCongruencialMixto
from core.variables_aleatorias import GeneradorVA
from model.parametros import Parametros, INSP_MANUAL, INSP_IOT
from model.metricas import Metricas
from model.simulacion import fuente_camiones
from output.graficas import graficar
from core.estadisticas import correr_replicas, imprimir_replicas


def simular(params: Parametros, duracion_h: float = 24.0, semilla: int = 42) -> Metricas:
    gcm = GeneradorCongruencialMixto(semilla)
    gen = GeneradorVA(gcm)
    env = simpy.Environment()
    metricas = Metricas(nombre=params.nombre)
    muelles = simpy.Resource(env, capacity=params.num_muelles)
    inspectores = simpy.Resource(env, capacity=params.num_inspectores)
    env.process(fuente_camiones(env, params, muelles, inspectores, metricas, gen))
    env.run(until=duracion_h)
    return metricas


def imprimir_comparativo(m1: Metricas, m2: Metricas) -> None:
    print(f"\n{'=' * 72}")
    print(f"  ANALISIS COMPARATIVO")
    print(f"{'=' * 72}")
    print(f"  {'Metrica':<34}  {'Manual':>10}  {'IoT':>10}  {'Delta':>12}")
    print(f"  {'-' * 68}")

    def fila(label, v1, v2, sufijo="%"):
        d = v2 - v1
        s = "+" if d >= 0 else ""
        print(f"  {label:<34}  {v1:>9.1f}{sufijo}  {v2:>9.1f}{sufijo}  {s}{d:>10.1f} {'pp' if sufijo == '%' else 'min'}")

    fila("Ruptura cadena de frio", m1.pct_rupturas, m2.pct_rupturas)
    fila("Rechazo en QC", m1.pct_rechazados, m2.pct_rechazados)
    fila("Entrega exitosa", m1.pct_entregados, m2.pct_entregados)
    print(f"  {'-' * 68}")
    fila("Tiempo prom. sistema (min)", m1.avg_tiempo_sistema_min, m2.avg_tiempo_sistema_min, " ")
    fila("Tiempo prom. despacho (min)", m1.avg_tiempo_despacho_min, m2.avg_tiempo_despacho_min, " ")
    print(f"{'=' * 72}")

    red_r = m1.pct_rupturas - m2.pct_rupturas
    red_q = m1.pct_rechazados - m2.pct_rechazados
    mej_e = m2.pct_entregados - m1.pct_entregados

    print(f"\n  CONCLUSIONES")
    print(f"  {'-' * 54}")
    print(f"  - IoT reduce rupturas de cadena en      {red_r:>5.1f} pp")
    print(f"  - IoT reduce rechazos en                {red_q:>5.1f} pp")
    print(f"  - Tasa de entrega exitosa mejora en     {mej_e:>5.1f} pp")
    print(f"  {'-' * 54}")
    print(f"  Favorece deteccion temprana -> menos perdidas -> operacion mas eficiente.")


if __name__ == "__main__":
    DURACION = 24
    SEMILLA  = 42
    N_REPLICAS_PRUEBA = 100

    print(f"\n{'=' * 58}")
    print(f"  SIMULACION: CADENA DE FRIO")
    print(f"  DES con SimPy | GCM propio | {DURACION}h | Semilla {SEMILLA}")
    print(f"{'=' * 58}")

    print("\n[*] Monitoreo Manual ...")
    s1 = simular(INSP_MANUAL, DURACION, SEMILLA)

    print("[*] Sensores IoT ...")
    s2 = simular(INSP_IOT, DURACION, SEMILLA)

    s1.imprimir()
    s2.imprimir()
    imprimir_comparativo(s1, s2)
    graficar(s1, s2, DURACION)

    print(f"\n[*] Corriendo {N_REPLICAS_PRUEBA} replicas por escenario ...")
    rep_manual = correr_replicas(INSP_MANUAL, N_REPLICAS_PRUEBA, duracion_h=DURACION)
    rep_iot    = correr_replicas(INSP_IOT, N_REPLICAS_PRUEBA, duracion_h=DURACION)
    imprimir_replicas(rep_manual, rep_iot)
