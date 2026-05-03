from dataclasses import dataclass, field
from typing import List


@dataclass
class Metricas:
    nombre: str
    total_lotes: int = 0
    rupturas: int = 0
    rechazados: int = 0
    entregados: int = 0
    tiempos_sistema: List[float] = field(default_factory=list)
    tiempos_despacho: List[float] = field(default_factory=list)
    log_eventos: List[tuple] = field(default_factory=list)  # (tiempo, 'llegada'|'entrega'|'ruptura'|'rechazo')

    @property
    def pct_rupturas(self) -> float:
        return self.rupturas / self.total_lotes * 100 if self.total_lotes else 0.0

    @property
    def pct_rechazados(self) -> float:
        return self.rechazados / self.total_lotes * 100 if self.total_lotes else 0.0

    @property
    def pct_entregados(self) -> float:
        return self.entregados / self.total_lotes * 100 if self.total_lotes else 0.0

    @property
    def avg_tiempo_sistema_min(self) -> float:
        return sum(self.tiempos_sistema) / len(self.tiempos_sistema) * 60 if self.tiempos_sistema else 0.0

    @property
    def avg_tiempo_despacho_min(self) -> float:
        return sum(self.tiempos_despacho) / len(self.tiempos_despacho) * 60 if self.tiempos_despacho else 0.0

    def imprimir(self) -> None:
        print(f"\n{'=' * 58}")
        print(f"  {self.nombre}")
        print(f"{'=' * 58}")
        print(f"  {'Lotes procesados':<38}: {self.total_lotes:>5}")
        print(f"  {'Ruptura cadena de frio':<38}: {self.rupturas:>5}  ({self.pct_rupturas:>5.1f} %)")
        print(f"  {'Rechazados en QC':<38}: {self.rechazados:>5}  ({self.pct_rechazados:>5.1f} %)")
        print(f"  {'Entregados exitosamente':<38}: {self.entregados:>5}  ({self.pct_entregados:>5.1f} %)")
        print(f"  {'Tiempo prom. en sistema':<38}: {self.avg_tiempo_sistema_min:>7.1f} min")
        print(f"  {'Tiempo prom. de despacho':<38}: {self.avg_tiempo_despacho_min:>7.1f} min")
        print(f"{'=' * 58}")
