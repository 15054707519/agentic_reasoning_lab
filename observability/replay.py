from .tracer import tracer
from strategies.self_consistency import SelfConsistencyStrategy
from strategies.react import ReActStrategy
from strategies.tot import TreeOfThoughtsStrategy
from eval.golden_set import load_gsm8k_testset
import json

def replay(trace_id: str, strategy_name: str = None):
    trace = tracer.get_trace(trace_id)
    if not trace:
        print(f"No trace found for ID: {trace_id}")
        return
    problem_id = trace[0].get("problem_id")
    # Load problem
    testset = load_gsm8k_testset(100)  # assume enough
    problem = None
    for item in testset:
        if item.get("id") == problem_id:
            problem = item
            break
    if not problem:
        print("Problem not found")
        return

    # Instantiate strategy
    strategy_map = {
        "self_consistency": SelfConsistencyStrategy,
        "react": ReActStrategy,
        "tot": TreeOfThoughtsStrategy,
    }
    strategy_class = strategy_map.get(strategy_name)
    if not strategy_class:
        print("Invalid strategy name")
        return

    strat = strategy_class()
    result = strat.solve(problem)
    print("Replayed result:", result["answer"])
    return result