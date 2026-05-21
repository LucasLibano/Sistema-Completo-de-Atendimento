"""
Modelo de Cliente.
Complexidade: O(1) para criação e acesso a atributos.
"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Cliente:
    id: int
    nome: str
    telefone: str
    prioridade: bool = False  # True = prioritário (idoso, grávida, etc.)
    ativo: bool = True
    criado_em: datetime = field(default_factory=datetime.now)

    def __repr__(self) -> str:
        tipo = "[PRIO]" if self.prioridade else "[NORM]"
        status = "ativo" if self.ativo else "inativo"
        return f"Cliente({self.id}, {self.nome}, {tipo}, {status})"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nome": self.nome,
            "telefone": self.telefone,
            "prioridade": self.prioridade,
            "ativo": self.ativo,
            "criado_em": self.criado_em.isoformat(),
        }

    @staticmethod
    def from_dict(d: dict) -> "Cliente":
        c = Cliente(
            id=int(d["id"]),
            nome=d["nome"],
            telefone=d["telefone"],
            prioridade=d["prioridade"] in (True, "True", "true", "1"),
            ativo=d["ativo"] in (True, "True", "true", "1"),
        )
        c.criado_em = datetime.fromisoformat(d["criado_em"])
        return c
