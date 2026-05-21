"""
Testes unitários básicos do Sistema de Atendimento.
Execute: python -m pytest tests/ -v
   ou:   python tests/test_sistema.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.estruturas import (
    FilaPrioridade,
    ListaEncadeada,
    Pilha,
    VetorOrdenado,
)
from utils.ordenacao import insertion_sort, merge_sort, quick_sort


# ── Estruturas ────────────────────────────────────────────────────────────────

class TestPilha(unittest.TestCase):
    def test_push_pop(self):
        p = Pilha()
        p.push(1)
        p.push(2)
        self.assertEqual(p.pop(), 2)
        self.assertEqual(p.pop(), 1)

    def test_vazia(self):
        p = Pilha()
        self.assertTrue(p.vazia())
        p.push("x")
        self.assertFalse(p.vazia())

    def test_pop_vazia_levanta_excecao(self):
        p = Pilha()
        with self.assertRaises(IndexError):
            p.pop()


class TestFila(unittest.TestCase):
    def test_fifo(self):
        from utils.estruturas import Fila
        f = Fila()
        f.enqueue("a")
        f.enqueue("b")
        self.assertEqual(f.dequeue(), "a")
        self.assertEqual(f.dequeue(), "b")

    def test_dequeue_vazia(self):
        from utils.estruturas import Fila
        f = Fila()
        with self.assertRaises(IndexError):
            f.dequeue()


class TestFilaPrioridade(unittest.TestCase):
    def test_prioritario_sai_primeiro(self):
        fp = FilaPrioridade()
        fp.enqueue("normal_1", prioridade=1)
        fp.enqueue("urgente", prioridade=0)
        fp.enqueue("normal_2", prioridade=1)
        self.assertEqual(fp.dequeue(), "urgente")

    def test_fifo_mesma_prioridade(self):
        fp = FilaPrioridade()
        fp.enqueue("a", prioridade=1)
        fp.enqueue("b", prioridade=1)
        fp.enqueue("c", prioridade=1)
        self.assertEqual(fp.dequeue(), "a")
        self.assertEqual(fp.dequeue(), "b")

    def test_vazia_levanta_excecao(self):
        fp = FilaPrioridade()
        with self.assertRaises(IndexError):
            fp.dequeue()


class TestVetorOrdenado(unittest.TestCase):
    def test_insercao_ordenada(self):
        v = VetorOrdenado(chave=lambda x: x)
        v.inserir(5)
        v.inserir(2)
        v.inserir(8)
        v.inserir(1)
        self.assertEqual(v.para_lista(), [1, 2, 5, 8])

    def test_busca_binaria_encontra(self):
        v = VetorOrdenado(chave=lambda x: x)
        for i in [3, 7, 1, 9, 4]:
            v.inserir(i)
        self.assertEqual(v.busca_binaria(7), 7)
        self.assertIsNone(v.busca_binaria(99))

    def test_remover(self):
        v = VetorOrdenado(chave=lambda x: x)
        v.inserir(10)
        v.inserir(20)
        v.remover(10)
        self.assertEqual(v.para_lista(), [20])


class TestListaEncadeada(unittest.TestCase):
    def test_inserir_e_iterar(self):
        lista = ListaEncadeada()
        lista.inserir_fim(1)
        lista.inserir_fim(2)
        lista.inserir_inicio(0)
        self.assertEqual(lista.para_lista(), [0, 1, 2])

    def test_remover_por_criterio(self):
        lista = ListaEncadeada()
        for i in range(1, 6):
            lista.inserir_fim(i)
        removidos = lista.remover_por_criterio(lambda x: x % 2 == 0)
        self.assertEqual(sorted(removidos), [2, 4])
        self.assertEqual(lista.para_lista(), [1, 3, 5])

    def test_buscar(self):
        lista = ListaEncadeada()
        lista.inserir_fim("alpha")
        lista.inserir_fim("beta")
        self.assertEqual(lista.buscar(lambda x: x.startswith("b")), "beta")
        self.assertIsNone(lista.buscar(lambda x: x == "nada"))


# ── Ordenação ─────────────────────────────────────────────────────────────────

class TestOrdenacao(unittest.TestCase):
    ENTRADA = [5, 3, 8, 1, 9, 2, 7, 4, 6]
    ESPERADO = [1, 2, 3, 4, 5, 6, 7, 8, 9]

    def test_insertion_sort(self):
        self.assertEqual(insertion_sort(self.ENTRADA), self.ESPERADO)

    def test_merge_sort(self):
        self.assertEqual(merge_sort(self.ENTRADA), self.ESPERADO)

    def test_quick_sort(self):
        self.assertEqual(quick_sort(self.ENTRADA), self.ESPERADO)

    def test_ordenacao_com_chave(self):
        dados = [("b", 2), ("a", 1), ("c", 3)]
        self.assertEqual(
            merge_sort(dados, chave=lambda x: x[0]),
            [("a", 1), ("b", 2), ("c", 3)],
        )

    def test_lista_vazia(self):
        self.assertEqual(merge_sort([]), [])

    def test_lista_um_elemento(self):
        self.assertEqual(insertion_sort([42]), [42])


# ── Sistema (integração leve) ─────────────────────────────────────────────────

class TestSistema(unittest.TestCase):
    def setUp(self):
        """Usa diretório temporário para não sujar dados reais."""
        import tempfile
        self.tmpdir = tempfile.mkdtemp()
        # Redireciona caminho de dados
        import data.persistencia as p
        p.DATA_DIR = self.tmpdir
        p.CLIENTES_FILE = os.path.join(self.tmpdir, "clientes.json")
        p.ATENDENTES_FILE = os.path.join(self.tmpdir, "atendentes.json")
        p.ATENDIMENTOS_FILE = os.path.join(self.tmpdir, "atendimentos.json")

        from services.sistema import SistemaAtendimento
        self.s = SistemaAtendimento()

    def test_cadastrar_cliente(self):
        c = self.s.cadastrar_cliente("Alice", "11999999999")
        self.assertEqual(c.nome, "Alice")
        self.assertEqual(c.id, 1)

    def test_busca_binaria_cliente(self):
        self.s.cadastrar_cliente("Bob", "11888888888")
        self.s.cadastrar_cliente("Carol", "11777777777")
        self.s.cadastrar_cliente("Dave", "11666666666")
        found = self.s.buscar_cliente_por_id(2)
        self.assertIsNotNone(found)
        self.assertEqual(found.nome, "Carol")

    def test_fluxo_completo(self):
        c = self.s.cadastrar_cliente("Eve", "11555555555")
        a = self.s.cadastrar_atendente("Atendente1")
        self.s.enfileirar_cliente(c.id)
        at = self.s.chamar_proximo(a.id)
        self.assertFalse(at.finalizado)
        fin = self.s.finalizar_atendimento(at.id, a.id)
        self.assertTrue(fin.finalizado)

    def test_undo_finalizacao(self):
        c = self.s.cadastrar_cliente("Frank", "11444444444")
        a = self.s.cadastrar_atendente("Atendente2")
        self.s.enfileirar_cliente(c.id)
        at = self.s.chamar_proximo(a.id)
        self.s.finalizar_atendimento(at.id, a.id)
        reaberto = self.s.desfazer_ultima_finalizacao()
        self.assertFalse(reaberto.finalizado)

    def test_prioridade_fila(self):
        c_normal = self.s.cadastrar_cliente("Normal", "111", prioridade=False)
        c_prio = self.s.cadastrar_cliente("Prio", "222", prioridade=True)
        a = self.s.cadastrar_atendente("Atendente3")
        # Normal entra primeiro, mas prioritário deve ser chamado antes
        self.s.enfileirar_cliente(c_normal.id)
        self.s.enfileirar_cliente(c_prio.id)
        at = self.s.chamar_proximo(a.id)
        self.assertEqual(at.cliente_id, c_prio.id)

    def test_nome_vazio_levanta_erro(self):
        with self.assertRaises(ValueError):
            self.s.cadastrar_cliente("", "11999999999")

    def test_fila_vazia_levanta_erro(self):
        a = self.s.cadastrar_atendente("Atendente4")
        with self.assertRaises(ValueError):
            self.s.chamar_proximo(a.id)

    def test_remover_inativos(self):
        c = self.s.cadastrar_cliente("Inativo", "000")
        self.s.desativar_cliente(c.id)
        removidos = self.s.remover_clientes_inativos()
        self.assertEqual(len(removidos), 1)
        self.assertIsNone(self.s.buscar_cliente_por_id(c.id))

    def test_top5(self):
        a = self.s.cadastrar_atendente("At5")
        for i in range(3):
            c = self.s.cadastrar_cliente(f"C{i}", f"00{i}")
            for _ in range(i + 1):
                self.s.enfileirar_cliente(c.id)
                at = self.s.chamar_proximo(a.id)
                self.s.finalizar_atendimento(at.id, a.id)
                a.ocupado = False  # reset manual para teste
        top = self.s.top5_clientes_mais_atendidos()
        self.assertLessEqual(len(top), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
