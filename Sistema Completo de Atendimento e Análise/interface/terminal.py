"""
Interface de terminal do Sistema de Atendimento.

Camada de apresentação: lida com entrada/saída, chama serviços,
trata erros de forma amigável.
"""
import os
import sys
from datetime import datetime
from typing import Optional

# Adiciona raiz do projeto ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.sistema import SistemaAtendimento

LINHA = "─" * 56
TITULO = "  SISTEMA DE ATENDIMENTO  "


def limpar_tela() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def cabecalho() -> None:
    print(f"\n{'═' * 56}")
    print(f"{'║':1}{TITULO:^54}{'║':1}")
    print(f"{'═' * 56}\n")


def pausar() -> None:
    input("\n  [Enter para continuar...]")


def ler_int(prompt: str, minimo: Optional[int] = None, maximo: Optional[int] = None) -> int:
    while True:
        try:
            val = int(input(f"  {prompt}").strip())
            if minimo is not None and val < minimo:
                print(f"  ✗ Valor mínimo: {minimo}")
                continue
            if maximo is not None and val > maximo:
                print(f"  ✗ Valor máximo: {maximo}")
                continue
            return val
        except ValueError:
            print("  ✗ Digite um número inteiro válido.")


def ler_bool(prompt: str) -> bool:
    while True:
        resp = input(f"  {prompt} (s/n): ").strip().lower()
        if resp in ("s", "sim", "y", "yes", "1"):
            return True
        if resp in ("n", "nao", "não", "no", "0"):
            return False
        print("  ✗ Digite 's' para sim ou 'n' para não.")


def ler_data(prompt: str) -> Optional[datetime]:
    while True:
        val = input(f"  {prompt} (dd/mm/aaaa, Enter para ignorar): ").strip()
        if not val:
            return None
        try:
            return datetime.strptime(val, "%d/%m/%Y")
        except ValueError:
            print("  ✗ Formato inválido. Use dd/mm/aaaa.")


def formatar_segundos(segundos: Optional[float]) -> str:
    if segundos is None:
        return "—"
    m, s = divmod(int(segundos), 60)
    return f"{m}min {s}s"


# ── Menus ─────────────────────────────────────────────────────────────────────

def menu_principal(sistema: SistemaAtendimento) -> None:
    opcoes = {
        "1": ("Clientes", menu_clientes),
        "2": ("Atendentes", menu_atendentes),
        "3": ("Fila e Atendimento", menu_fila),
        "4": ("Histórico", menu_historico),
        "5": ("Relatórios", menu_relatorios),
        "0": ("Sair", None),
    }
    while True:
        limpar_tela()
        cabecalho()

        # Alertas de espera
        alertas = sistema.verificar_alertas_espera()
        if alertas:
            print(f"  ⚠  ALERTA: {len(alertas)} cliente(s) aguardando há mais de 5 minutos!")
            for cid, seg in alertas:
                print(f"     → Cliente #{cid}: {formatar_segundos(seg)} de espera")
            print()

        print(f"  Fila atual: {sistema.tamanho_fila()} cliente(s)\n")
        for k, (label, _) in opcoes.items():
            print(f"  [{k}] {label}")
        print()

        escolha = input("  Opção: ").strip()
        if escolha == "0":
            print("\n  Até logo!\n")
            break
        if escolha in opcoes:
            _, fn = opcoes[escolha]
            if fn:
                fn(sistema)
        else:
            print("  ✗ Opção inválida.")
            pausar()


# ── Clientes ──────────────────────────────────────────────────────────────────

