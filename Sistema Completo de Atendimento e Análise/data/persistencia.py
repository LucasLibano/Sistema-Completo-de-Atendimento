"""
Camada de persistência de dados em JSON (clientes, atendentes, atendimentos).

Complexidade de carga/salvamento: O(n) onde n = número de registros.
"""
import csv
import json
import os
from typing import List

from models.atendente import Atendente
from models.atendimento import Atendimento
from models.cliente import Cliente

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

CLIENTES_FILE = os.path.join(DATA_DIR, "clientes.json")
ATENDENTES_FILE = os.path.join(DATA_DIR, "atendentes.json")
ATENDIMENTOS_FILE = os.path.join(DATA_DIR, "atendimentos.json")


def _garantir_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


# ── Clientes ──────────────────────────────────────────────────────────────────

def salvar_clientes(clientes: List[Cliente]) -> None:
    _garantir_dir()
    with open(CLIENTES_FILE, "w", encoding="utf-8") as f:
        json.dump([c.to_dict() for c in clientes], f, ensure_ascii=False, indent=2)


def carregar_clientes() -> List[Cliente]:
    _garantir_dir()
    if not os.path.exists(CLIENTES_FILE):
        return []
    with open(CLIENTES_FILE, encoding="utf-8") as f:
        return [Cliente.from_dict(d) for d in json.load(f)]


# ── Atendentes ────────────────────────────────────────────────────────────────

def salvar_atendentes(atendentes: List[Atendente]) -> None:
    _garantir_dir()
    with open(ATENDENTES_FILE, "w", encoding="utf-8") as f:
        json.dump([a.to_dict() for a in atendentes], f, ensure_ascii=False, indent=2)


def carregar_atendentes() -> List[Atendente]:
    _garantir_dir()
    if not os.path.exists(ATENDENTES_FILE):
        return []
    with open(ATENDENTES_FILE, encoding="utf-8") as f:
        return [Atendente.from_dict(d) for d in json.load(f)]


# ── Atendimentos ──────────────────────────────────────────────────────────────

def salvar_atendimentos(atendimentos: List[Atendimento]) -> None:
    _garantir_dir()
    with open(ATENDIMENTOS_FILE, "w", encoding="utf-8") as f:
        json.dump([a.to_dict() for a in atendimentos], f, ensure_ascii=False, indent=2)


def carregar_atendimentos() -> List[Atendimento]:
    _garantir_dir()
    if not os.path.exists(ATENDIMENTOS_FILE):
        return []
    with open(ATENDIMENTOS_FILE, encoding="utf-8") as f:
        return [Atendimento.from_dict(d) for d in json.load(f)]


# ── Exportar CSV ──────────────────────────────────────────────────────────────

def exportar_csv_atendimentos(atendimentos: List[Atendimento], caminho: str) -> str:
    """Exporta lista de atendimentos para CSV. Retorna caminho do arquivo."""
    _garantir_dir()
    if not caminho:
        caminho = os.path.join(DATA_DIR, "relatorio_atendimentos.csv")
    campos = ["id", "cliente_id", "atendente_id", "inicio", "fim",
              "duracao_segundos", "finalizado", "espera_segundos"]
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        for a in atendimentos:
            writer.writerow(a.to_dict())
    return caminho


def exportar_csv_clientes(clientes: List[Cliente], caminho: str = "") -> str:
    """Exporta clientes para CSV."""
    _garantir_dir()
    if not caminho:
        caminho = os.path.join(DATA_DIR, "relatorio_clientes.csv")
    campos = ["id", "nome", "telefone", "prioridade", "ativo", "criado_em"]
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        for c in clientes:
            writer.writerow(c.to_dict())
    return caminho
