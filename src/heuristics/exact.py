"""
Exact solvers for 0-1 Knapsack Problem:
1. Dynamic Programming Solver (for standard capacity instances).
2. Branch and Bound with LP relaxation upper bound (for large capacity instances like P08).
"""
import time
from typing import List, Tuple, Optional
from ..instance import KnapsackInstance
from .base import BaseHeuristic, HeuristicResult


class DynamicProgrammingSolver(BaseHeuristic):
    """
    Exact solver using classic 0-1 Knapsack Dynamic Programming.
    Time complexity: O(n * C), Space complexity: O(n * C).
    """

    def __init__(self):
        super().__init__("Exact_DP")

    def solve(self, instance: KnapsackInstance, seed: Optional[int] = None) -> HeuristicResult:
        start_time = time.perf_counter()
        n = instance.n
        c = instance.capacity

        # If capacity is too huge (> 20 million), fallback to Branch & Bound
        if c > 20_000_000 or n * c > 100_000_000:
            return BranchAndBoundSolver().solve(instance, seed)

        dp = [[0] * (c + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            w_i = instance.weights[i - 1]
            p_i = instance.profits[i - 1]
            for w in range(c + 1):
                if w_i <= w:
                    dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - w_i] + p_i)
                else:
                    dp[i][w] = dp[i - 1][w]

        # Backtrack solution
        best_solution = [0] * n
        w_rem = c
        for i in range(n, 0, -1):
            if dp[i][w_rem] != dp[i - 1][w_rem]:
                best_solution[i - 1] = 1
                w_rem -= instance.weights[i - 1]

        best_profit, best_weight, is_feasible = instance.evaluate(best_solution)
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return HeuristicResult(
            algorithm_name=self.name,
            instance_name=instance.name,
            best_solution=best_solution,
            best_profit=best_profit,
            best_weight=best_weight,
            is_feasible=is_feasible,
            execution_time_ms=elapsed_ms,
            total_iterations=1,
            iteration_found_best=1,
            history=[best_profit],
            optimal_profit=best_profit,
            parameters={"method": "DynamicProgramming"}
        )


class BranchAndBoundSolver(BaseHeuristic):
    """
    Exact Branch and Bound solver using Dantzig fractional knapsack upper bounds.
    Efficient for large capacity instances.
    """

    def __init__(self):
        super().__init__("Exact_BnB")

    def solve(self, instance: KnapsackInstance, seed: Optional[int] = None) -> HeuristicResult:
        start_time = time.perf_counter()
        n = instance.n
        capacity = instance.capacity
        order = instance.density_order  # sorted indices by profit/weight descending

        p_sorted = [instance.profits[i] for i in order]
        w_sorted = [instance.weights[i] for i in order]

        best_val = 0
        best_taken = [0] * n

        def fractional_bound(idx: int, cur_weight: int, cur_profit: int) -> float:
            if cur_weight > capacity:
                return 0.0
            bound = float(cur_profit)
            rem_cap = capacity - cur_weight
            for j in range(idx, n):
                if w_sorted[j] <= rem_cap:
                    rem_cap -= w_sorted[j]
                    bound += p_sorted[j]
                else:
                    bound += p_sorted[j] * (rem_cap / w_sorted[j])
                    break
            return bound

        # DFS Branch and Bound
        stack = [(0, 0, 0, [])]  # (index, current_weight, current_profit, taken_list)

        while stack:
            idx, cur_w, cur_p, taken = stack.pop()

            if cur_p > best_val:
                best_val = cur_p
                full_taken = taken + [0] * (n - len(taken))
                best_taken = full_taken

            if idx == n:
                continue

            # Check if this node can potentially beat best_val
            bound = fractional_bound(idx, cur_w, cur_p)
            if bound <= best_val:
                continue

            # Branch 1: Exclude item idx (0)
            stack.append((idx + 1, cur_w, cur_p, taken + [0]))

            # Branch 2: Include item idx (1) if it fits
            if cur_w + w_sorted[idx] <= capacity:
                stack.append((idx + 1, cur_w + w_sorted[idx], cur_p + p_sorted[idx], taken + [1]))

        # Map back from sorted order to original indices
        solution = [0] * n
        for sorted_idx, orig_idx in enumerate(order):
            solution[orig_idx] = best_taken[sorted_idx]

        best_profit, best_weight, is_feasible = instance.evaluate(solution)
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return HeuristicResult(
            algorithm_name=self.name,
            instance_name=instance.name,
            best_solution=solution,
            best_profit=best_profit,
            best_weight=best_weight,
            is_feasible=is_feasible,
            execution_time_ms=elapsed_ms,
            total_iterations=1,
            iteration_found_best=1,
            history=[best_profit],
            optimal_profit=best_profit,
            parameters={"method": "BranchAndBound"}
        )
