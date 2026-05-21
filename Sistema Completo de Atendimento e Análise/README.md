# Projeto 2 — Sistema Completo de Atendimento e Análise

Sistema de gerenciamento de atendimentos para clínica ou central de atendimento, com fila comum, fila de prioridade, histórico, relatórios e análise de desempenho.

---

## Objetivos

- Gerenciar clientes e atendentes
- Controlar filas com prioridade
- Registrar histórico de atendimentos
- Emitir relatórios e exportar CSV
- Demonstrar o uso prático de estruturas de dados e algoritmos clássicos

---

## Requisitos

- Python 3.9+
- Sem dependências externas (`requirements.txt` intencionalmente vazio)

---

## Como executar

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd projeto2

# 2. (Opcional) Popular com dados de exemplo
python dados_exemplo.py

# 3. Iniciar o sistema
python main.py

# 4. Rodar os testes
python -m unittest tests/test_sistema.py -v
# ou, com pytest instalado:
python -m pytest tests/ -v
```

---

## Estrutura de pastas

```
projeto2/
├── main.py                  # Ponto de entrada
├── dados_exemplo.py         # Gerador de dados de exemplo
├── requirements.txt
├── data/
│   ├── persistencia.py      # Leitura/escrita JSON e CSV
│   ├── clientes.json        # Gerado em runtime
│   ├── atendentes.json
│   ├── atendimentos.json
│   └── sistema.log
├── models/
│   ├── cliente.py
│   ├── atendente.py
│   └── atendimento.py
├── services/
│   └── sistema.py           # Regras de negócio
├── utils/
│   ├── estruturas.py        # Lista encadeada, pilha, fila, fila de prioridade, vetor ordenado
│   ├── ordenacao.py         # Insertion sort, merge sort, quick sort
│   └── logger.py
├── interface/
│   └── terminal.py          # Interface de terminal (TUI)
└── tests/
    └── test_sistema.py
```

---

## Estruturas de dados e complexidade (Big-O)

| Estrutura | Uso no sistema | Inserção | Busca | Remoção |
|-----------|----------------|----------|-------|---------|
| `VetorOrdenado` | Busca rápida de clientes por ID | O(n) shift | **O(log n)** busca binária | O(n) |
| `ListaEncadeada` | Gerenciamento de clientes ativos | O(1) início / O(n) fim | O(n) | O(n) |
| `Pilha` | Desfazer última finalização | **O(1)** | — | **O(1)** |
| `Fila` | Base para atendimentos FIFO | **O(1)** | — | **O(1)** |
| `FilaPrioridade` | Atendimentos com prioridade (heapq) | **O(log n)** | — | **O(log n)** |

### Algoritmos de ordenação

| Algoritmo | Melhor | Médio | Pior | Estável | Uso |
|-----------|--------|-------|------|---------|-----|
| Insertion Sort | O(n) | O(n²) | O(n²) | ✓ | Listas pequenas/quase ordenadas |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | ✓ | **Relatórios e rankings** |
| Quick Sort | O(n log n) | O(n log n) | O(n²) | ✗ | Uso geral |

Merge Sort foi escolhido como padrão em relatórios por garantir O(n log n) no pior caso e ser estável.

### Recursão

`SistemaAtendimento._busca_recursiva` percorre a lista de atendimentos recursivamente para localizar um atendimento por ID (usado no desfazer).

---

## Regras de negócio

- Clientes prioritários (idosos, grávidas etc.) sempre saem na frente, mas respeitam FIFO entre si
- Atendente só atende um cliente por vez
- Não é possível finalizar atendimento sem cliente em fila
- Não é possível desativar/remover cliente com atendimento em aberto
- Alerta automático para clientes aguardando mais de 5 minutos

---

## Funcionalidades implementadas

### Obrigatórias
- [x] Cadastro de clientes (id, nome, telefone, prioridade)
- [x] Cadastro de atendentes
- [x] Abertura de atendimento (cliente entra em fila)
- [x] Fila comum e fila de prioridade (FilaPrioridade unificada)
- [x] Chamada do próximo considerando prioridade
- [x] Finalização com registro (data, duração, atendente)
- [x] Histórico de atendimentos por cliente
- [x] Desfazer última finalização (Pilha)
- [x] Remover clientes inativos (ListaEncadeada)
- [x] Relatório de tempo médio de atendimento
- [x] Exportar relatórios em CSV
- [x] Busca rápida por ID (VetorOrdenado + busca binária)

### Extras
- [x] Filtro por data nos relatórios
- [x] Top 5 clientes mais atendidos
- [x] Alertas para tempo de espera alto (> 5 min)

---

## Separação de camadas

| Camada | Pasta | Responsabilidade |
|--------|-------|-----------------|
| Dados | `models/` | Entidades puras (Cliente, Atendente, Atendimento) |
| Persistência | `data/` | Leitura e escrita em JSON/CSV |
| Regras | `services/` | Lógica de negócio, orquestração das estruturas |
| Interface | `interface/` | Entrada/saída via terminal, tratamento de erros de input |
| Infraestrutura | `utils/` | Estruturas de dados, algoritmos, log |

---

## Testes

Cobertura dos testes unitários (`tests/test_sistema.py`):
- Pilha: push/pop, exceção em vazia
- Fila: FIFO, exceção em vazia
- FilaPrioridade: prioritário sai primeiro, FIFO em empate
- VetorOrdenado: inserção ordenada, busca binária, remoção
- ListaEncadeada: inserção, remoção por critério, busca
- Insertion/Merge/Quick sort: corretude, lista vazia, chave customizada
- Sistema (integração): cadastro, busca binária, fluxo completo, undo, prioridade, remoção inativos, top5

---

## Autor

Júlia de Souza Silva - 231389
Lucas Libanio Gomes da Silva - 058761
Gabriel Celestino dos Santos - 077903
Kauâ Henrique Bispo Soares - 232103

Projeto 2 — Disciplina de Estruturas de Dados
