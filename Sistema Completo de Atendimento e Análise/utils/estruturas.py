"""
Estruturas de dados customizadas para o sistema.

Complexidades:
- ListaEncadeada: inserção O(1), remoção O(n), busca O(n)
- Pilha: push/pop O(1)
- Fila: enqueue/dequeue O(1)
- FilaPrioridade: enqueue O(log n) via heapq, dequeue O(log n)
- VetorOrdenado: inserção O(n), busca binária O(log n)
"""
import heapq
from typing import Any, Callable, Generic, Iterator, Optional, TypeVar

T = TypeVar("T")


# ── Lista Encadeada ───────────────────────────────────────────────────────────

class No:
    """Nó da lista encadeada."""

    def __init__(self, valor: Any) -> None:
        self.valor = valor
        self.proximo: Optional["No"] = None

    def __repr__(self) -> str:
        return f"No({self.valor})"


class ListaEncadeada:
    """
    Lista encadeada simples.
    - inserir_inicio / inserir_fim: O(1) / O(n)
    - remover_por_criterio: O(n)
    - buscar: O(n)
    """

    def __init__(self) -> None:
        self._cabeca: Optional[No] = None
        self._tamanho: int = 0

    def inserir_fim(self, valor: Any) -> None:
        novo = No(valor)
        if self._cabeca is None:
            self._cabeca = novo
        else:
            atual = self._cabeca
            while atual.proximo:
                atual = atual.proximo
            atual.proximo = novo
        self._tamanho += 1

    def inserir_inicio(self, valor: Any) -> None:
        novo = No(valor)
        novo.proximo = self._cabeca
        self._cabeca = novo
        self._tamanho += 1

    def remover_por_criterio(self, criterio: Callable[[Any], bool]) -> list:
        """Remove todos os nós que satisfazem o critério. Retorna lista dos removidos."""
        removidos = []
        anterior: Optional[No] = None
        atual = self._cabeca
        while atual:
            if criterio(atual.valor):
                removidos.append(atual.valor)
                if anterior:
                    anterior.proximo = atual.proximo
                else:
                    self._cabeca = atual.proximo
                self._tamanho -= 1
            else:
                anterior = atual
            atual = atual.proximo
        return removidos

    def buscar(self, criterio: Callable[[Any], bool]) -> Optional[Any]:
        """Busca linear O(n)."""
        atual = self._cabeca
        while atual:
            if criterio(atual.valor):
                return atual.valor
            atual = atual.proximo
        return None

    def para_lista(self) -> list:
        resultado = []
        atual = self._cabeca
        while atual:
            resultado.append(atual.valor)
            atual = atual.proximo
        return resultado

    def __len__(self) -> int:
        return self._tamanho

    def __iter__(self) -> Iterator:
        atual = self._cabeca
        while atual:
            yield atual.valor
            atual = atual.proximo

    def __repr__(self) -> str:
        return f"ListaEncadeada({self.para_lista()})"


# ── Pilha ─────────────────────────────────────────────────────────────────────

class Pilha:
    """
    Pilha (LIFO) baseada em lista Python.
    - push / pop / topo: O(1)
    Usada para desfazer última ação de finalização.
    """

    def __init__(self) -> None:
        self._dados: list = []

    def push(self, item: Any) -> None:
        self._dados.append(item)

    def pop(self) -> Any:
        if self.vazia():
            raise IndexError("Pilha vazia")
        return self._dados.pop()

    def topo(self) -> Any:
        if self.vazia():
            raise IndexError("Pilha vazia")
        return self._dados[-1]

    def vazia(self) -> bool:
        return len(self._dados) == 0

    def __len__(self) -> int:
        return len(self._dados)

    def __repr__(self) -> str:
        return f"Pilha({self._dados})"


# ── Fila Comum ────────────────────────────────────────────────────────────────

