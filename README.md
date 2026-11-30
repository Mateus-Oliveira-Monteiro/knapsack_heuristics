# Otimização do Problema da Mochila 0-1 (0-1 Knapsack Problem)
## Meta-Heurísticas Locais e Populacionais

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Testes](https://img.shields.io/badge/testes-unittest-2e9e6b)
![Meta-heurísticas](https://img.shields.io/badge/ILS%20%C2%B7%20Tabu%20%C2%B7%20AG-otimiza%C3%A7%C3%A3o-d9822b)


Projeto acadêmico e experimental desenvolvido para resolver o **Problema da Mochila 0-1** utilizando meta-heurísticas de busca local (**Iterated Local Search - ILS** e **Busca Tabu**) e meta-heurísticas populacionais (**Algoritmo Genético - AG**), avaliando o desempenho em 9 bases canônicas de teste.

---

## 1. Descrição do Problema

O **Problema da Mochila 0-1 (0-1 Knapsack Problem)** é um problema clássico de otimização combinatória NP-difícil. Dado um conjunto de $n$ itens, onde cada item $i$ possui um lucro/valor $p_i > 0$ e um peso $w_i > 0$, e uma mochila com capacidade máxima $C > 0$, o objetivo é selecionar um subconjunto de itens que maximize o lucro total sem exceder a capacidade $C$.

### Formulação Matemática

$$\max \sum_{i=1}^n p_i x_i$$

$$\text{sujeito a:} \quad \sum_{i=1}^n w_i x_i \le C$$

$$x_i \in \{0, 1\}, \quad \forall i \in \{1, \dots, n\}$$

onde $x_i = 1$ indica que o item $i$ foi incluído na mochila, e $x_i = 0$ caso contrário.

---

## 2. Bases de Dados Avaliadas (9 Instâncias)

O benchmark inclui 9 instâncias de teste originadas de duas fontes clássicas da literatura:

| Instância | Fonte | Nº de Itens ($n$) | Capacidade ($C$) | Lucro Ótimo Conhecido ($f^*$) |
| :--- | :--- | :---: | :---: | :---: |
| **P01** | Burkardt | 10 | 165 | 309 |
| **P02** | Burkardt | 5 | 26 | 51 |
| **P03** | Burkardt | 6 | 190 | 150 |
| **P04** | Burkardt | 7 | 50 | 107 |
| **P05** | Burkardt | 8 | 104 | 900 |
| **P06** | Burkardt | 7 | 170 | 1.735 |
| **P07** | Burkardt | 15 | 750 | 1.458 |
| **P08** | Burkardt / Kreher & Stinson | 24 | 6.404.180 | 13.549.094 |
| **knapPI_1_100_1000_1** | Pisinger | 100 | 995 | 9.147 |

*Fontes:*
- **P01 a P08**: [John Burkardt Knapsack 01 Datasets](https://people.sc.fsu.edu/~jburkardt/datasets/knapsack_01/knapsack_01.html)
- **knapPI_1_100_1000_1**: [David Pisinger Knapsack Benchmark / GitHub](https://github.com/dnlfm/knapsack-01-instances/blob/main/pisinger_instances_01_KP/large_scale/knapPI_1_100_1000_1)

---

## 3. Estrutura do Código e Arquitetura

O projeto foi estruturado de forma modular e em Python puro (sem dependências externas obrigatórias):

```
knapsack_heuristics/
├── run.py                             # Script CLI principal de execução
├── README.md                          # Guia de instalação, uso e documentação técnica
├── relatorio_comparativo.md           # Relatório comparativo formal com análise detalhada
├── data/                              # Instâncias nos formatos JSON e TXT original
│   ├── p01.json ... p08.json
│   └── knapPI_1_100_1000_1.json (e .txt)
├── src/
│   ├── __init__.py
│   ├── instance.py                    # Modelo de dados e leitor de instâncias
│   ├── benchmark.py                   # Motor de experimentos estatísticos (30 repetições)
│   ├── exporter.py                    # Gerador de CSV, JSON e Relatório HTML Interativo
│   └── heuristics/
│       ├── __init__.py
│       ├── base.py                    # Classes abstratas e container de resultados
│       ├── operators.py               # Operadores de reparo guloso, densidade e vizinhança
│       ├── ils.py                     # Implementação do Iterated Local Search (ILS)
│       ├── genetic_algorithm.py       # Implementação do Algoritmo Genético (AG)
│       ├── tabu_search.py             # Implementação da Busca Tabu (TS)
│       └── exact.py                   # Solucionadores exatos (Programação Dinâmica / BnB)
├── tests/
│   └── test_knapsack.py               # Testes unitários automatizados
└── results/
    ├── resultados_mochila.csv          # Planilha com o resumo estatístico para Excel
    ├── resultados_detalhados.csv       # Planilha com todas as 30 execuções individuais
    ├── resultados_mochila.html         # Painel HTML com curvas de convergência em SVG
    ├── resultados_completos.json       # Dados consolidados em JSON
    └── curvas_convergencia.json        # Curvas de convergência passo a passo
```

---

## 4. Funcionamento dos Algoritmos

### A. Iterated Local Search (ILS) - Meta-Heurística Local
O **ILS** combina a eficiência da busca local com mecanismos estocásticos de perturbação para escapar de ótimos locais:
1. **Solução Inicial**: Construção por heurística gulosa de densidade de valor ($p_i / w_i$).
2. **Busca Local**:
   - Vizinhança de 1-flip (inversão de bits $0 \leftrightarrow 1$).
   - Vizinhança de 2-flip swap (troca de 1 item dentro da mochila por 1 item fora) com reparo e preenchimento guloso.
3. **Perturbação Adaptativa**: Inversão estocástica de $k$ variáveis ($k \ge 2$) e reparo de factibilidade. Se o algoritmo detectar estagnação, o valor de $k$ aumenta adaptativamente.
4. **Critério de Aceitação**: Aceita soluções perturbadas que resultem em lucro estritamente maior ou igual à solução de referência.

### B. Algoritmo Genético (AG) - Meta-Heurística Populacional
O **AG** simula a evolução biológica de uma população de soluções:
1. **Representação Cromossômica**: Vetor binário $x \in \{0, 1\}^n$.
2. **População Inicial**: População mista com semente gulosa e indivíduos aleatórios reparados.
3. **Avaliação e Reparo**: Operador de reparo guloso que remove itens de menor densidade se a capacidade for violada e adiciona itens de maior densidade se houver folga.
4. **Seleção**: Seleção por Torneio ($k=3$).
5. **Recombinação (Crossover)**: Crossover de 2 pontos (*Two-Point Crossover*) com probabilidade $p_c = 0.9$.
6. **Mutação**: Mutação bit-flip com probabilidade $p_m = 1/n$ por gene.
7. **Elitismo**: Preservação dos 2 melhores indivíduos para a próxima geração.

### C. Busca Tabu (TS) - Meta-Heurística Local Complementar
1. **Movimentos**: Inversão de 1 bit (1-flip).
2. **Lista Tabu**: Impede a reversão da decisão por um período de permanência (*tenure*).
3. **Critério de Aspiração**: Permite movimentos tabu se eles superarem o melhor lucro global já conhecido.

---

## 5. Como Rodar o Código

### Pré-requisitos
- Python 3.8 ou superior (utiliza apenas a biblioteca padrão `math`, `time`, `random`, `json`, `csv`, `dataclasses`, `argparse`).

### 1. Executar Benchmark Completo (30 repetições nas 9 instâncias)
Para rodar todos os experimentos estatísticos e gerar as planilhas e relatórios:
```bash
python3 run.py --all --runs 30
```

### 2. Executar uma Instância Específica
Para testar uma instância individual com todas as heurísticas:
```bash
python3 run.py --instance p01
python3 run.py --instance p08
python3 run.py --instance knapPI_1_100_1000_1
```

Para escolher a heurística desejada (`ils`, `ga`, `tabu` ou `exact`):
```bash
python3 run.py --instance knapPI_1_100_1000_1 --heuristic ils
python3 run.py --instance knapPI_1_100_1000_1 --heuristic ga
python3 run.py --instance knapPI_1_100_1000_1 --heuristic exact
```

### 3. Personalizar Parâmetros pela Linha de Comando
```bash
# Executar ILS com 200 iterações e AG com população 100 e 150 gerações
python3 run.py --all --runs 30 --ils-iters 200 --ga-pop 100 --ga-gens 150
```

### 4. Executar Testes Unitários
Para validar os operadores, factibilidade e solucionadores exatos:
```bash
python3 tests/test_knapsack.py
```

---

## 6. Resultados e Planilhas Geradas

Ao término da execução, os seguintes arquivos são criados na pasta `results/`:
- **`resultados_mochila.csv`**: Planilha formatada com delimitador `;` pronta para abrir no Excel, Google Sheets ou LibreOffice Calc contendo: Instância, N, Capacidade, Ótimo, Algoritmo, Nº Execuções, Melhor Lucro, Lucro Médio, Desvio Padrão, GAP%, Tempo Médio (ms), Iterações e Parâmetros.
- **`resultados_detalhados.csv`**: Registro individual de cada uma das 30 repetições para cada instância e algoritmo (lucro, peso, tempo, seed).
- **`resultados_mochila.html`**: Dashboard interativo e independente com gráficos SVG de convergência por instância e tabelas com destaques visuais.
- **`curvas_convergencia.json`**: Histórico detalhado de fitness geração a geração / iteração a iteração.

### Resultados em gráficos

Gráficos gerados a partir de `results/resultados_mochila.csv` e `results/curvas_convergencia.json` (30 execuções por instância e algoritmo):

![GAP médio e tempo por instância](docs/gap_e_tempo.png)

- **ILS** e o **Algoritmo Genético** chegam ao ótimo conhecido em praticamente todas as instâncias. Só a `p08` fica com GAP médio de 0,16% (ILS) e 0,31% (AG).
- A **Busca Tabu** é a mais rápida (milissegundos), mas fica presa perto da solução gulosa inicial, com GAP de até 14,8% na `p06`.

![Convergência média na instância com 100 itens](docs/convergencia_knapPI.png)

Na maior instância (n = 100), o AG converge mais rápido nas primeiras gerações. O ILS melhora de forma gradual por perturbação e busca local, e os dois atingem o ótimo (9147) no fim da busca.

### Pipeline do experimento

```mermaid
flowchart LR
    D[(data/<br/>9 instâncias)] --> I[instance.py<br/>leitura e ótimo conhecido]
    I --> B[benchmark.py<br/>30 seeds × 3 algoritmos]
    B --> ILS[ILS] & TS[Busca Tabu] & AG[Alg. Genético]
    ILS & TS & AG --> E[exporter.py]
    E --> C1[resultados_mochila.csv]
    E --> C2[resultados_detalhados.csv]
    E --> H[resultados_mochila.html]
    E --> J[curvas_convergencia.json]
```

Consulte o arquivo [`relatorio_comparativo.md`](./relatorio_comparativo.md) para o relatório acadêmico completo com a análise comparativa de qualidade, tempo de execução e convergência.
