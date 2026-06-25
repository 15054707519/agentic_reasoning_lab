def exact_match(pred: str, gold: str) -> bool:
    return pred.strip() == gold.strip()

def numerical_tolerance_match(pred: str, gold: str, tolerance: float = 1e-3) -> bool:
    try:
        return abs(float(pred) - float(gold)) <= tolerance
    except ValueError:
        return False