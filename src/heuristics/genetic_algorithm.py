"""
Genetic Algorithm (GA) Population Metaheuristic for 0-1 Knapsack Problem.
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


class GeneticAlgorithm(BaseHeuristic):
    """
    Genetic Algorithm (GA) for 0-1 Knapsack Problem.
    
    Components:
    - Chromosome: Binary vector of length n
    - Population initialization: Seeded hybrid (greedy ratio + diverse random feasible)
    - Selection: Tournament Selection (size k)
    - Crossover: 2-Point Crossover / Uniform Crossover
    - Mutation: Bit-flip mutation (rate pm = 1/n)
    - Elitism: Preserves top E individuals
    - Feasibility: Greedy Repair operator
    """

    def __init__(
        self,
        population_size: int = 50,
        generations: int = 100,
        crossover_rate: float = 0.9,
        mutation_rate: Optional[float] = None,  # Default: 1/n
        elitism_count: int = 2,
        tournament_size: int = 3,
        crossover_type: str = "two_point",  # "two_point" or "uniform"
        use_greedy_seed: bool = True,
    ):
        super().__init__("GeneticAlgorithm")
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elitism_count = elitism_count
        self.tournament_size = tournament_size
        self.crossover_type = crossover_type
        self.use_greedy_seed = use_greedy_seed

    def _tournament_select(self, population: List[List[int]], fitnesses: List[int], rng: random.Random) -> List[int]:
        """Tournament selection of size k."""
        selected_indices = rng.sample(range(len(population)), self.tournament_size)
        best_idx = max(selected_indices, key=lambda idx: fitnesses[idx])
        return list(population[best_idx])

    def _crossover(self, parent1: List[int], parent2: List[int], rng: random.Random) -> Tuple[List[int], List[int]]:
        """Applies crossover according to configured strategy."""
        n = len(parent1)
        if rng.random() > self.crossover_rate or n < 2:
            return list(parent1), list(parent2)

        if self.crossover_type == "two_point" and n >= 3:
            pt1 = rng.randint(1, n - 2)
            pt2 = rng.randint(pt1 + 1, n - 1)
            offspring1 = parent1[:pt1] + parent2[pt1:pt2] + parent1[pt2:]
            offspring2 = parent2[:pt1] + parent1[pt1:pt2] + parent2[pt2:]
            return offspring1, offspring2
        else:
            # Uniform crossover
            offspring1 = [parent1[i] if rng.random() < 0.5 else parent2[i] for i in range(n)]
            offspring2 = [parent2[i] if rng.random() < 0.5 else parent1[i] for i in range(n)]
            return offspring1, offspring2

    def _mutate(self, individual: List[int], pm: float, rng: random.Random) -> List[int]:
        """Bit-flip mutation with probability pm per gene."""
        mutated = list(individual)
        for i in range(len(mutated)):
            if rng.random() < pm:
                mutated[i] = 1 - mutated[i]
        return mutated

    def solve(self, instance: KnapsackInstance, seed: Optional[int] = None) -> HeuristicResult:
        start_time = time.perf_counter()
        rng = random.Random(seed)
        n = instance.n
        pm = self.mutation_rate if self.mutation_rate is not None else (1.0 / n if n > 0 else 0.05)

        # 1. Initialize population
        population: List[List[int]] = []
        if self.use_greedy_seed:
            population.append(greedy_ratio_solution(instance))

        while len(population) < self.population_size:
            # Generate random binary string and repair
            raw = [1 if rng.random() < 0.3 else 0 for _ in range(n)]
            population.append(repair_solution(raw, instance))

        # Evaluate initial population
        fitnesses = [instance.evaluate(ind)[0] for ind in population]

        best_idx = max(range(len(population)), key=lambda i: fitnesses[i])
        best_sol = list(population[best_idx])
        best_profit = fitnesses[best_idx]

        history = [best_profit]
        mean_history = [sum(fitnesses) / len(fitnesses)]
        iteration_found_best = 0

        # 2. Generational Loop
        for gen in range(1, self.generations + 1):
            # Sort population by fitness descending for elitism
            sorted_indices = sorted(range(len(population)), key=lambda i: fitnesses[i], reverse=True)
            new_population: List[List[int]] = []

            # Elitism: preserve top E individuals
            for e in range(min(self.elitism_count, self.population_size)):
                new_population.append(list(population[sorted_indices[e]]))

            # Generate rest of population through selection, crossover, mutation, and repair
            while len(new_population) < self.population_size:
                p1 = self._tournament_select(population, fitnesses, rng)
                p2 = self._tournament_select(population, fitnesses, rng)

                c1, c2 = self._crossover(p1, p2, rng)

                c1 = self._mutate(c1, pm, rng)
                c2 = self._mutate(c2, pm, rng)

                new_population.append(repair_solution(c1, instance))
                if len(new_population) < self.population_size:
                    new_population.append(repair_solution(c2, instance))

            population = new_population
            fitnesses = [instance.evaluate(ind)[0] for ind in population]

            gen_best_idx = max(range(len(population)), key=lambda i: fitnesses[i])
            gen_best_profit = fitnesses[gen_best_idx]

            if gen_best_profit > best_profit:
                best_profit = gen_best_profit
                best_sol = list(population[gen_best_idx])
                iteration_found_best = gen

            history.append(best_profit)
            mean_history.append(sum(fitnesses) / len(fitnesses))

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
            total_iterations=self.generations,
            iteration_found_best=iteration_found_best,
            history=history,
            mean_history=mean_history,
            parameters={
                "population_size": self.population_size,
                "generations": self.generations,
                "crossover_rate": self.crossover_rate,
                "mutation_rate": round(pm, 4),
                "elitism_count": self.elitism_count,
                "tournament_size": self.tournament_size,
                "crossover_type": self.crossover_type,
                "use_greedy_seed": self.use_greedy_seed,
            },
            optimal_profit=instance.optimal_profit,
            seed=seed,
        )
