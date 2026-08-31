"""
Tabu Search (TS) Metaheuristic for 0-1 Knapsack Problem.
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
)


class TabuSearch(BaseHeuristic):
    """
    Tabu Search (TS) for 0-1 Knapsack Problem.
    
    Features:
    - 1-flip move neighborhood (flip bit i: 0->1 or 1->0).
    - Tabu list tracks tenure of flipped items.
    - Aspiration criterion: overrides tabu status if move improves best global profit.
    - Greedy repair ensures feasibility.
    """

    def __init__(
        self,
        max_iterations: int = 100,
        tabu_tenure: Optional[int] = None,  # Default: max(3, n // 5)
        use_greedy_init: bool = True,
    ):
        super().__init__("TabuSearch")
        self.max_iterations = max_iterations
        self.tabu_tenure = tabu_tenure
        self.use_greedy_init = use_greedy_init

    def solve(self, instance: KnapsackInstance, seed: Optional[int] = None) -> HeuristicResult:
        start_time = time.perf_counter()
        rng = random.Random(seed)
        n = instance.n
        tenure = self.tabu_tenure if self.tabu_tenure is not None else max(3, min(10, n // 4))

        # Initial solution
        if self.use_greedy_init:
            current_sol = greedy_ratio_solution(instance)
        else:
            current_sol = random_feasible_solution(instance, rng)

        current_profit, current_weight, _ = instance.evaluate(current_sol)
        best_sol = list(current_sol)
        best_profit = current_profit

        # Tabu structure: stores iteration until which flipping item i is tabu
        tabu_list = [0] * n

        history = [best_profit]
        iteration_found_best = 0

        for iteration in range(1, self.max_iterations + 1):
            best_cand_sol = None
            best_cand_profit = -1
            best_cand_move = -1

            # Explore 1-flip neighborhood
            for i in range(n):
                cand = list(current_sol)
                cand[i] = 1 - cand[i]
                cand_repaired = repair_solution(cand, instance)
                cand_profit, _, _ = instance.evaluate(cand_repaired)

                is_tabu = tabu_list[i] >= iteration
                # Aspiration criterion: if cand_profit > best_profit, accept even if tabu
                if is_tabu and cand_profit <= best_profit:
                    continue

                if cand_profit > best_cand_profit:
                    best_cand_profit = cand_profit
                    best_cand_sol = cand_repaired
                    best_cand_move = i

            # If all moves were tabu, pick random non-tabu or least-tabu move
            if best_cand_sol is None:
                least_tabu_i = min(range(n), key=lambda idx: tabu_list[idx])
                cand = list(current_sol)
                cand[least_tabu_i] = 1 - cand[least_tabu_i]
                best_cand_sol = repair_solution(cand, instance)
                best_cand_profit, _, _ = instance.evaluate(best_cand_sol)
                best_cand_move = least_tabu_i

            # Apply move
            current_sol = best_cand_sol
            current_profit = best_cand_profit
            tabu_list[best_cand_move] = iteration + tenure

            # Update best global
            if current_profit > best_profit:
                best_profit = current_profit
                best_sol = list(current_sol)
                iteration_found_best = iteration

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
                "tabu_tenure": tenure,
                "use_greedy_init": self.use_greedy_init,
            },
            optimal_profit=instance.optimal_profit,
            seed=seed,
        )
