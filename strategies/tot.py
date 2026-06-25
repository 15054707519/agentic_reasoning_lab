import openai
import re
from .base import Strategy
from typing import Dict, Any, List, Tuple
from config import OLLAMA_BASE_URL, MODEL_NAME
from tools.calculator import calculator

client = openai.OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",
)

class TreeOfThoughtsStrategy(Strategy):
    def __init__(self, num_branches: int = 3, beam_width: int = 2, max_steps: int = 3, temperature: float = 0.7):
        self.num_branches = num_branches
        self.beam_width = beam_width
        self.max_steps = max_steps
        self.temperature = temperature

    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        question = problem["question"]
        # Each node: (thought, score, depth, parent_idx)
        nodes = [("", 0.0, 0, -1)]  # root
        trace = []

        for depth in range(self.max_steps):
            new_nodes = []
            for idx, (thought, score, d, parent) in enumerate(nodes):
                # Skip nodes that have already reached max depth
                if d >= depth:
                    continue
                # Generate branches from this node
                branches = self._generate_branches(question, thought, self.num_branches)
                for branch in branches:
                    new_thought = branch
                    # Evaluate branch with a scoring function
                    score = self._evaluate_branch(question, thought + " " + branch)
                    new_nodes.append((thought + " " + branch, score, depth+1, idx))
            if not new_nodes:
                break
            # Keep only top beam_width nodes by score
            new_nodes.sort(key=lambda x: x[1], reverse=True)
            nodes = new_nodes[:self.beam_width]

        # Extract final answer from best node
        best_node = max(nodes, key=lambda x: x[1])
        best_thought = best_node[0]
        # Ask model to produce final answer from best thought
        final_answer = self._derive_final_answer(question, best_thought)
        return {"answer": final_answer, "trace": [best_thought]}

    def _generate_branches(self, question: str, current_thought: str, n: int) -> List[str]:
        prompt = f"""Given the problem: {question}
Current reasoning: {current_thought}
Generate {n} distinct next reasoning steps. Each step should be a clear, concise statement that advances the solution.
Output as a numbered list, one per line."""
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature
        )
        content = response.choices[0].message.content
        # Parse numbered list
        branches = []
        for line in content.split('\n'):
            if re.match(r'\d+\.', line.strip()):
                branches.append(line.strip()[line.strip().find('.')+1:].strip())
        return branches[:n]

    def _evaluate_branch(self, question: str, thought: str) -> float:
        prompt = f"""Rate the following reasoning for solving the math problem on a scale of 0 to 1, where 1 means likely correct and 0 means likely wrong.
Problem: {question}
Reasoning: {thought}
Return just a number (e.g., 0.8)."""
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0
        )
        content = response.choices[0].message.content
        try:
            score = float(re.search(r'(\d+\.?\d*)', content).group(1))
            return min(1.0, max(0.0, score))
        except:
            return 0.5

    def _derive_final_answer(self, question: str, thought: str) -> str:
        prompt = f"""Given the problem: {question}
And the reasoning: {thought}
What is the final numeric answer? Return just the number, no extra text."""
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0
        )
        content = response.choices[0].message.content
        # Extract number
        match = re.search(r'(\d+\.?\d*)', content)
        return match.group(1) if match else "0"