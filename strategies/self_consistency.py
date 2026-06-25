import openai
import re
from collections import Counter
from .base import Strategy
from typing import Dict, Any, List
from config import OLLAMA_BASE_URL, MODEL_NAME

client = openai.OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",
)

class SelfConsistencyStrategy(Strategy):
    def __init__(self, num_samples: int = 3, temperature: float = 0.7):
        self.num_samples = num_samples
        self.temperature = temperature

    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        question = problem["question"]
        answers = []
        for _ in range(self.num_samples):
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are a math problem solver. Think step by step and output the final numeric answer on the last line as 'Answer: <number>'."},
                    {"role": "user", "content": question}
                ],
                temperature=self.temperature
            )
            content = response.choices[0].message.content
            extracted = self._extract_answer(content)
            if extracted is not None:
                answers.append(extracted)
        final_answer = self._majority_vote(answers)
        return {"answer": final_answer, "trace": answers}

    def _extract_answer(self, text: str) -> str:
        match = re.search(r"Answer:\s*([\d.]+)", text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None

    def _majority_vote(self, answers: List[str]) -> str:
        if not answers:
            return "0"
        counter = Counter(answers)
        return counter.most_common(1)[0][0]