import openai
import re
from config import OLLAMA_BASE_URL, MODEL_NAME

client = openai.OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",
)

def llm_judge(question: str, prediction: str, ground_truth: str) -> bool:
    prompt = f"""Question: {question}
Predicted answer: {prediction}
True answer: {ground_truth}
Is the predicted answer correct (numerically equivalent)? Answer only 'yes' or 'no'."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0
    )
    content = response.choices[0].message.content.lower()
    return "yes" in content

def judge_agreement(questions: list, predictions: list, truths: list, human_labels: list) -> float:
    """
    human_labels: list of booleans (True/False) indicating human judgment
    """
    judge_labels = []
    for q, pred, gt in zip(questions, predictions, truths):
        judge_labels.append(llm_judge(q, pred, gt))
    correct = sum(1 for j, h in zip(judge_labels, human_labels) if j == h)
    return correct / len(human_labels)