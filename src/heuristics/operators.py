"""
Common operators for 0-1 Knapsack problem heuristics:
- Greedy constructive heuristics
- Feasibility repair and greedy completion
- Neighborhood generators (1-flip, 2-flip swap)
- Perturbation operator
"""
import random
from typing import List, Tuple, Generator
from ..instance import KnapsackInstance


def greedy_ratio_solution(instance: KnapsackInstance) -> List[int]:
    """
    Constructs a solution by adding items in decreasing order of profit-to-weight ratio.
    Guaranteed feasible.
    """
    sol = [0] * instance.n
    current_w = 0
    for idx in instance.density_order:
        w = instance.weights[idx]
        if current_w + w <= instance.capacity:
            sol[idx] = 1
            current_w += w
    return sol


def repair_solution(solution: List[int], instance: KnapsackInstance) -> List[int]:
    """
    Repairs an infeasible solution and greedily completes a feasible one:
    1. If total weight > capacity: removes items with lowest profit/weight ratio until feasible.
    2. Greedy completion: adds remaining items with highest profit/weight ratio while weight <= capacity.
    """
    sol = list(solution)
    p, w, is_feasible = instance.evaluate(sol)

    # 1. Repair if overweight
    if not is_feasible:
        # Reverse density order: lowest efficiency first
        for idx in reversed(instance.density_order):
            if sol[idx] == 1:
                sol[idx] = 0
                w -= instance.weights[idx]
                if w <= instance.capacity:
                    break

    # 2. Greedy completion: try to add any unselected item with remaining capacity
    for idx in instance.density_order:
        if sol[idx] == 0:
            item_w = instance.weights[idx]
            if w + item_w <= instance.capacity:
                sol[idx] = 1
                w += item_w

    return sol


def random_feasible_solution(instance: KnapsackInstance, rng: random.Random) -> List[int]:
    """
    Generates a random feasible solution by generating a random bitstring and repairing it.
    """
    raw_sol = [rng.choice([0, 1]) for _ in range(instance.n)]
    return repair_solution(raw_sol, instance)


def one_flip_neighborhood(solution: List[int]) -> Generator[List[int], None, None]:
    """
    Yields all 1-flip neighbor bitstrings.
    """
    for i in range(len(solution)):
        neighbor = list(solution)
        neighbor[i] = 1 - neighbor[i]
        yield neighbor


def two_flip_swap_neighborhood(solution: List[int], max_neighbors: int = None, rng: random.Random = None) -> Generator[List[int], None, None]:
    """
    Yields 2-flip swap neighbors (swap 1 included item with 1 excluded item).
    """
    ones = [i for i, bit in enumerate(solution) if bit == 1]
    zeros = [i for i, bit in enumerate(solution) if bit == 0]

    pairs = [(i, j) for i in ones for j in zeros]
    if rng and max_neighbors and len(pairs) > max_neighbors:
        rng.shuffle(pairs)
        pairs = pairs[:max_neighbors]

    for i, j in pairs:
        neighbor = list(solution)
        neighbor[i] = 0
        neighbor[j] = 1
        yield neighbor


def perturb_solution(solution: List[int], instance: KnapsackInstance, strength: int, rng: random.Random) -> List[int]:
    """
    Perturbs a solution by flipping 'strength' random bits and repairing.
    """
    sol = list(solution)
    strength = min(max(1, strength), instance.n)
    indices = rng.sample(range(instance.n), strength)
    for idx in indices:
        sol[idx] = 1 - sol[idx]
    return repair_solution(sol, instance)
