import math

def calculator(expression: str) -> float:
    allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
    allowed_names.update({"abs": abs, "round": round})
    return eval(expression, {"__builtins__": {}}, allowed_names)