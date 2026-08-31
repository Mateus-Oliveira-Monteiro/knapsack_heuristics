"""
Benchmark runner and statistical aggregator for Knapsack heuristics.
Runs multiple independent seeds, computes statistical indicators and convergence curves.
"""
import math
import time
from typing import List, Dict, Any, Optional, Tuple
from .instance import KnapsackInstance
from .heuristics.base import BaseHeuristic, HeuristicResult
from .heuristics.ils import IteratedLocalSearch
from .heuristics.genetic_algorithm import GeneticAlgorithm
from .heuristics.tabu_search import TabuSearch
from .heuristics.exact import DynamicProgrammingSolver, BranchAndBoundSolver


def compute_mean_std(values: List[float]) -> Tuple[float, float]:
    """Calculate mean and sample standard deviation."""
    n = len(values)
    if n == 0:
        return 0.0, 0.0
    mean = sum(values) / n
    if n == 1:
        return mean, 0.0
    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    return mean, math.sqrt(variance)


class BenchmarkRunner:
    def __init__(self, data_dir: str, num_runs: int = 30):
        self.data_dir = data_dir
        self.num_runs = num_runs
        self.instances: Dict[str, KnapsackInstance] = KnapsackInstance.load_all(data_dir)

    def get_default_heuristics(self) -> Dict[str, BaseHeuristic]:
        return {
            "ILS": IteratedLocalSearch(max_iterations=100, perturbation_strength=3),
            "GA": GeneticAlgorithm(population_size=50, generations=100, crossover_rate=0.9, elitism_count=2, tournament_size=3),
            "TabuSearch": TabuSearch(max_iterations=100),
        }

    def run_benchmark(
        self,
        heuristics: Optional[Dict[str, BaseHeuristic]] = None,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Runs all heuristics on all 9 instances across num_runs independent seeds.
        """
        if heuristics is None:
            heuristics = self.get_default_heuristics()

        results_summary = []
        raw_runs = []
        convergence_data = {}

        for inst_name, instance in self.instances.items():
            if verbose:
                print(f"\n==========================================")
                print(f"Instância: {inst_name} (n={instance.n}, C={instance.capacity}, Ótimo={instance.optimal_profit})")
                print(f"==========================================")

            convergence_data[inst_name] = {}

            for algo_name, heuristic in heuristics.items():
                profits: List[int] = []
                times_ms: List[float] = []
                iters_best: List[int] = []
                all_histories: List[List[int]] = []
                run_details: List[HeuristicResult] = []

                for seed in range(1, self.num_runs + 1):
                    res = heuristic.solve(instance, seed=seed)
                    run_details.append(res)
                    profits.append(res.best_profit)
                    times_ms.append(res.execution_time_ms)
                    iters_best.append(res.iteration_found_best)
                    all_histories.append(res.history)

                    raw_runs.append({
                        "instance": inst_name,
                        "algorithm": algo_name,
                        "seed": seed,
                        "profit": res.best_profit,
                        "weight": res.best_weight,
                        "time_ms": round(res.execution_time_ms, 3),
                        "iter_best": res.iteration_found_best,
                        "gap_percent": round(res.gap_percent, 4) if res.gap_percent is not None else None,
                    })

                # Compute aggregate statistics
                best_profit = max(profits)
                worst_profit = min(profits)
                mean_profit, std_profit = compute_mean_std([float(p) for p in profits])
                mean_time, std_time = compute_mean_std(times_ms)
                best_time = min(times_ms)
                mean_iter_best, _ = compute_mean_std([float(ib) for ib in iters_best])

                opt = instance.optimal_profit
                best_gap = ((opt - best_profit) / opt * 100.0) if opt else 0.0
                mean_gap = ((opt - mean_profit) / opt * 100.0) if opt else 0.0

                # Compute average convergence curve
                max_hist_len = max(len(h) for h in all_histories)
                avg_curve = []
                for step in range(max_hist_len):
                    vals = [h[step] if step < len(h) else h[-1] for h in all_histories]
                    avg_curve.append(round(sum(vals) / len(vals), 2))

                convergence_data[inst_name][algo_name] = {
                    "average_curve": avg_curve,
                    "best_curve": all_histories[profits.index(best_profit)],
                    "total_steps": max_hist_len - 1,
                }

                summary_entry = {
                    "instance": inst_name,
                    "n_items": instance.n,
                    "capacity": instance.capacity,
                    "optimal_profit": instance.optimal_profit,
                    "algorithm": algo_name,
                    "num_runs": self.num_runs,
                    "best_profit": best_profit,
                    "mean_profit": round(mean_profit, 2),
                    "std_profit": round(std_profit, 2),
                    "worst_profit": worst_profit,
                    "best_gap_percent": round(best_gap, 4),
                    "mean_gap_percent": round(mean_gap, 4),
                    "mean_time_ms": round(mean_time, 3),
                    "std_time_ms": round(std_time, 3),
                    "best_time_ms": round(best_time, 3),
                    "total_iterations": run_details[0].total_iterations,
                    "mean_iter_best": round(mean_iter_best, 1),
                    "parameters": run_details[0].parameters,
                }
                results_summary.append(summary_entry)

                if verbose:
                    print(f"[{algo_name:<15}] Ótimo={opt:<10} | Melhor={best_profit:<10} | Média={mean_profit:<10.2f} (±{std_profit:<6.2f}) | GAP={best_gap:<6.2f}% | GAP Médio={mean_gap:<6.2f}% | Tempo Médio={mean_time:<8.2f}ms | Iter Melhor={mean_iter_best:.1f}")

        return {
            "summary": results_summary,
            "raw_runs": raw_runs,
            "convergence": convergence_data,
        }
