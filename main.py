from eval.golden_set import load_gsm8k_testset
from eval.metrics import exact_match
from eval.stats import wilson_interval, pairwise_with_gold
from eval.judge import llm_judge
from observability.tracer import tracer
from strategies.self_consistency import SelfConsistencyStrategy
from strategies.react import ReActStrategy
from strategies.tot import TreeOfThoughtsStrategy
import time
import uuid

def evaluate(strategy, testset, strategy_name):
    predictions = []
    golds = []
    trace_id = str(uuid.uuid4())
    correct = 0
    for idx, problem in enumerate(testset):
        start_time = time.time()
        result = strategy.solve(problem)
        latency = time.time() - start_time
        pred = result["answer"]
        gold = problem["answer"]
        correct_flag = exact_match(pred, gold)
        if correct_flag:
            correct += 1
        predictions.append(pred)
        golds.append(gold)
        tracer.log_event({
            "trace_id": trace_id,
            "strategy": strategy_name,
            "problem_id": idx,
            "input": problem["question"],
            "output": pred,
            "gold": gold,
            "correct": correct_flag,
            "latency": latency,
            "step_type": "solve",
            "token_usage": 0,
        })
    acc = correct / len(testset)
    ci_low, ci_high = wilson_interval(acc, len(testset))
    print(f"{strategy_name} Accuracy: {correct}/{len(testset)} = {acc:.2%}, 95% CI: [{ci_low:.2%}, {ci_high:.2%}]")
    return predictions, golds

def main():
    testset = load_gsm8k_testset(20)
    strategies = {
        "Self-Consistency (n=3)": SelfConsistencyStrategy(num_samples=3),
        "ReAct (max_steps=8)": ReActStrategy(max_steps=8),
        "Tree-of-Thoughts": TreeOfThoughtsStrategy(),
    }
    results = {}
    golds_all = None  # initialize
    for name, strategy in strategies.items():
        print(f"\n--- Running {name} ---")
        preds, golds = evaluate(strategy, testset, name)
        results[name] = preds
        if golds_all is None:
            golds_all = golds  # assume golds are same across strategies

    # Pairwise comparison
    print("\n--- Pairwise Comparison (Win/Loss/Tie vs Gold) ---")
    if golds_all is not None:
        pairwise = pairwise_with_gold(results, golds_all)
        for strat_a in pairwise:
            for strat_b in pairwise[strat_a]:
                w = pairwise[strat_a][strat_b]["wins"]
                l = pairwise[strat_a][strat_b]["losses"]
                t = pairwise[strat_a][strat_b]["ties"]
                print(f"{strat_a} vs {strat_b}: Wins={w}, Losses={l}, Ties={t}")

    # LLM-as-Judge sample (first 3 examples)
    print("\n--- LLM-as-Judge Sample (first 3) ---")
    for i in range(min(3, len(testset))):
        pred = results[list(results.keys())[0]][i]
        gold = golds_all[i]
        judge_result = llm_judge(testset[i]["question"], pred, gold)
        print(f"Q{i+1}: Pred={pred}, Gold={gold}, Judge says: {'Correct' if judge_result else 'Wrong'}")

if __name__ == "__main__":
    main()