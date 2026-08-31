"""
Unit tests for Knapsack Heuristics Suite.
"""
import unittest
import os
import sys

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.instance import KnapsackInstance
from src.heuristics.operators import (
    greedy_ratio_solution,
    repair_solution,
    random_feasible_solution,
)
from src.heuristics.exact import DynamicProgrammingSolver, BranchAndBoundSolver
from src.heuristics.ils import IteratedLocalSearch
from src.heuristics.genetic_algorithm import GeneticAlgorithm
from src.heuristics.tabu_search import TabuSearch


class TestKnapsack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
        cls.instances = KnapsackInstance.load_all(cls.data_dir)

    def test_instances_loaded(self):
        self.assertEqual(len(self.instances), 9)
        expected_keys = [f"p0{i}" for i in range(1, 9)] + ["knapPI_1_100_1000_1"]
        for k in expected_keys:
            self.assertIn(k, self.instances)
            inst = self.instances[k]
            self.assertGreater(inst.n, 0)
            self.assertGreater(inst.capacity, 0)
            self.assertEqual(len(inst.profits), inst.n)
            self.assertEqual(len(inst.weights), inst.n)

    def test_repair_operator_feasibility(self):
        """Repair operator should always return a feasible solution."""
        for name, inst in self.instances.items():
            # Test all-ones (infeasible)
            all_ones = [1] * inst.n
            repaired = repair_solution(all_ones, inst)
            p, w, is_feasible = inst.evaluate(repaired)
            self.assertTrue(is_feasible, f"Repaired solution for {name} must be feasible, got weight {w} > {inst.capacity}")

    def test_exact_solvers_match_optimal(self):
        """Exact solvers should match known optimal values on small instances."""
        dp = DynamicProgrammingSolver()
        for i in range(1, 7):
            name = f"p0{i}"
            inst = self.instances[name]
            res = dp.solve(inst)
            self.assertEqual(res.best_profit, inst.optimal_profit, f"Exact DP failed on {name}: expected {inst.optimal_profit}, got {res.best_profit}")

        # Test BnB on P07 and P08
        bnb = BranchAndBoundSolver()
        for name in ["p07", "p08"]:
            inst = self.instances[name]
            res = bnb.solve(inst)
            self.assertEqual(res.best_profit, inst.optimal_profit, f"Exact BnB failed on {name}: expected {inst.optimal_profit}, got {res.best_profit}")

    def test_ils_solver(self):
        ils = IteratedLocalSearch(max_iterations=30)
        for name, inst in self.instances.items():
            res = ils.solve(inst, seed=42)
            self.assertTrue(res.is_feasible)
            self.assertGreater(res.best_profit, 0)
            self.assertLessEqual(res.best_weight, inst.capacity)

    def test_ga_solver(self):
        ga = GeneticAlgorithm(population_size=30, generations=30)
        for name, inst in self.instances.items():
            res = ga.solve(inst, seed=42)
            self.assertTrue(res.is_feasible)
            self.assertGreater(res.best_profit, 0)
            self.assertLessEqual(res.best_weight, inst.capacity)

    def test_tabu_solver(self):
        ts = TabuSearch(max_iterations=30)
        for name, inst in self.instances.items():
            res = ts.solve(inst, seed=42)
            self.assertTrue(res.is_feasible)
            self.assertGreater(res.best_profit, 0)
            self.assertLessEqual(res.best_weight, inst.capacity)


if __name__ == "__main__":
    unittest.main()