def menu_clientes(sistema: SistemaAtendimento) -> None:
    opcoes = {
        "1": "Cadastrar cliente",
        "2": "Listar clientes",
        "3": "Buscar cliente por ID",
        "4": "Desativar cliente",
        "5": "Remover clientes inativos",
        "0": "Voltar",
    }
    while True:
        limpar_tela()
        print(f"\n  {LINHA}")
        print("  CLIENTES")
        print(f"  {LINHA}\n")
        for k, v in opcoes.items():
            print(f"  [{k}] {v}")
        escolha = input("\n  Opção: ").strip()

        if escolha == "0":
            break
        elif escolha == "1":
            _cadastrar_cliente(sistema)
        elif escolha == "2":
            _listar_clientes(sistema)
        elif escolha == "3":
            _buscar_cliente(sistema)
        elif escolha == "4":
            _desativar_cliente(sistema)
        elif escolha == "5":
            _remover_inativos(sistema)
        else:
            print("  ✗ Opção inválida.")
            pausar()


def _cadastrar_cliente(sistema: SistemaAtendimento) -> None:
    print("\n  — Novo Cliente —")
    nome = input("  Nome: ").strip()
    telefone = input("  Telefone: ").strip()
    prioridade = ler_bool("  Cliente prioritário?")
    try:
        c = sistema.cadastrar_cliente(nome, telefone, prioridade)
        print(f"\n  ✓ Cliente cadastrado: #{c.id} — {c.nome}")
    except ValueError as e:
        print(f"\n  ✗ Erro: {e}")
    pausar()


def _listar_clientes(sistema: SistemaAtendimento) -> None:
    apenas_ativos = ler_bool("  Mostrar apenas ativos?")
    clientes = sistema.listar_clientes(apenas_ativos)
    print(f"\n  {'ID':>4}  {'Nome':<25}  {'Telefone':<15}  {'Tipo':<8}  Status")
    print(f"  {LINHA}")
    for c in clientes:
        tipo = "PRIO" if c.prioridade else "NORM"
        status = "ativo" if c.ativo else "inativo"
        print(f"  {c.id:>4}  {c.nome:<25}  {c.telefone:<15}  {tipo:<8}  {status}")
    print(f"\n  Total: {len(clientes)} cliente(s)")
    pausar()


def _buscar_cliente(sistema: SistemaAtendimento) -> None:
    cid = ler_int("ID do cliente: ", minimo=1)
    c = sistema.buscar_cliente_por_id(cid)
    if c:
        print(f"\n  Encontrado: {c}")
        hist = sistema.historico_por_cliente(cid)
        print(f"  Atendimentos: {len(hist)}")
    else:
        print(f"\n  ✗ Cliente #{cid} não encontrado.")
    pausar()


def _desativar_cliente(sistema: SistemaAtendimento) -> None:
    cid = ler_int("ID do cliente a desativar: ", minimo=1)
    try:
        sistema.desativar_cliente(cid)
        print(f"\n  ✓ Cliente #{cid} desativado.")
    except ValueError as e:
        print(f"\n  ✗ Erro: {e}")
    pausar()


def _remover_inativos(sistema: SistemaAtendimento) -> None:
    removidos = sistema.remover_clientes_inativos()
    if removidos:
        print(f"\n  ✓ {len(removidos)} cliente(s) removido(s):")
        for c in removidos:
            print(f"    → #{c.id} {c.nome}")
    else:
        print("\n  Nenhum cliente inativo para remover.")
    pausar()


# ── Atendentes ────────────────────────────────────────────────────────────────

def menu_atendentes(sistema: SistemaAtendimento) -> None:
    while True:
        limpar_tela()
        print(f"\n  {LINHA}")
        print("  ATENDENTES")
        print(f"  {LINHA}\n")
        print("  [1] Cadastrar atendente")
        print("  [2] Listar atendentes")
        print("  [0] Voltar\n")
        escolha = input("  Opção: ").strip()
        if escolha == "0":
            break
        elif escolha == "1":
            nome = input("  Nome do atendente: ").strip()
            try:
                a = sistema.cadastrar_atendente(nome)
                print(f"\n  ✓ Atendente #{a.id} — {a.nome} cadastrado.")
            except ValueError as e:
                print(f"\n  ✗ Erro: {e}")
            pausar()
        elif escolha == "2":
            atendentes = sistema.listar_atendentes()
            print(f"\n  {'ID':>4}  {'Nome':<25}  Status")
            print(f"  {LINHA}")
            for a in atendentes:
                status = f"Atendendo #{a.cliente_atual_id}" if a.ocupado else "Livre"
                print(f"  {a.id:>4}  {a.nome:<25}  {status}")
            print(f"\n  Total: {len(atendentes)}")
            pausar()


