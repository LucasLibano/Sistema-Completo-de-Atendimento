"""
Serviço principal do sistema de atendimento.

Concentra todas as regras de negócio, orquestra as estruturas de dados
e chama a camada de persistência.

Complexidades justificadas:
- Cadastro cliente: O(n) inserção no VetorOrdenado (shift), O(1) lista encadeada
- Busca por id: O(log n) busca binária no VetorOrdenado
- Enfileirar: O(log n) FilaPrioridade / O(1) Fila comum
- Chamar próximo: O(log n) FilaPrioridade dequeue
- Desfazer: O(1) Pilha pop
- Remover inativos: O(n) ListaEncadeada
- Relatório tempo médio: O(n) iteração + O(n log n) merge_sort
"""
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from data.persistencia import (
    carregar_atendentes,
    carregar_atendimentos,
    carregar_clientes,
    exportar_csv_atendimentos,
    exportar_csv_clientes,
    salvar_atendentes,
    salvar_atendimentos,
    salvar_clientes,
)
from models.atendente import Atendente
from models.atendimento import Atendimento
from models.cliente import Cliente
from utils.estruturas import (
    FilaPrioridade,
    ListaEncadeada,
    Pilha,
    VetorOrdenado,
)
from utils.logger import logger
from utils.ordenacao import merge_sort

ALERTA_ESPERA_SEGUNDOS = 300  # 5 minutos


