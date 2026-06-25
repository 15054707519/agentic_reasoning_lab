import json
import os

CACHE_FILE = "gsm8k_test.jsonl"

def load_gsm8k_testset(n: int = 30):
    if not os.path.exists(CACHE_FILE):
        raise FileNotFoundError(f"{CACHE_FILE} not found. Please run download_gsm8k.py first.")
    
    examples = []
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            question = data["question"]
            answer = data["answer"].split("#### ")[-1].strip()
            examples.append({"question": question, "answer": answer})
            if len(examples) >= n:
                break
    return examples