"""
Modelo de Atendente.
Complexidade: O(1) para criação e acesso a atributos.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Atendente:
    id: int
    nome: str
    ocupado: bool = False
    cliente_atual_id: Optional[int] = None
    criado_em: datetime = field(default_factory=datetime.now)

    def __repr__(self) -> str:
        status = f"atendendo #{self.cliente_atual_id}" if self.ocupado else "livre"
        return f"Atendente({self.id}, {self.nome}, {status})"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nome": self.nome,
            "ocupado": self.ocupado,
            "cliente_atual_id": self.cliente_atual_id,
            "criado_em": self.criado_em.isoformat(),
        }

    @staticmethod
    def from_dict(d: dict) -> "Atendente":
        a = Atendente(
            id=int(d["id"]),
            nome=d["nome"],
            ocupado=d["ocupado"] in (True, "True", "true", "1"),
            cliente_atual_id=int(d["cliente_atual_id"]) if d["cliente_atual_id"] else None,
        )
        a.criado_em = datetime.fromisoformat(d["criado_em"])
        return a
