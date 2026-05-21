"""
Algoritmos de ordenação implementados do zero.

- insertion_sort: O(n²) pior caso, O(n) melhor caso (lista quase ordenada)
- merge_sort:     O(n log n) sempre — usado em relatórios
- quick_sort:     O(n log n) médio, O(n²) pior caso
"""
from typing import Any, Callable, List


def insertion_sort(lista: List[Any], chave: Callable[[Any], Any] = lambda x: x) -> List[Any]:
    """
    Ordenação por inserção. Estável. O(n²) pior / O(n) melhor.
    Bom para listas pequenas ou quase ordenadas.
    """
    arr = list(lista)
    for i in range(1, len(arr)):
        atual = arr[i]
        j = i - 1
        while j >= 0 and chave(arr[j]) > chave(atual):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = atual
    return arr


def merge_sort(lista: List[Any], chave: Callable[[Any], Any] = lambda x: x) -> List[Any]:
    """
    Merge sort recursivo. Estável. O(n log n) sempre.
    Usado em relatórios de tempo médio e ranking.
    """
    if len(lista) <= 1:
        return list(lista)
    meio = len(lista) // 2
    esq = merge_sort(lista[:meio], chave)
    dir_ = merge_sort(lista[meio:], chave)
    return _merge(esq, dir_, chave)


def _merge(esq: list, dir_: list, chave: Callable) -> list:
    resultado = []
    i = j = 0
    while i < len(esq) and j < len(dir_):
        if chave(esq[i]) <= chave(dir_[j]):
            resultado.append(esq[i])
            i += 1
        else:
            resultado.append(dir_[j])
            j += 1
    resultado.extend(esq[i:])
    resultado.extend(dir_[j:])
    return resultado


def quick_sort(lista: List[Any], chave: Callable[[Any], Any] = lambda x: x) -> List[Any]:
    """
    Quick sort in-place (esquema Lomuto). O(n log n) médio.
    """
    arr = list(lista)
    _quick_sort_rec(arr, 0, len(arr) - 1, chave)
    return arr


def _quick_sort_rec(arr: list, esq: int, dir_: int, chave: Callable) -> None:
    if esq < dir_:
        pi = _particionar(arr, esq, dir_, chave)
        _quick_sort_rec(arr, esq, pi - 1, chave)
        _quick_sort_rec(arr, pi + 1, dir_, chave)


def _particionar(arr: list, esq: int, dir_: int, chave: Callable) -> int:
    pivo = chave(arr[dir_])
    i = esq - 1
    for j in range(esq, dir_):
        if chave(arr[j]) <= pivo:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[dir_] = arr[dir_], arr[i + 1]
    return i + 1
