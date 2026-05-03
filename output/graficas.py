"""
Graficas de resultados — Cadena de Frio
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from model.metricas import Metricas


def _reconstruir_eventos(log):
    """Devuelve (tiempos, entregas_acum, perdidas_acum, n_sistema) desde log_eventos."""
    ev = sorted(log, key=lambda e: e[0])
    tiempos, entregas, perdidas, en_sistema = [0.0], [0], [0], [0]
    e_acc = p_acc = n = 0
    for t, tipo in ev:
        if tipo == 'llegada':
            n += 1
        elif tipo == 'entrega':
            e_acc += 1
            n -= 1
        else:  # ruptura o rechazo
            p_acc += 1
            n -= 1
        tiempos.append(t)
        entregas.append(e_acc)
        perdidas.append(p_acc)
        en_sistema.append(n)
    return tiempos, entregas, perdidas, en_sistema


def graficar(m1: Metricas, m2: Metricas, duracion_h: float) -> None:

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Simulacion Cadena de Frio — {duracion_h}h simuladas', fontsize=14, fontweight='bold')

    # ── 1. KPIs comparativos ──────────────────────────────────────────────────
    ax = axes[0, 0]
    kpis  = ['Rupturas', 'Rechazos', 'Entregas']
    vals1 = [m1.pct_rupturas, m1.pct_rechazados, m1.pct_entregados]
    vals2 = [m2.pct_rupturas, m2.pct_rechazados, m2.pct_entregados]
    x, w  = range(3), 0.35
    ax.bar([i - w/2 for i in x], vals1, w, label='Manual', color='#e74c3c', alpha=0.85)
    ax.bar([i + w/2 for i in x], vals2, w, label='IoT',    color='#2ecc71', alpha=0.85)
    ax.set_xticks(list(x))
    ax.set_xticklabels(kpis)
    ax.set_ylabel('%')
    ax.set_title('KPIs comparativos')
    ax.legend()
    ax.yaxis.set_major_formatter(ticker.PercentFormatter())

    # ── 2. Evolucion acumulada ────────────────────────────────────────────────
    ax = axes[0, 1]
    for m, label in [(m1, 'Manual'), (m2, 'IoT')]:
        color = '#e74c3c' if label == 'Manual' else '#2ecc71'
        t, entregas, perdidas, _ = _reconstruir_eventos(m.log_eventos)
        ax.step(t, entregas, where='post', color=color, linewidth=1.8, label=f'{label} entregas')
        ax.step(t, perdidas, where='post', color=color, linewidth=1.2, linestyle='--', label=f'{label} perdidas')
    ax.set_xlim(0, duracion_h)
    ax.set_xlabel('Tiempo (h)')
    ax.set_ylabel('Lotes acumulados')
    ax.set_title('Evolucion del sistema en el tiempo')
    ax.legend(fontsize=8)

    # ── 3. Boxplot tiempo en sistema ──────────────────────────────────────────
    ax = axes[1, 0]
    data   = [[t * 60 for t in m.tiempos_sistema] for m in (m1, m2) if m.tiempos_sistema]
    labels = [m.nombre.split('—')[1].strip() for m in (m1, m2) if m.tiempos_sistema]
    bp = ax.boxplot(data, labels=labels, patch_artist=True, widths=0.4)
    for patch, color in zip(bp['boxes'], ['#e74c3c', '#2ecc71']):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_ylabel('Minutos')
    ax.set_title('Tiempo en sistema — lotes entregados')

    # ── 4. Lotes en el sistema en el tiempo ───────────────────────────────────
    ax = axes[1, 1]
    for m, label in [(m1, 'Manual'), (m2, 'IoT')]:
        color = '#e74c3c' if label == 'Manual' else '#2ecc71'
        t, _, _, n_sistema = _reconstruir_eventos(m.log_eventos)
        ax.step(t, n_sistema, where='post', color=color, linewidth=1.5, label=label)
    ax.set_xlim(0, duracion_h)
    ax.set_xlabel('Tiempo (h)')
    ax.set_ylabel('Lotes en el sistema')
    ax.set_title('Lotes en el sistema en el tiempo')
    ax.yaxis.set_major_locator(ticker.MaxNLocator(integer=True))
    ax.legend()

    plt.tight_layout()
    plt.savefig('output/resultados_simulacion.png', dpi=150, bbox_inches='tight')
    plt.show()