# ── Fila e Atendimento ────────────────────────────────────────────────────────

def menu_fila(sistema: SistemaAtendimento) -> None:
    while True:
        limpar_tela()
        print(f"\n  {LINHA}")
        print("  FILA E ATENDIMENTO")
        print(f"  {LINHA}")
        print(f"  Clientes na fila: {sistema.tamanho_fila()}\n")
        print("  [1] Enfileirar cliente")
        print("  [2] Chamar próximo (atendente)")
        print("  [3] Finalizar atendimento")
        print("  [4] Desfazer última finalização")
        print("  [5] Ver atendimentos em aberto")
        print("  [0] Voltar\n")
        escolha = input("  Opção: ").strip()

        if escolha == "0":
            break
        elif escolha == "1":
            _enfileirar(sistema)
        elif escolha == "2":
            _chamar_proximo(sistema)
        elif escolha == "3":
            _finalizar(sistema)
        elif escolha == "4":
            _desfazer(sistema)
        elif escolha == "5":
            _ver_em_aberto(sistema)
        else:
            print("  ✗ Opção inválida.")
            pausar()


def _enfileirar(sistema: SistemaAtendimento) -> None:
    cid = ler_int("ID do cliente: ", minimo=1)
    try:
        sistema.enfileirar_cliente(cid)
        c = sistema.buscar_cliente_por_id(cid)
        tipo = "PRIORITÁRIO" if c and c.prioridade else "normal"
        print(f"\n  ✓ Cliente #{cid} enfileirado ({tipo}). Fila: {sistema.tamanho_fila()}")
    except ValueError as e:
        print(f"\n  ✗ Erro: {e}")
    pausar()


def _chamar_proximo(sistema: SistemaAtendimento) -> None:
    aid = ler_int("ID do atendente: ", minimo=1)
    try:
        at = sistema.chamar_proximo(aid)
        c = sistema.buscar_cliente_por_id(at.cliente_id)
        nome = c.nome if c else f"#{at.cliente_id}"
        print(f"\n  ✓ Atendimento #{at.id} iniciado.")
        print(f"     Cliente: {nome}  |  Atendente: {aid}")
    except ValueError as e:
        print(f"\n  ✗ Erro: {e}")
    pausar()


def _finalizar(sistema: SistemaAtendimento) -> None:
    atid = ler_int("ID do atendimento: ", minimo=1)
    aid = ler_int("ID do atendente: ", minimo=1)
    try:
        at = sistema.finalizar_atendimento(atid, aid)
        print(f"\n  ✓ Atendimento #{at.id} finalizado.")
        print(f"     Duração: {formatar_segundos(at.duracao_segundos)}")
    except ValueError as e:
        print(f"\n  ✗ Erro: {e}")
    pausar()


def _desfazer(sistema: SistemaAtendimento) -> None:
    try:
        at = sistema.desfazer_ultima_finalizacao()
        print(f"\n  ✓ Undo: Atendimento #{at.id} reaberto.")
    except ValueError as e:
        print(f"\n  ✗ Erro: {e}")
    pausar()


def _ver_em_aberto(sistema: SistemaAtendimento) -> None:
    em_aberto = sistema.atendimentos_em_aberto()
    if not em_aberto:
        print("\n  Nenhum atendimento em aberto.")
    else:
        print(f"\n  {'ID':>4}  {'Cliente':>8}  {'Atendente':>10}  Início")
        print(f"  {LINHA}")
        for a in em_aberto:
            print(
                f"  {a.id:>4}  #{a.cliente_id:>7}  #{a.atendente_id:>9}  "
                f"{a.inicio.strftime('%d/%m %H:%M')}"
            )
    pausar()


