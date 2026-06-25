import openai
import re
from .base import Strategy
from typing import Dict, Any
from config import OLLAMA_BASE_URL, MODEL_NAME
from tools.calculator import calculator

client = openai.OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",
)

class ReActStrategy(Strategy):
    def __init__(self, max_steps: int = 8, temperature: float = 0.0):
        self.max_steps = max_steps
        self.temperature = temperature

    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        question = problem["question"]
        context = f"Question: {question}\n"
        trace = []
        
        for step in range(self.max_steps):
            prompt = self._build_prompt(context)
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature
            )
            output = response.choices[0].message.content
            trace.append(output)
            
            thought = self._extract_thought(output)
            action = self._extract_action(output)
            
            if thought:
                context += f"Thought {step+1}: {thought}\n"
            if action:
                result = self._execute_action(action)
                context += f"Action {step+1}: {action}\nObservation: {result}\n"
            else:
                final = self._extract_final_answer(output)
                if final:
                    return {"answer": final, "trace": trace}
                else:
                    continue
        
        final = self._extract_final_answer(trace[-1] if trace else "")
        return {"answer": final if final else "0", "trace": trace}

    def _build_prompt(self, context: str) -> str:
        return f"""Solve the math problem step by step.

If you need to calculate something, write:
Action: calc[2+2]
Or simply:
Action: 2+2

Rules:
- Write "Thought:" before each reasoning step.
- Write "Action:" before each calculation.
- After calculation, the result will be shown.
- Write "Final Answer: <number>" when done.

Current context:
{context}

Now continue:"""

    def _extract_thought(self, text: str) -> str:
        match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else ""

    def _extract_action(self, text: str) -> str:
        patterns = [
            r"Action:\s*calc\[(.*?)\]",
            r"Action:\s*(.*?)(?=\n|$)",
            r"calc\[(.*?)\]",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                expr = match.group(1).strip()
                if expr and not expr.lower().startswith("final"):
                    return expr
        return ""

    def _execute_action(self, action: str) -> str:
        try:
            result = calculator(action)
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    def _extract_final_answer(self, text: str) -> str:
        patterns = [
            r"Final Answer:\s*\$?([\d.]+)",
            r"Answer:\s*\$?([\d.]+)",
            r"final answer is\s*\$?([\d.]+)",
            r"= \$?([\d.]+)",
            r"\$?([\d.]+)"
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""