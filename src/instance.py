"""
Knapsack Problem 0-1 Instance Model and Loaders.
"""
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Any
import json
import os


@dataclass
class KnapsackInstance:
    name: str
    n: int
    capacity: int
    profits: List[int]
    weights: List[int]
    optimal_selection: Optional[List[int]] = None
    optimal_profit: Optional[int] = None

    # Cached density sorting
    _density_order: Optional[List[int]] = field(default=None, repr=False)

    @property
    def density_order(self) -> List[int]:
        """Returns item indices sorted by profit-to-weight ratio (pi / wi) in descending order."""
        if self._density_order is None:
            # Sort indices by profit/weight descending, breaking ties by profit descending
            self._density_order = sorted(
                range(self.n),
                key=lambda i: (self.profits[i] / self.weights[i] if self.weights[i] > 0 else float('inf'), self.profits[i]),
                reverse=True
            )
        return self._density_order

    def evaluate(self, solution: List[int]) -> Tuple[int, int, bool]:
        """
        Evaluates a binary solution vector.
        Returns: (total_profit, total_weight, is_feasible)
        """
        total_p = 0
        total_w = 0
        for i, bit in enumerate(solution):
            if bit:
                total_p += self.profits[i]
                total_w += self.weights[i]
        is_feasible = total_w <= self.capacity
        return total_p, total_w, is_feasible

    def fitness(self, solution: List[int], penalty_factor: float = 1.0) -> int:
        """
        Fitness calculation with penalty for infeasible solutions.
        If feasible, returns total_profit.
        If infeasible, returns max(0, total_profit - penalty_factor * (total_weight - capacity) * max_ratio).
        """
        p, w, is_feasible = self.evaluate(solution)
        if is_feasible:
            return p
        max_ratio = max(self.profits[i] / self.weights[i] for i in range(self.n))
        penalty = int(penalty_factor * (w - self.capacity) * max_ratio)
        return max(0, p - penalty)

    @classmethod
    def from_json(cls, filepath: str) -> "KnapsackInstance":
        """Load an instance from a JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        name = data.get("name", os.path.splitext(os.path.basename(filepath))[0])
        n = data["n"]
        capacity = data["capacity"]
        profits = data["profits"]
        weights = data["weights"]
        opt_sel = data.get("optimal_selection")
        opt_p = data.get("optimal_profit")
        if opt_p is None and opt_sel is not None:
            opt_p = sum(p * s for p, s in zip(profits, opt_sel))

        return cls(
            name=name,
            n=n,
            capacity=capacity,
            profits=profits,
            weights=weights,
            optimal_selection=opt_sel,
            optimal_profit=opt_p
        )

    @classmethod
    def load_all(cls, data_dir: str) -> Dict[str, "KnapsackInstance"]:
        """Load all 9 benchmark instances from data directory."""
        instances = {}
        # Order: p01 through p08 then knapPI_1_100_1000_1
        expected_names = [f"p0{i}" for i in range(1, 9)] + ["knapPI_1_100_1000_1"]
        
        for name in expected_names:
            json_path = os.path.join(data_dir, f"{name}.json")
            if os.path.exists(json_path):
                inst = cls.from_json(json_path)
                inst.name = name
                instances[name] = inst
            else:
                raise FileNotFoundError(f"Instance file not found: {json_path}")
                
        return instances
