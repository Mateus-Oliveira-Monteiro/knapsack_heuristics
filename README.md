# 0-1 Knapsack Problem Optimization
## Local and Population-Based Metaheuristics

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-unittest-2e9e6b)
![Metaheuristics](https://img.shields.io/badge/ILS%20%C2%B7%20Tabu%20%C2%B7%20GA-optimization-d9822b)


An academic, experimental project that solves the **0-1 Knapsack Problem** with local search metaheuristics (**Iterated Local Search — ILS** and **Tabu Search**) and a population-based metaheuristic (**Genetic Algorithm — GA**), evaluating performance on 9 canonical test instances.

---

## 1. Problem description

The **0-1 Knapsack Problem** is a classic NP-hard combinatorial optimization problem. Given a set of $n$ items, where each item $i$ has a profit/value $p_i > 0$ and a weight $w_i > 0$, and a knapsack with maximum capacity $C > 0$, the goal is to select a subset of items that maximizes total profit without exceeding the capacity $C$.

### Mathematical formulation

$$\max \sum_{i=1}^n p_i x_i$$

$$\text{subject to:} \quad \sum_{i=1}^n w_i x_i \le C$$

$$x_i \in \{0, 1\}, \quad \forall i \in \{1, \dots, n\}$$

where $x_i = 1$ means item $i$ is in the knapsack, and $x_i = 0$ otherwise.

---

## 2. Datasets evaluated (9 instances)

The benchmark includes 9 test instances from two classic sources in the literature:

| Instance | Source | Items ($n$) | Capacity ($C$) | Known optimal profit ($f^*$) |
| :--- | :--- | :---: | :---: | :---: |
| **P01** | Burkardt | 10 | 165 | 309 |
| **P02** | Burkardt | 5 | 26 | 51 |
| **P03** | Burkardt | 6 | 190 | 150 |
| **P04** | Burkardt | 7 | 50 | 107 |
| **P05** | Burkardt | 8 | 104 | 900 |
| **P06** | Burkardt | 7 | 170 | 1,735 |
| **P07** | Burkardt | 15 | 750 | 1,458 |
| **P08** | Burkardt / Kreher & Stinson | 24 | 6,404,180 | 13,549,094 |
| **knapPI_1_100_1000_1** | Pisinger | 100 | 995 | 9,147 |

*Sources:*
- **P01 to P08**: [John Burkardt Knapsack 01 Datasets](https://people.sc.fsu.edu/~jburkardt/datasets/knapsack_01/knapsack_01.html)
- **knapPI_1_100_1000_1**: [David Pisinger Knapsack Benchmark / GitHub](https://github.com/dnlfm/knapsack-01-instances/blob/main/pisinger_instances_01_KP/large_scale/knapPI_1_100_1000_1)

---

## 3. Code structure and architecture

The project is modular and written in pure Python (no mandatory external dependencies):

```
knapsack_heuristics/
├── run.py                             # Main CLI script
├── README.md                          # Installation, usage and technical documentation
├── relatorio_comparativo.md           # Formal comparative report with detailed analysis
├── data/                              # Instances in JSON and original TXT formats
│   ├── p01.json ... p08.json
│   └── knapPI_1_100_1000_1.json (and .txt)
├── src/
│   ├── __init__.py
│   ├── instance.py                    # Data model and instance reader
│   ├── benchmark.py                   # Statistical experiment engine (30 repetitions)
│   ├── exporter.py                    # CSV, JSON and interactive HTML report generator
│   └── heuristics/
│       ├── __init__.py
│       ├── base.py                    # Abstract classes and result container
│       ├── operators.py               # Greedy repair, density and neighborhood operators
│       ├── ils.py                     # Iterated Local Search (ILS) implementation
│       ├── genetic_algorithm.py       # Genetic Algorithm (GA) implementation
│       ├── tabu_search.py             # Tabu Search (TS) implementation
│       └── exact.py                   # Exact solvers (Dynamic Programming / BnB)
├── tests/
│   └── test_knapsack.py               # Automated unit tests
└── results/
    ├── resultados_mochila.csv          # Statistical summary spreadsheet for Excel
    ├── resultados_detalhados.csv       # Spreadsheet with all 30 individual runs
    ├── resultados_mochila.html         # HTML dashboard with SVG convergence curves
    ├── resultados_completos.json       # Consolidated data in JSON
    └── curvas_convergencia.json        # Step-by-step convergence curves
```

---

## 4. How the algorithms work

### A. Iterated Local Search (ILS) — local metaheuristic
**ILS** combines efficient local search with stochastic perturbation to escape local optima:
1. **Initial solution**: built by a greedy value-density heuristic ($p_i / w_i$).
2. **Local search**:
   - 1-flip neighborhood (flipping bits $0 \leftrightarrow 1$).
   - 2-flip swap neighborhood (swapping 1 item inside the knapsack for 1 outside) with repair and greedy filling.
3. **Adaptive perturbation**: stochastic flip of $k$ variables ($k \ge 2$) plus feasibility repair. If the algorithm detects stagnation, $k$ increases adaptively.
4. **Acceptance criterion**: accepts perturbed solutions whose profit is greater than or equal to the reference solution.

### B. Genetic Algorithm (GA) — population-based metaheuristic
The **GA** simulates the biological evolution of a population of solutions:
1. **Chromosome representation**: binary vector $x \in \{0, 1\}^n$.
2. **Initial population**: mixed population with a greedy seed and repaired random individuals.
3. **Evaluation and repair**: a greedy repair operator removes the lowest-density items if capacity is violated and adds the highest-density items if there is slack.
4. **Selection**: tournament selection ($k=3$).
5. **Crossover**: two-point crossover with probability $p_c = 0.9$.
6. **Mutation**: bit-flip mutation with probability $p_m = 1/n$ per gene.
7. **Elitism**: the 2 best individuals are kept for the next generation.

### C. Tabu Search (TS) — complementary local metaheuristic
1. **Moves**: 1-bit flip (1-flip).
2. **Tabu list**: prevents reversing a decision for a period (*tenure*).
3. **Aspiration criterion**: allows tabu moves if they beat the best global profit found so far.

---

## 5. How to run the code

### Prerequisites
- Python 3.8 or later (uses only the standard library: `math`, `time`, `random`, `json`, `csv`, `dataclasses`, `argparse`).

### 1. Full benchmark (30 repetitions on the 9 instances)
To run all statistical experiments and generate the spreadsheets and reports:
```bash
python3 run.py --all --runs 30
```

### 2. A specific instance
To test a single instance with all heuristics:
```bash
python3 run.py --instance p01
python3 run.py --instance p08
python3 run.py --instance knapPI_1_100_1000_1
```

To choose a heuristic (`ils`, `ga`, `tabu` or `exact`):
```bash
python3 run.py --instance knapPI_1_100_1000_1 --heuristic ils
python3 run.py --instance knapPI_1_100_1000_1 --heuristic ga
python3 run.py --instance knapPI_1_100_1000_1 --heuristic exact
```

### 3. Custom parameters from the command line
```bash
# Run ILS with 200 iterations and GA with population 100 and 150 generations
python3 run.py --all --runs 30 --ils-iters 200 --ga-pop 100 --ga-gens 150
```

### 4. Unit tests
To validate the operators, feasibility and exact solvers:
```bash
python3 tests/test_knapsack.py
```

---

## 6. Results and generated spreadsheets

When the run finishes, the following files are created in `results/`:
- **`resultados_mochila.csv`**: spreadsheet with a `;` delimiter, ready for Excel, Google Sheets or LibreOffice Calc, with: instance, N, capacity, optimum, algorithm, number of runs, best profit, mean profit, standard deviation, GAP%, mean time (ms), iterations and parameters.
- **`resultados_detalhados.csv`**: individual record of each of the 30 repetitions per instance and algorithm (profit, weight, time, seed).
- **`resultados_mochila.html`**: standalone interactive dashboard with SVG convergence charts per instance and highlighted tables.
- **`curvas_convergencia.json`**: detailed fitness history, generation by generation / iteration by iteration.

### Results in charts

Charts generated from `results/resultados_mochila.csv` and `results/curvas_convergencia.json` (30 runs per instance and algorithm):

![Mean GAP and time per instance](docs/gap_e_tempo.png)

- **ILS** and the **Genetic Algorithm** reach the known optimum on practically every instance. Only `p08` stays at a mean GAP of 0.16% (ILS) and 0.31% (GA).
- **Tabu Search** is the fastest (milliseconds), but it gets stuck near the initial greedy solution, with a GAP of up to 14.8% on `p06`.

![Mean convergence on the 100-item instance](docs/convergencia_knapPI.png)

On the largest instance (n = 100), the GA converges faster in the first generations. ILS improves gradually through perturbation and local search, and both reach the optimum (9147) by the end of the search.

### Experiment pipeline

```mermaid
flowchart LR
    D[(data/<br/>9 instances)] --> I[instance.py<br/>reading and known optimum]
    I --> B[benchmark.py<br/>30 seeds × 3 algorithms]
    B --> ILS[ILS] & TS[Tabu Search] & AG[Genetic Alg.]
    ILS & TS & AG --> E[exporter.py]
    E --> C1[resultados_mochila.csv]
    E --> C2[resultados_detalhados.csv]
    E --> H[resultados_mochila.html]
    E --> J[curvas_convergencia.json]
```

See [`relatorio_comparativo.md`](./relatorio_comparativo.md) for the full academic report (in Portuguese) with the comparative analysis of quality, execution time and convergence.
