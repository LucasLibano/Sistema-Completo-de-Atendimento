"""
Script para popular o sistema com dados de exemplo.
Execute: python dados_exemplo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from services.sistema import SistemaAtendimento


def popular() -> None:
    s = SistemaAtendimento()

    print("Criando clientes...")
    clientes_info = [
        ("Maria Silva", "11 91234-5678", False),
        ("João Oliveira", "11 92345-6789", False),
        ("Ana Costa", "11 93456-7890", True),   # prioritária
        ("Carlos Souza", "11 94567-8901", False),
        ("Lúcia Pereira", "11 95678-9012", True),  # prioritária
        ("Pedro Alves", "11 96789-0123", False),
        ("Fernanda Lima", "11 97890-1234", False),
        ("Roberto Santos", "11 98901-2345", False),
    ]
    clientes = []
    for nome, tel, prio in clientes_info:
        if not s.buscar_cliente_por_id(len(clientes) + 1):
            c = s.cadastrar_cliente(nome, tel, prio)
            clientes.append(c)
            print(f"  ✓ {c}")

    print("\nCriando atendentes...")
    atendentes_nomes = ["Bruno Carvalho", "Patrícia Nunes"]
    atendentes = []
    for nome in atendentes_nomes:
        a = s.cadastrar_atendente(nome)
        atendentes.append(a)
        print(f"  ✓ {a}")

    print("\nSimulando atendimentos...")
    # Enfileira e atende alguns clientes
    for c in clientes[:4]:
        s.enfileirar_cliente(c.id)

    a1 = atendentes[0]
    a2 = atendentes[1]

    at1 = s.chamar_proximo(a1.id)
    at2 = s.chamar_proximo(a2.id)
    s.finalizar_atendimento(at1.id, a1.id)
    s.finalizar_atendimento(at2.id, a2.id)

    at3 = s.chamar_proximo(a1.id)
    at4 = s.chamar_proximo(a2.id)
    s.finalizar_atendimento(at3.id, a1.id)
    s.finalizar_atendimento(at4.id, a2.id)

    print("\nDados de exemplo criados com sucesso!")
    print(f"  Clientes: {len(s.listar_clientes())}")
    print(f"  Atendentes: {len(s.listar_atendentes())}")
    media = s.tempo_medio_atendimento()
    print(f"  Tempo médio de atendimento: {media:.1f}s")


if __name__ == "__main__":
    popular()
