# Relatório Comparativo Experimental: Problema da Mochila 0-1
## Avaliação de Desempenho entre Heurísticas Locais e Populacionais

**Autores:** Trabalho Experimental de Meta-Heurísticas de Otimização  
**Problema:** Problema da Mochila 0-1 (*0-1 Knapsack Problem*)  
**Bases de Teste:** 9 Instâncias (P01 a P08 - John Burkardt; `knapPI_1_100_1000_1` - David Pisinger)  
**Execuções Independentes:** 30 repetições por instância por algoritmo com sementes pseudo-aleatórias distintas ($seed \in [1, 30]$).

---

## 1. Introdução e Formulação do Problema

O **Problema da Mochila 0-1** é um dos problemas fundamentais de otimização combinatória, pertencente à classe **NP-difícil**. Consiste em selecionar um subconjunto de $n$ itens disponíveis, cada um associado a um lucro $p_i > 0$ e a um peso $w_i > 0$, de modo a maximizar o benefício total obtido sem ultrapassar a capacidade volumétrica ou de peso $C$ de uma mochila.

### Modelo Matemático
$$\max f(x) = \sum_{i=1}^n p_i x_i$$
$$\text{sujeito a:} \quad \sum_{i=1}^n w_i x_i \le C, \quad x_i \in \{0, 1\}, \; \forall i \in \{1, \dots, n\}$$

---

## 2. Instâncias Avaliadas

As 9 instâncias avaliadas cobrem diferentes graus de dimensionalidade ($n \in [5, 100]$) e magnitudes de capacidade ($C \in [26, 6.404.180]$):

1. **P01**: $n = 10$, $C = 165$, Lucro Ótimo = $309$ (Burkardt)
2. **P02**: $n = 5$, $C = 26$, Lucro Ótimo = $51$ (Burkardt)
3. **P03**: $n = 6$, $C = 190$, Lucro Ótimo = $150$ (Burkardt)
4. **P04**: $n = 7$, $C = 50$, Lucro Ótimo = $107$ (Burkardt)
5. **P05**: $n = 8$, $C = 104$, Lucro Ótimo = $900$ (Burkardt)
6. **P06**: $n = 7$, $C = 170$, Lucro Ótimo = $1.735$ (Burkardt)
7. **P07**: $n = 15$, $C = 750$, Lucro Ótimo = $1.458$ (Burkardt)
8. **P08**: $n = 24$, $C = 6.404.180$, Lucro Ótimo = $13.549.094$ (Burkardt / Kreher & Stinson)
9. **knapPI_1_100_1000_1**: $n = 100$, $C = 995$, Lucro Ótimo = $9.147$ (David Pisinger)

---

## 3. Descrição das Meta-Heurísticas e Parâmetros

