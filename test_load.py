from datasets import load_dataset
import os

os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

try:
    dataset = load_dataset("gsm8k", "main")
    test_data = dataset['test']
    
    print(f"Total test samples: {len(test_data)}")
    sample = test_data[0]
    print("Sample question:", sample["question"])
    print("Sample answer:", sample["answer"])
    print("LOAD SUCCESS")
except Exception as e:
    print("ERROR:", e)