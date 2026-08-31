"""
Base interfaces and result containers for Knapsack heuristics.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from ..instance import KnapsackInstance


@dataclass
class HeuristicResult:
    algorithm_name: str
    instance_name: str
    best_solution: List[int]
    best_profit: int
    best_weight: int
    is_feasible: bool
    execution_time_ms: float
    total_iterations: int
    iteration_found_best: int
    history: List[int] = field(default_factory=list)  # convergence: best profit at each step
    mean_history: Optional[List[float]] = None  # for GA: average population fitness per generation
    parameters: Dict[str, Any] = field(default_factory=dict)
    optimal_profit: Optional[int] = None
    seed: Optional[int] = None

    @property
    def gap_percent(self) -> Optional[float]:
        """Calculates GAP percentage: ((optimal - best) / optimal) * 100%"""
        if self.optimal_profit is not None and self.optimal_profit > 0:
            return max(0.0, ((self.optimal_profit - self.best_profit) / self.optimal_profit) * 100.0)
        return None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm_name": self.algorithm_name,
            "instance_name": self.instance_name,
            "best_profit": self.best_profit,
            "best_weight": self.best_weight,
            "is_feasible": self.is_feasible,
            "execution_time_ms": round(self.execution_time_ms, 3),
            "total_iterations": self.total_iterations,
            "iteration_found_best": self.iteration_found_best,
            "optimal_profit": self.optimal_profit,
            "gap_percent": round(self.gap_percent, 4) if self.gap_percent is not None else None,
            "parameters": self.parameters,
            "seed": self.seed,
        }


class BaseHeuristic(ABC):
    """Abstract base class for metaheuristic solvers."""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def solve(self, instance: KnapsackInstance, seed: Optional[int] = None) -> HeuristicResult:
        """Execute heuristic on given knapsack instance."""
        pass
