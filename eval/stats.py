from math import sqrt
from typing import List, Tuple, Dict

def wilson_interval(acc: float, n: int, z: float = 1.96) -> Tuple[float, float]:
    p = acc
    denom = 1 + z**2 / n
    center = (p + z**2 / (2*n)) / denom
    half_width = z * sqrt((p*(1-p) + z**2/(4*n)) / n) / denom
    return (center - half_width, center + half_width)

def pairwise_with_gold(results: Dict[str, List[str]], gold: List[str]) -> Dict:
    """
    results: {strategy_name: list of predictions}
    gold: list of ground truth answers
    Returns: win matrix with keys: wins, losses, ties
    """
    names = list(results.keys())
    n = len(gold)
    matrix = {}
    for a in names:
        matrix[a] = {}
        for b in names:
            if a == b:
                continue
            matrix[a][b] = {"wins": 0, "losses": 0, "ties": 0}
    for i in range(n):
        for a in names:
            for b in names:
                if a == b:
                    continue
                correct_a = (results[a][i] == gold[i]) if i < len(results[a]) else False
                correct_b = (results[b][i] == gold[i]) if i < len(results[b]) else False
                if correct_a == correct_b:
                    matrix[a][b]["ties"] += 1
                elif correct_a and not correct_b:
                    matrix[a][b]["wins"] += 1
                else:
                    matrix[a][b]["losses"] += 1
    return matrix