# ── Histórico ─────────────────────────────────────────────────────────────────

def menu_historico(sistema: SistemaAtendimento) -> None:
    while True:
        limpar_tela()
        print(f"\n  {LINHA}")
        print("  HISTÓRICO DE ATENDIMENTOS")
        print(f"  {LINHA}\n")
        print("  [1] Histórico por cliente")
        print("  [2] Todos os atendimentos (com filtro de data)")
        print("  [0] Voltar\n")
        escolha = input("  Opção: ").strip()
        if escolha == "0":
            break
        elif escolha == "1":
            cid = ler_int("ID do cliente: ", minimo=1)
            hist = sistema.historico_por_cliente(cid)
            _imprimir_atendimentos(hist)
        elif escolha == "2":
            di = ler_data("Data início")
            df = ler_data("Data fim")
            hist = sistema.atendimentos_finalizados(di, df)
            _imprimir_atendimentos(hist)
        pausar()


def _imprimir_atendimentos(lista) -> None:
    if not lista:
        print("\n  Nenhum atendimento encontrado.")
        return
    print(f"\n  {'ID':>4}  {'Cliente':>8}  {'Atendente':>10}  {'Duração':>10}  Status")
    print(f"  {LINHA}")
    for a in lista:
        status = "finalizado" if a.finalizado else "em aberto"
        print(
            f"  {a.id:>4}  #{a.cliente_id:>7}  #{a.atendente_id:>9}  "
            f"{formatar_segundos(a.duracao_segundos):>10}  {status}"
        )
    print(f"\n  Total: {len(lista)}")


# ── Relatórios ────────────────────────────────────────────────────────────────

def menu_relatorios(sistema: SistemaAtendimento) -> None:
    while True:
        limpar_tela()
        print(f"\n  {LINHA}")
        print("  RELATÓRIOS")
        print(f"  {LINHA}\n")
        print("  [1] Tempo médio de atendimento")
        print("  [2] Top 5 clientes mais atendidos")
        print("  [3] Exportar atendimentos CSV")
        print("  [4] Exportar clientes CSV")
        print("  [0] Voltar\n")
        escolha = input("  Opção: ").strip()
        if escolha == "0":
            break
        elif escolha == "1":
            _relatorio_tempo_medio(sistema)
        elif escolha == "2":
            _top5(sistema)
        elif escolha == "3":
            caminho = sistema.exportar_relatorio_csv()
            print(f"\n  ✓ Exportado: {caminho}")
            pausar()
        elif escolha == "4":
            caminho = sistema.exportar_clientes_csv()
            print(f"\n  ✓ Exportado: {caminho}")
            pausar()
        else:
            print("  ✗ Opção inválida.")
            pausar()


def _relatorio_tempo_medio(sistema: SistemaAtendimento) -> None:
    print("\n  Filtro opcional de data:")
    di = ler_data("  Data início")
    df = ler_data("  Data fim")
    media = sistema.tempo_medio_atendimento(di, df)
    print(f"\n  Tempo médio de atendimento: {formatar_segundos(media)}")
    pausar()


def _top5(sistema: SistemaAtendimento) -> None:
    top = sistema.top5_clientes_mais_atendidos()
    print("\n  Top 5 clientes mais atendidos:\n")
    for pos, (cid, total) in enumerate(top, 1):
        c = sistema.buscar_cliente_por_id(cid)
        nome = c.nome if c else f"#{cid}"
        print(f"  {pos}. {nome:<25} — {total} atendimento(s)")
    pausar()


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    sistema = SistemaAtendimento()
    menu_principal(sistema)


if __name__ == "__main__":
    main()
