"""
Modelo de Atendimento (registro histórico).
Complexidade: O(1) para criação e acesso a atributos.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Atendimento:
    id: int
    cliente_id: int
    atendente_id: int
    inicio: datetime = field(default_factory=datetime.now)
    fim: Optional[datetime] = None
    duracao_segundos: Optional[float] = None
    finalizado: bool = False
    espera_segundos: Optional[float] = None  # tempo de espera na fila

    def finalizar(self, atendente_id: int) -> None:
        self.fim = datetime.now()
        self.atendente_id = atendente_id
        self.duracao_segundos = (self.fim - self.inicio).total_seconds()
        self.finalizado = True

    def __repr__(self) -> str:
        status = "finalizado" if self.finalizado else "em andamento"
        return (
            f"Atendimento({self.id}, cliente={self.cliente_id}, "
            f"atendente={self.atendente_id}, {status})"
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "cliente_id": self.cliente_id,
            "atendente_id": self.atendente_id,
            "inicio": self.inicio.isoformat(),
            "fim": self.fim.isoformat() if self.fim else "",
            "duracao_segundos": self.duracao_segundos if self.duracao_segundos is not None else "",
            "finalizado": self.finalizado,
            "espera_segundos": self.espera_segundos if self.espera_segundos is not None else "",
        }

    @staticmethod
    def from_dict(d: dict) -> "Atendimento":
        a = Atendimento(
            id=int(d["id"]),
            cliente_id=int(d["cliente_id"]),
            atendente_id=int(d["atendente_id"]),
        )
        a.inicio = datetime.fromisoformat(d["inicio"])
        a.fim = datetime.fromisoformat(d["fim"]) if d.get("fim") else None
        a.duracao_segundos = float(d["duracao_segundos"]) if d.get("duracao_segundos") else None
        a.finalizado = d["finalizado"] in (True, "True", "true", "1")
        a.espera_segundos = float(d["espera_segundos"]) if d.get("espera_segundos") else None
        return a
