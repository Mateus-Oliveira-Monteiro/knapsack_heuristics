"""
Iterated Local Search (ILS) Metaheuristic for 0-1 Knapsack Problem.
"""
import random
import time
from typing import List, Tuple, Optional, Dict, Any
from ..instance import KnapsackInstance
from .base import BaseHeuristic, HeuristicResult
from .operators import (
    greedy_ratio_solution,
    repair_solution,
    random_feasible_solution,
    one_flip_neighborhood,
    two_flip_swap_neighborhood,
    perturb_solution,
)


class IteratedLocalSearch(BaseHeuristic):
    """
    Iterated Local Search (ILS) for 0-1 Knapsack Problem.
    
    Structure:
    1. s0 = GenerateInitialSolution()
    2. s* = LocalSearch(s0)
    3. Repeat until max_iterations:
         s' = Perturbation(s*, strength)
         s'' = LocalSearch(s')
         s* = AcceptanceCriterion(s*, s'')
    """

    def __init__(
        self,
        max_iterations: int = 100,
        perturbation_strength: int = 3,
        local_search_type: str = "best_improvement",  # "best_improvement" or "first_improvement"
        use_greedy_init: bool = True,
        adaptive_perturbation: bool = True,
    ):
        super().__init__("ILS")
        self.max_iterations = max_iterations
        self.perturbation_strength = perturbation_strength
        self.local_search_type = local_search_type
        self.use_greedy_init = use_greedy_init
        self.adaptive_perturbation = adaptive_perturbation

    def _local_search(self, solution: List[int], instance: KnapsackInstance, rng: random.Random) -> Tuple[List[int], int]:
        """
        Performs Local Search using 1-flip neighborhood and 2-flip swap moves with repair.
        """
        current_sol = repair_solution(solution, instance)
        current_profit, _, _ = instance.evaluate(current_sol)

        improved = True
        while improved:
            improved = False
            best_neighbor = None
            best_neighbor_profit = current_profit

            # 1. Evaluate 1-flip neighborhood
            neighbors = list(one_flip_neighborhood(current_sol))
            if self.local_search_type == "first_improvement":
                rng.shuffle(neighbors)

            for cand in neighbors:
                cand_repaired = repair_solution(cand, instance)
                cand_profit, _, _ = instance.evaluate(cand_repaired)
                if cand_profit > best_neighbor_profit:
                    best_neighbor = cand_repaired
                    best_neighbor_profit = cand_profit
                    if self.local_search_type == "first_improvement":
                        improved = True
                        break

            if best_neighbor is not None and best_neighbor_profit > current_profit:
                current_sol = best_neighbor
                current_profit = best_neighbor_profit
                improved = True
                continue

            # 2. If 1-flip is stuck in a local optimum, test 2-flip swap moves
            swap_neighbors = list(two_flip_swap_neighborhood(current_sol, max_neighbors=50, rng=rng))
            for cand in swap_neighbors:
                cand_repaired = repair_solution(cand, instance)
                cand_profit, _, _ = instance.evaluate(cand_repaired)
                if cand_profit > best_neighbor_profit:
                    best_neighbor = cand_repaired
                    best_neighbor_profit = cand_profit
                    if self.local_search_type == "first_improvement":
                        improved = True
                        break

            if best_neighbor is not None and best_neighbor_profit > current_profit:
                current_sol = best_neighbor
                current_profit = best_neighbor_profit
                improved = True

        return current_sol, current_profit

    def solve(self, instance: KnapsackInstance, seed: Optional[int] = None) -> HeuristicResult:
        start_time = time.perf_counter()
        rng = random.Random(seed)

        # 1. Initial Solution
        if self.use_greedy_init:
            s_init = greedy_ratio_solution(instance)
        else:
            s_init = random_feasible_solution(instance, rng)

        # 2. Initial Local Search
        current_sol, current_profit = self._local_search(s_init, instance, rng)
        best_sol = list(current_sol)
        best_profit = current_profit

        history = [best_profit]
        iteration_found_best = 0
        stagnation_count = 0

        # Base perturbation strength scaled by instance size
        base_strength = max(2, min(self.perturbation_strength, max(2, instance.n // 5)))

        # 3. Iterated Search Loop
        for iteration in range(1, self.max_iterations + 1):
            # Adaptive perturbation strength if stagnation occurs
            if self.adaptive_perturbation and stagnation_count >= 10:
                current_strength = min(instance.n // 2, base_strength + (stagnation_count // 10))
            else:
                current_strength = base_strength

            # Perturbation
            perturbed_sol = perturb_solution(current_sol, instance, current_strength, rng)

            # Local Search on perturbed solution
            new_sol, new_profit = self._local_search(perturbed_sol, instance, rng)

            # Acceptance criterion (Better or equal)
            if new_profit >= current_profit:
                current_sol = new_sol
                current_profit = new_profit

            # Update best global
            if current_profit > best_profit:
                best_sol = list(current_sol)
                best_profit = current_profit
                iteration_found_best = iteration
                stagnation_count = 0
            else:
                stagnation_count += 1

            history.append(best_profit)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        best_profit, best_weight, is_feasible = instance.evaluate(best_sol)

        return HeuristicResult(
            algorithm_name=self.name,
            instance_name=instance.name,
            best_solution=best_sol,
            best_profit=best_profit,
            best_weight=best_weight,
            is_feasible=is_feasible,
            execution_time_ms=elapsed_ms,
            total_iterations=self.max_iterations,
            iteration_found_best=iteration_found_best,
            history=history,
            parameters={
                "max_iterations": self.max_iterations,
                "perturbation_strength": self.perturbation_strength,
                "local_search_type": self.local_search_type,
                "use_greedy_init": self.use_greedy_init,
                "adaptive_perturbation": self.adaptive_perturbation,
            },
            optimal_profit=instance.optimal_profit,
            seed=seed,
        )