class SistemaAtendimento:
    def __init__(self) -> None:
        # Vetor ordenado por id para busca binária O(log n)
        self._clientes_vec: VetorOrdenado = VetorOrdenado(chave=lambda c: c.id)
        # Lista encadeada para gerenciamento de clientes ativos
        self._clientes_lista: ListaEncadeada = ListaEncadeada()
        # Vetor simples para atendentes
        self._atendentes: List[Atendente] = []
        # Fila unificada com prioridade (urgentes na frente, FIFO em caso de empate)
        self._fila: FilaPrioridade = FilaPrioridade()
        # Controle de entrada na fila: cliente_id -> datetime
        self._entrada_fila: Dict[int, datetime] = {}
        # Histórico completo
        self._atendimentos: List[Atendimento] = []
        # Pilha para desfazer última finalização
        self._pilha_undo: Pilha = Pilha()
        # Contadores de id
        self._proximo_id_cliente: int = 1
        self._proximo_id_atendente: int = 1
        self._proximo_id_atendimento: int = 1

        self._carregar_dados()

    # ── Inicialização ─────────────────────────────────────────────────────────

    def _carregar_dados(self) -> None:
        clientes = carregar_clientes()
        for c in clientes:
            self._clientes_vec.inserir(c)
            self._clientes_lista.inserir_fim(c)
            if c.id >= self._proximo_id_cliente:
                self._proximo_id_cliente = c.id + 1

        self._atendentes = carregar_atendentes()
        for a in self._atendentes:
            if a.id >= self._proximo_id_atendente:
                self._proximo_id_atendente = a.id + 1

        self._atendimentos = carregar_atendimentos()
        for at in self._atendimentos:
            if at.id >= self._proximo_id_atendimento:
                self._proximo_id_atendimento = at.id + 1

        logger.info(
            f"Dados carregados: {len(clientes)} clientes, "
            f"{len(self._atendentes)} atendentes, "
            f"{len(self._atendimentos)} atendimentos."
        )

    def _salvar_tudo(self) -> None:
        salvar_clientes(self._clientes_vec.para_lista())
        salvar_atendentes(self._atendentes)
        salvar_atendimentos(self._atendimentos)

    # ── Clientes ──────────────────────────────────────────────────────────────

    def cadastrar_cliente(self, nome: str, telefone: str, prioridade: bool = False) -> Cliente:
        if not nome.strip():
            raise ValueError("Nome não pode ser vazio.")
        if not telefone.strip():
            raise ValueError("Telefone não pode ser vazio.")

        cliente = Cliente(
            id=self._proximo_id_cliente,
            nome=nome.strip(),
            telefone=telefone.strip(),
            prioridade=prioridade,
        )
        self._proximo_id_cliente += 1
        self._clientes_vec.inserir(cliente)       # O(n) inserção ordenada
        self._clientes_lista.inserir_fim(cliente)  # O(n) append fim
        self._salvar_tudo()
        logger.info(f"Cliente cadastrado: {cliente}")
        return cliente

    def buscar_cliente_por_id(self, cliente_id: int) -> Optional[Cliente]:
        """Busca binária O(log n)."""
        return self._clientes_vec.busca_binaria(cliente_id)

    def listar_clientes(self, apenas_ativos: bool = False) -> List[Cliente]:
        clientes = self._clientes_vec.para_lista()
        if apenas_ativos:
            return [c for c in clientes if c.ativo]
        return clientes

    def remover_clientes_inativos(self) -> List[Cliente]:
        """
        Remove clientes inativos da lista encadeada e do vetor.
        Verifica se não há atendimento em aberto.
        Complexidade: O(n) lista + O(n) vetor.
        """
        em_aberto = {a.cliente_id for a in self._atendimentos if not a.finalizado}

        def pode_remover(c: Cliente) -> bool:
            if not c.ativo:
                if c.id in em_aberto:
                    logger.warning(
                        f"Cliente {c.id} inativo mas tem atendimento em aberto — não removido."
                    )
                    return False
                return True
            return False

        removidos = self._clientes_lista.remover_por_criterio(pode_remover)
        for c in removidos:
            self._clientes_vec.remover(c.id)
        self._salvar_tudo()
        logger.info(f"Clientes inativos removidos: {[c.id for c in removidos]}")
        return removidos

    def desativar_cliente(self, cliente_id: int) -> None:
        cliente = self.buscar_cliente_por_id(cliente_id)
        if cliente is None:
            raise ValueError(f"Cliente {cliente_id} não encontrado.")
        em_aberto = any(
            a.cliente_id == cliente_id and not a.finalizado
            for a in self._atendimentos
        )
        if em_aberto:
            raise ValueError("Não é possível desativar cliente com atendimento em aberto.")
        cliente.ativo = False
        self._clientes_vec.atualizar(cliente)
        self._salvar_tudo()
        logger.info(f"Cliente {cliente_id} desativado.")

    # ── Atendentes ────────────────────────────────────────────────────────────

    def cadastrar_atendente(self, nome: str) -> Atendente:
        if not nome.strip():
            raise ValueError("Nome do atendente não pode ser vazio.")
        atendente = Atendente(id=self._proximo_id_atendente, nome=nome.strip())
        self._proximo_id_atendente += 1
        self._atendentes.append(atendente)
        self._salvar_tudo()
        logger.info(f"Atendente cadastrado: {atendente}")
        return atendente

    def buscar_atendente(self, atendente_id: int) -> Optional[Atendente]:
        for a in self._atendentes:
            if a.id == atendente_id:
                return a
        return None

    def listar_atendentes(self) -> List[Atendente]:
        return list(self._atendentes)

    def atendente_livre(self) -> Optional[Atendente]:
        for a in self._atendentes:
            if not a.ocupado:
                return a
        return None

    # ── Fila ──────────────────────────────────────────────────────────────────

    def enfileirar_cliente(self, cliente_id: int) -> None:
        """
        Coloca cliente na fila. Prioritários: prioridade 0; normais: prioridade 1.
        FilaPrioridade garante que prioritários saem antes, mantendo FIFO por chegada.
        Complexidade: O(log n).
        """
        cliente = self.buscar_cliente_por_id(cliente_id)
        if cliente is None:
            raise ValueError(f"Cliente {cliente_id} não encontrado.")
        if not cliente.ativo:
            raise ValueError(f"Cliente {cliente_id} está inativo.")

        prioridade = 0 if cliente.prioridade else 1
        self._fila.enqueue(cliente_id, prioridade)
        self._entrada_fila[cliente_id] = datetime.now()
        logger.info(f"Cliente {cliente_id} enfileirado (prioridade={prioridade}).")

    def tamanho_fila(self) -> int:
        return len(self._fila)

    def verificar_alertas_espera(self) -> List[Tuple[int, float]]:
        """
        Retorna lista de (cliente_id, segundos_espera) para clientes
        aguardando mais que ALERTA_ESPERA_SEGUNDOS.
        """
        agora = datetime.now()
        alertas = []
        for cid, entrada in self._entrada_fila.items():
            espera = (agora - entrada).total_seconds()
            if espera > ALERTA_ESPERA_SEGUNDOS:
                alertas.append((cid, espera))
        return alertas

    # ── Atendimento ───────────────────────────────────────────────────────────

    def chamar_proximo(self, atendente_id: int) -> Atendimento:
        """
        Chama próximo cliente da fila, considerando prioridade.
        Cria registro de atendimento.
        Complexidade: O(log n) dequeue.
        """
        if self._fila.vazia():
            raise ValueError("Não há clientes na fila.")
        atendente = self.buscar_atendente(atendente_id)
        if atendente is None:
            raise ValueError(f"Atendente {atendente_id} não encontrado.")
        if atendente.ocupado:
            raise ValueError(f"Atendente {atendente_id} já está ocupado.")

        cliente_id = self._fila.dequeue()
        entrada = self._entrada_fila.pop(cliente_id, None)
        espera = (datetime.now() - entrada).total_seconds() if entrada else None

        atendimento = Atendimento(
            id=self._proximo_id_atendimento,
            cliente_id=cliente_id,
            atendente_id=atendente_id,
            espera_segundos=espera,
        )
        self._proximo_id_atendimento += 1
        self._atendimentos.append(atendimento)

        atendente.ocupado = True
        atendente.cliente_atual_id = cliente_id

        self._salvar_tudo()
        logger.info(f"Atendimento iniciado: {atendimento}")
        return atendimento

    def finalizar_atendimento(self, atendimento_id: int, atendente_id: int) -> Atendimento:
        """
        Finaliza atendimento. Salva estado anterior na pilha de undo.
        Complexidade: O(n) busca + O(1) push pilha.
        """
        atendimento = self._buscar_atendimento(atendimento_id)
        if atendimento is None:
            raise ValueError(f"Atendimento {atendimento_id} não encontrado.")
        if atendimento.finalizado:
            raise ValueError(f"Atendimento {atendimento_id} já foi finalizado.")

        # Salvar snapshot para undo (cópia dos campos relevantes)
        snapshot = {
            "atendimento_id": atendimento.id,
            "fim_anterior": atendimento.fim,
            "duracao_anterior": atendimento.duracao_segundos,
            "finalizado_anterior": atendimento.finalizado,
            "atendente_id": atendente_id,
        }
        self._pilha_undo.push(snapshot)

        atendimento.finalizar(atendente_id)

        atendente = self.buscar_atendente(atendente_id)
        if atendente:
            atendente.ocupado = False
            atendente.cliente_atual_id = None

        self._salvar_tudo()
        logger.info(f"Atendimento finalizado: {atendimento}")
        return atendimento

    def desfazer_ultima_finalizacao(self) -> Atendimento:
        """
        Desfaz a última finalização usando a pilha de undo.
        Complexidade: O(1) pop pilha + O(n) busca atendimento.
        """
        if self._pilha_undo.vazia():
            raise ValueError("Nenhuma ação para desfazer.")
        snap = self._pilha_undo.pop()
        atendimento = self._buscar_atendimento(snap["atendimento_id"])
        if atendimento is None:
            raise ValueError("Atendimento do undo não encontrado.")

        # Reverter estado
        atendimento.fim = snap["fim_anterior"]
        atendimento.duracao_segundos = snap["duracao_anterior"]
        atendimento.finalizado = snap["finalizado_anterior"]

        # Reverter atendente
        atendente = self.buscar_atendente(snap["atendente_id"])
        if atendente:
            atendente.ocupado = True
            atendente.cliente_atual_id = atendimento.cliente_id

        self._salvar_tudo()
        logger.info(f"Undo aplicado: atendimento {atendimento.id} reaberto.")
        return atendimento

    def _buscar_atendimento(self, atendimento_id: int) -> Optional[Atendimento]:
        """Busca recursiva no histórico. O(n)."""
        return self._busca_recursiva(self._atendimentos, atendimento_id, 0)

    def _busca_recursiva(
        self, lista: List[Atendimento], aid: int, idx: int
    ) -> Optional[Atendimento]:
        """Recursão: base = idx >= len(lista), passo = avança idx."""
        if idx >= len(lista):
            return None
        if lista[idx].id == aid:
            return lista[idx]
        return self._busca_recursiva(lista, aid, idx + 1)

    # ── Histórico ─────────────────────────────────────────────────────────────

    def historico_por_cliente(self, cliente_id: int) -> List[Atendimento]:
        """Retorna histórico de atendimentos de um cliente. O(n)."""
        return [a for a in self._atendimentos if a.cliente_id == cliente_id]

    def atendimentos_em_aberto(self) -> List[Atendimento]:
        return [a for a in self._atendimentos if not a.finalizado]

    def atendimentos_finalizados(
        self,
        data_inicio: Optional[datetime] = None,
        data_fim: Optional[datetime] = None,
    ) -> List[Atendimento]:
        resultado = [a for a in self._atendimentos if a.finalizado]
        if data_inicio:
            resultado = [a for a in resultado if a.inicio >= data_inicio]
        if data_fim:
            resultado = [a for a in resultado if a.inicio <= data_fim]
        return resultado

    # ── Relatórios ────────────────────────────────────────────────────────────

    def tempo_medio_atendimento(
        self,
        data_inicio: Optional[datetime] = None,
        data_fim: Optional[datetime] = None,
    ) -> float:
        """
        Calcula tempo médio em segundos. O(n).
        Usa merge_sort internamente para ordenar duração antes de médias.
        """
        finalizados = self.atendimentos_finalizados(data_inicio, data_fim)
        duracoes = [
            a.duracao_segundos
            for a in finalizados
            if a.duracao_segundos is not None
        ]
        if not duracoes:
            return 0.0
        duracoes_ord = merge_sort(duracoes)  # O(n log n)
        return sum(duracoes_ord) / len(duracoes_ord)

    def top5_clientes_mais_atendidos(self) -> List[Tuple[int, int]]:
        """
        Retorna top 5 (cliente_id, total_atendimentos) em ordem decrescente.
        Usa merge_sort. O(n log n).
        """
        contagem: Dict[int, int] = {}
        for a in self._atendimentos:
            contagem[a.cliente_id] = contagem.get(a.cliente_id, 0) + 1
        pares = list(contagem.items())
        ordenado = merge_sort(pares, chave=lambda x: -x[1])  # decrescente
        return ordenado[:5]

    def exportar_relatorio_csv(self, caminho: str = "") -> str:
        return exportar_csv_atendimentos(self._atendimentos, caminho)

    def exportar_clientes_csv(self, caminho: str = "") -> str:
        return exportar_csv_clientes(self._clientes_vec.para_lista(), caminho)