class Fila:
    """
    Fila (FIFO) baseada em collections.deque.
    - enqueue / dequeue: O(1)
    Usada para atendimentos normais.
    """

    def __init__(self) -> None:
        from collections import deque
        self._dados: "deque" = deque()

    def enqueue(self, item: Any) -> None:
        self._dados.append(item)

    def dequeue(self) -> Any:
        if self.vazia():
            raise IndexError("Fila vazia")
        return self._dados.popleft()

    def vazia(self) -> bool:
        return len(self._dados) == 0

    def __len__(self) -> int:
        return len(self._dados)

    def __iter__(self) -> Iterator:
        return iter(self._dados)

    def __repr__(self) -> str:
        return f"Fila({list(self._dados)})"


# ── Fila de Prioridade ────────────────────────────────────────────────────────

class FilaPrioridade:
    """
    Fila de prioridade usando heapq (min-heap).
    - enqueue: O(log n)
    - dequeue: O(log n)
    Prioridade 0 = maior prioridade (urgente), 1 = normal.
    Desempate por ordem de chegada (contador).
    """

    def __init__(self) -> None:
        self._heap: list = []
        self._contador: int = 0  # garante FIFO em caso de empate

    def enqueue(self, item: Any, prioridade: int = 1) -> None:
        """prioridade 0 = urgente, 1 = normal."""
        heapq.heappush(self._heap, (prioridade, self._contador, item))
        self._contador += 1

    def dequeue(self) -> Any:
        if self.vazia():
            raise IndexError("Fila de prioridade vazia")
        _, _, item = heapq.heappop(self._heap)
        return item

    def peek(self) -> Any:
        if self.vazia():
            raise IndexError("Fila de prioridade vazia")
        return self._heap[0][2]

    def vazia(self) -> bool:
        return len(self._heap) == 0

    def __len__(self) -> int:
        return len(self._heap)

    def __repr__(self) -> str:
        return f"FilaPrioridade(tamanho={len(self._heap)})"


# ── Vetor Ordenado (para busca binária) ───────────────────────────────────────

class VetorOrdenado:
    """
    Vetor mantido ordenado por chave.
    - inserir: O(n) (shift para manter ordem)
    - busca_binaria: O(log n)
    - remover: O(n)
    Usado para busca rápida de clientes por id.
    """

    def __init__(self, chave: Callable[[Any], Any] = lambda x: x) -> None:
        self._dados: list = []
        self._chave = chave

    def inserir(self, item: Any) -> None:
        pos = self._posicao_insercao(self._chave(item))
        self._dados.insert(pos, item)

    def _posicao_insercao(self, valor_chave: Any) -> int:
        """Busca binária para posição de inserção. O(log n) comparações, O(n) shift."""
        esq, dir_ = 0, len(self._dados)
        while esq < dir_:
            meio = (esq + dir_) // 2
            if self._chave(self._dados[meio]) < valor_chave:
                esq = meio + 1
            else:
                dir_ = meio
        return esq

    def busca_binaria(self, valor_chave: Any) -> Optional[Any]:
        """Busca binária iterativa. O(log n)."""
        esq, dir_ = 0, len(self._dados) - 1
        while esq <= dir_:
            meio = (esq + dir_) // 2
            chave_meio = self._chave(self._dados[meio])
            if chave_meio == valor_chave:
                return self._dados[meio]
            elif chave_meio < valor_chave:
                esq = meio + 1
            else:
                dir_ = meio - 1
        return None

    def remover(self, valor_chave: Any) -> Optional[Any]:
        """Remove item pela chave. O(n)."""
        item = self.busca_binaria(valor_chave)
        if item is not None:
            self._dados.remove(item)
        return item

    def atualizar(self, item: Any) -> None:
        """Remove e reinsere (chave não muda, mas outros campos sim). O(n)."""
        self.remover(self._chave(item))
        self.inserir(item)

    def para_lista(self) -> list:
        return list(self._dados)

    def __len__(self) -> int:
        return len(self._dados)

    def __iter__(self) -> Iterator:
        return iter(self._dados)

    def __repr__(self) -> str:
        return f"VetorOrdenado({self._dados})"