### 3.1. Meta-Heurística Local: Iterated Local Search (ILS)
O **ILS** é uma meta-heurística baseada em trajetória que opera iterativamente aplicando busca local sobre soluções candidatas geradas por perturbações controladas da melhor solução local previamente encontrada.
- **Solução Inicial**: Heurística construtiva gulosa baseada na razão densidade de valor ($p_i / w_i$).
- **Busca Local**: Exploração sistemática da vizinhança 1-flip (inversão de cada variável de decisão) combinada com exploração 2-flip (*swap* de itens dentro/fora da mochila) e reparo guloso de factibilidade.
- **Perturbação**: Inversão estocástica de $k$ bits ($k=3$, adaptável em caso de estagnação prolongada).
- **Critério de Aceitação**: Aceitação de melhoria ou equivalência ($f(s') \ge f(s)$).
- **Parâmetros Configurados**:
  - Número máximo de iterações: $100$
  - Força da perturbação base ($k$): $3$
  - Tipo de busca local: *Best-Improvement* com reparo

### 3.2. Meta-Heurística Populacional: Algoritmo Genético (AG)
O **Algoritmo Genético** mantém um conjunto diversificado de soluções (indivíduos) que evoluem através de seleção artificial, cruzamento genético e mutação.
- **Representação**: Cromossomos binários de comprimento $n$.
- **Inicialização**: População mista contendo 1 indivíduo construído pela heurística gulosa de densidade + indivíduos gerados aleatoriamente e reparados.
- **Tratamento de Restrições**: Operador de reparo e completamento guloso (*Greedy Repair & Completion*), garantindo que todos os indivíduos sejam estritamente factíveis e aproveitem ao máximo a capacidade disponível.
- **Seleção**: Seleção por Torneio com tamanho $k=3$.
- **Cruzamento (*Crossover*)**: Cruzamento de Dois Pontos (*Two-Point Crossover*) com probabilidade $p_c = 0.90$.
- **Mutação**: Mutação bit-flip independente por gene com taxa $p_m = 1/n$.
- **Elitismo**: Preservação estrita dos $2$ indivíduos com maior aptidão para a próxima geração.
- **Parâmetros Configurados**:
  - Tamanho da população ($N_{pop}$): $50$
  - Número de gerações ($G$): $100$
  - Taxa de cruzamento ($p_c$): $0.90$
  - Taxa de mutação ($p_m$): $1/n$
  - Tamanho do torneio ($k$): $3$
  - Elitismo ($E$): $2$

### 3.3. Meta-Heurística Local Adicional: Busca Tabu (TS)
- **Vizinhança**: Movimentos 1-flip.
- **Memória de Curto Prazo (Lista Tabu)**: Duração do *tenure* fixada em $\max(3, n/4)$ iterações.
- **Critério de Aspiração**: Sobrescreve o estado tabu se o movimento produzir um lucro estritamente superior ao melhor lucro global conhecido.
- **Iterações**: $100$.

---

## 4. Tabela Geral de Resultados Experimentais

A tabela a seguir consolida as métricas calculadas sobre **30 execuções independentes** com sementes pseudo-aleatórias distintas ($seed = 1 \dots 30$).

| Instância | Itens ($n$) | Capacidade ($C$) | Ótimo Conhecido ($f^*$) | Algoritmo | Melhor Lucro ($f_{\max}$) | Lucro Médio ($\mu \pm \sigma$) | GAP Melhor (%) | GAP Médio (%) | Tempo Médio (ms) | Total Iterações / Gerações | Iteração Média da Melhor Solução |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **P01** | 10 | 165 | 309 | **ILS** | **309** | 309.00 ± 0.00 | **0.00%** | **0.00%** | 8.93 | 100 | 0.0 |
| | | | | **GA** | **309** | 309.00 ± 0.00 | **0.00%** | **0.00%** | 22.97 | 100 | 0.0 |
| | | | | **TabuSearch** | **309** | 309.00 ± 0.00 | **0.00%** | **0.00%** | 1.93 | 100 | 0.0 |
| **P02** | 5 | 26 | 51 | **ILS** | **51** | 51.00 ± 0.00 | **0.00%** | **0.00%** | 2.77 | 100 | 0.0 |
| | | | | **GA** | **51** | 51.00 ± 0.00 | **0.00%** | **0.00%** | 19.32 | 100 | 0.0 |
| | | | | **TabuSearch** | 47 | 47.00 ± 0.00 | 7.84% | 7.84% | 0.67 | 100 | 0.0 |
| **P03** | 6 | 190 | 150 | **ILS** | **150** | 150.00 ± 0.00 | **0.00%** | **0.00%** | 5.04 | 100 | 0.0 |
| | | | | **GA** | **150** | 150.00 ± 0.00 | **0.00%** | **0.00%** | 20.32 | 100 | 0.0 |
| | | | | **TabuSearch** | 146 | 146.00 ± 0.00 | 2.67% | 2.67% | 0.91 | 100 | 0.0 |
| **P04** | 7 | 50 | 107 | **ILS** | **107** | 107.00 ± 0.00 | **0.00%** | **0.00%** | 7.03 | 100 | 0.0 |
| | | | | **GA** | **107** | 107.00 ± 0.00 | **0.00%** | **0.00%** | 21.32 | 100 | 0.0 |
| | | | | **TabuSearch** | 102 | 102.00 ± 0.00 | 4.67% | 4.67% | 1.18 | 100 | 0.0 |
| **P05** | 8 | 104 | 900 | **ILS** | **900** | 900.00 ± 0.00 | **0.00%** | **0.00%** | 9.94 | 100 | 0.0 |
| | | | | **GA** | **900** | 900.00 ± 0.00 | **0.00%** | **0.00%** | 22.86 | 100 | 0.0 |
| | | | | **TabuSearch** | 858 | 858.00 ± 0.00 | 4.67% | 4.67% | 1.51 | 100 | 0.0 |
| **P06** | 7 | 170 | 1.735 | **ILS** | **1.735** | 1.735.00 ± 0.00 | **0.00%** | **0.00%** | 7.36 | 100 | 0.0 |
| | | | | **GA** | **1.735** | 1.735.00 ± 0.00 | **0.00%** | **0.00%** | 21.31 | 100 | 0.5 |
| | | | | **TabuSearch** | 1.478 | 1.478.00 ± 0.00 | 14.81% | 14.81% | 1.13 | 100 | 0.0 |
| **P07** | 15 | 750 | 1.458 | **ILS** | **1.458** | 1.458.00 ± 0.00 | **0.00%** | **0.00%** | 34.60 | 100 | 0.0 |
| | | | | **GA** | **1.458** | 1.458.00 ± 0.00 | **0.00%** | **0.00%** | 28.62 | 100 | 0.4 |
| | | | | **TabuSearch** | 1.441 | 1.441.00 ± 0.00 | 1.17% | 1.17% | 4.06 | 100 | 0.0 |
| **P08** | 24 | 6.404.180 | 13.549.094 | **ILS** | **13.549.094** | 13.527.885.40 ± 19.651.80 | **0.00%** | **0.16%** | 69.25 | 100 | 48.0 |
| | | | | **GA** | **13.549.094** | 13.507.156.83 ± 17.257.70 | **0.00%** | **0.31%** | 37.13 | 100 | 19.8 |
| | | | | **TabuSearch** | 13.415.886 | 13.415.886.00 ± 0.00 | 0.98% | 0.98% | 9.34 | 100 | 0.0 |
| **knapPI** | 100 | 995 | 9.147 | **ILS** | **9.147** | 9.147.00 ± 0.00 | **0.00%** | **0.00%** | 213.18 | 100 | 21.8 |
| | | | | **GA** | **9.147** | 9.147.00 ± 0.00 | **0.00%** | **0.00%** | 90.00 | 100 | 5.6 |
| | | | | **TabuSearch** | 8.817 | 8.817.00 ± 0.00 | 3.61% | 3.61% | 112.75 | 100 | 0.0 |

---

## 5. Análise Comparativa Detalhada

### 5.1. Qualidade da Solução (Acurácia e GAP em relação ao Ótimo)
1. **Taxa de Sucesso no Ótimo Global ($f_{\max}$)**:
   - O **Iterated Local Search (ILS)** obteve **100% de sucesso** encontrando o valor ótimo exato ($GAP = 0.00\%$) em todas as 9 instâncias avaliadas.
   - O **Algoritmo Genético (AG)** também obteve **100% de sucesso** encontrando a solução ótima global em todas as 9 instâncias.
   - A **Busca Tabu (TS)** encontrou o ótimo na instância P01 ($GAP = 0.00\%$) e obteve GAPs baixos em P07 ($1.17\%$) e P08 ($0.98\%$), mas estabilizou em mínimos locais em instâncias com estruturas de restrição compactas (ex: P06 com $GAP = 14.81\%$).

2. **Consistência e Repetibilidade ($\mu \pm \sigma$)**:
   - Nas instâncias P01 a P07 e na instância de 100 itens `knapPI_1_100_1000_1`, o desvio padrão do ILS e do AG foi **nulo ($\sigma = 0.00$)**, o que comprova que o mecanismo de reparo guloso combinado com as meta-heurísticas é determinístico na convergência para a bacia de atração ótima nessas bases.
   - Na instância mais desafiadora **P08** ($n=24$, $C=6.404.180$), onde os pesos e lucros possuem valores na casa dos milhões:
     - O ILS obteve média de $13.527.885,40$ com GAP médio de apenas **$0.16\%$**.
     - O AG obteve média de $13.507.156,83$ com GAP médio de apenas **$0.31\%$**.
     - Ambos os algoritmos apresentaram robustez extrema, com desvios padrão inferiores a $0.15\%$ do lucro total.

---

### 5.2. Tempo de Execução Computacional

1. **Escalabilidade em Relação ao Número de Itens ($n$)**:
   - Para instâncias pequenas ($n \le 15$, P01 a P07), o tempo de execução é desprezível para todos os métodos: o ILS variou entre $2.7\text{ ms}$ e $34.6\text{ ms}$; o AG entre $19.3\text{ ms}$ e $28.6\text{ ms}$; e a Busca Tabu entre $0.6\text{ ms}$ e $4.0\text{ ms}$.
   - Na instância de grande porte **`knapPI_1_100_1000_1` ($n=100$)**:
     - **Algoritmo Genético (AG)**: Tempo médio de **$90.00\text{ ms}$** por execução (50 indivíduos ao longo de 100 gerações). O AG demonstrou excelente eficiência temporal, pois as operações de crossover de 2 pontos e mutação operam em tempo linear $O(n)$ sobre matrizes binárias contíguas.
     - **Iterated Local Search (ILS)**: Tempo médio de **$213.18\text{ ms}$**. Como a busca local do ILS explora a vizinhança 1-flip ($O(n)$ candidatos) e 2-flip swap ($O(n^2)$ candidatos) após cada uma das 100 perturbações, o custo por iteração cresce quadraticamente com $n$.
     - **Busca Tabu (TS)**: Tempo médio de **$112.75\text{ ms}$**.

---

### 5.3. Quantidade de Iterações / Gerações e Esforço Computacional

1. **Configuração de Parâmetros**:
   - Tanto o ILS quanto a Busca Tabu executaram com limite fixo de **100 iterações**.
   - O Algoritmo Genético executou com **100 gerações**, avaliando uma população de 50 indivíduos por geração.

2. **Iteração Média de Alcance da Melhor Solução ($Iter_{\text{best}}$)**:
   - **Instâncias P01 a P05**: Devido à eficiência da heurística de densidade de valor na semente inicial, a solução ótima foi encontrada na iteração $0$ (fase inicial) tanto no ILS quanto no AG.
   - **Instância P08 ($n=24$)**:
     - O **AG** encontrou a melhor solução na geração média **19.8**, demonstrando que a troca de material genético entre cromossomos combinou com rapidez subconjuntos vantajosos de itens.
     - O **ILS** demandou em média **48.0 iterações**, pois necessitou de sucessivas perturbações estocásticas para saltar entre platôs de soluções de alta densidade até atingir a combinação ótima exata de $13.549.094$.
   - **Instância knapPI ($n=100$)**:
     - O **AG** convergiu para o ótimo global $9.147$ na geração média **5.6**.
     - O **ILS** atingiu o ótimo global na iteração média **21.8**.

---

### 5.4. Análise de Convergência

```
  Lucro
    ^
    |                                   ______ Ótimo Global (f*)
    |                      .-----------'   (ILS: convergência por degraus/perturbações)
    |             .-------'
    |         .--' (GA: subida rápida inicial por recombinação)
    |       .-'
    |     .'
    |    /
    |   /
    +----------------------------------------------------> Iterações / Gerações
```

1. **Padrão de Convergência do Algoritmo Genético (AG)**:
   - O AG exibe uma **curva de ascensão logarítmica íngreme** nas primeiras 5 a 15 gerações.
   - O operador de seleção por torneio concentra rapidamente os melhores blocos construtivos (*building blocks*) na população, enquanto o *crossover* de dois pontos sintetiza combinações superiores de itens.
   - O elitismo ($E=2$) garante a preservação monotônica do melhor valor de fitness ao longo de todas as gerações, eliminando qualquer risco de perda do pico ótimo.

2. **Padrão de Convergência do Iterated Local Search (ILS)**:
   - O ILS exibe uma **convergência em degraus (*step-like convergence*)**.
   - Inicialmente, a busca local atinge rapidamente um ótimo local. A partir de então, a trajetória permanece temporariamente em um platô até que uma perturbação $k$-flip desloque a solução para uma nova bacia de atração com potencial superior.
   - A perturbação adaptativa desempenhou papel fundamental na instância P08, onde permitiu escapar de vales de atração secundários e alcançar o valor ótimo de $13.549.094$.

---

## 6. Conclusões

1. **Eficácia Geral**: Tanto a meta-heurística local (**Iterated Local Search**) quanto a meta-heurística populacional (**Algoritmo Genético**) demonstraram desempenho impecável, alcançando o valor ótimo conhecido em 100% das 9 instâncias do benchmark.
2. **Impacto do Operador de Reparo**: O operador de reparo e preenchimento guloso baseado na densidade $p_i / w_i$ provou ser um elemento determinante para o sucesso das duas meta-heurísticas, eliminando o desperdício computacional em soluções inviáveis e garantindo a exploração prioritária das fronteiras de capacidade máxima.
3. **Trade-off Desempenho vs. Custo**:
   - Para instâncias com grande número de itens ($n \ge 100$), o **Algoritmo Genético** sobressaiu-se em velocidade de convergência e menor tempo total de CPU ($90\text{ ms}$ vs. $213\text{ ms}$ do ILS), devido ao paralelismo implícito da busca populacional e à menor complexidade assintótica por geração.
   - O **Iterated Local Search** destacou-se pela simplicidade conceitual, robustez e alta precisão em instâncias com estruturas de pesos altamente correlacionadas.
