#!/usr/bin/env python3
"""
CLI Principal: Otimização do Problema da Mochila 0-1
Uso de Heurísticas Locais (ILS, Tabu Search) e Populacionais (Algoritmo Genético)
"""
import argparse
import os
import sys

# Ensure src is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.instance import KnapsackInstance
from src.heuristics.ils import IteratedLocalSearch
from src.heuristics.genetic_algorithm import GeneticAlgorithm
from src.heuristics.tabu_search import TabuSearch
from src.heuristics.exact import DynamicProgrammingSolver, BranchAndBoundSolver
from src.benchmark import BenchmarkRunner
from src.exporter import export_all_results


def main():
    parser = argparse.ArgumentParser(
        description="Otimização do Problema da Mochila 0-1 usando Meta-Heurísticas Locais e Populacionais."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Executa o benchmark completo em todas as 9 instâncias (30 repetições por padrão) e exporta os resultados."
    )
    parser.add_argument(
        "--instance",
        type=str,
        default=None,
        help="Nome da instância específica a executar (ex: p01, p08, knapPI_1_100_1000_1)."
    )
    parser.add_argument(
        "--heuristic",
        type=str,
        choices=["all", "ils", "ga", "tabu", "exact"],
        default="all",
        help="Heurística a executar (default: all)."
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=30,
        help="Número de execuções independentes com diferentes sementes (default: 30)."
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=os.path.join(os.path.dirname(__file__), "data"),
        help="Diretório onde estão armazenados os arquivos das instâncias."
    )
    parser.add_argument(
        "--results-dir",
        type=str,
        default=os.path.join(os.path.dirname(__file__), "results"),
        help="Diretório para salvar as planilhas e relatórios gerados."
    )
    parser.add_argument(
        "--ils-iters",
        type=int,
        default=100,
        help="Número de iterações do ILS (default: 100)."
    )
    parser.add_argument(
        "--ga-pop",
        type=int,
        default=50,
        help="Tamanho da população do AG (default: 50)."
    )
    parser.add_argument(
        "--ga-gens",
        type=int,
        default=100,
        help="Número de gerações do AG (default: 100)."
    )

    args = parser.parse_args()

    # If no flags passed or --all passed, run the full benchmark
    if args.all or (args.instance is None and args.heuristic == "all"):
        print("=====================================================================")
        print("   INICIANDO BENCHMARK COMPLETO: PROBLEMA DA MOCHILA 0-1 (9 BASES)  ")
        print(f"   Execuções por Instância: {args.runs} | Iterações/Gerações: 100   ")
        print("=====================================================================")

        runner = BenchmarkRunner(data_dir=args.data_dir, num_runs=args.runs)
        
        heuristics = {
            "ILS": IteratedLocalSearch(max_iterations=args.ils_iters, perturbation_strength=3),
            "GA": GeneticAlgorithm(population_size=args.ga_pop, generations=args.ga_gens, crossover_rate=0.9, elitism_count=2, tournament_size=3),
            "TabuSearch": TabuSearch(max_iterations=args.ils_iters),
        }

        results = runner.run_benchmark(heuristics=heuristics, verbose=True)
        export_all_results(results, args.results_dir)
        print("\nBenchmark concluído com sucesso!")
        return

    # Single instance execution
    data_dir = args.data_dir
    instances = KnapsackInstance.load_all(data_dir)
    
    if args.instance not in instances:
        print(f"Erro: Instância '{args.instance}' não encontrada.")
        print(f"Instâncias disponíveis: {list(instances.keys())}")
        sys.exit(1)

    inst = instances[args.instance]
    print(f"\n--- Executando Instância: {inst.name} (Itens: {inst.n}, Capacidade: {inst.capacity}, Ótimo: {inst.optimal_profit}) ---")

    solvers = {}
    if args.heuristic in ["all", "ils"]:
        solvers["ILS"] = IteratedLocalSearch(max_iterations=args.ils_iters, perturbation_strength=3)
    if args.heuristic in ["all", "ga"]:
        solvers["GA"] = GeneticAlgorithm(population_size=args.ga_pop, generations=args.ga_gens)
    if args.heuristic in ["all", "tabu"]:
        solvers["TabuSearch"] = TabuSearch(max_iterations=args.ils_iters)
    if args.heuristic in ["exact"]:
        if inst.capacity <= 20_000_000 and inst.n * inst.capacity <= 100_000_000:
            solvers["Exact_DP"] = DynamicProgrammingSolver()
        else:
            solvers["Exact_BnB"] = BranchAndBoundSolver()

    for name, solver in solvers.items():
        res = solver.solve(inst, seed=42)
        gap_str = f" | GAP: {res.gap_percent:.2f}%" if res.gap_percent is not None else ""
        print(f"[{name:<15}] Lucro: {res.best_profit:<8} | Peso: {res.best_weight}/{inst.capacity} | Factível: {res.is_feasible} | Tempo: {res.execution_time_ms:.2f}ms{gap_str}")


if __name__ == "__main__":
    main()
