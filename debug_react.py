from strategies.react import ReActStrategy
from eval.golden_set import load_gsm8k_testset

testset = load_gsm8k_testset(5)
strategy = ReActStrategy(max_steps=5)

for problem in testset:
    print("Question:", problem["question"])
    result = strategy.solve(problem)
    print("Answer:", result["answer"])
    print("Trace:", result["trace"][-1])  # 显示最后一步输出
    print("-" * 50)