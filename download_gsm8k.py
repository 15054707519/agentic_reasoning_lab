import requests
import os

def download_file(url, filename):
    print(f"Trying: {url}")
    try:
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            print(f"Successfully downloaded to {filename}")
            return True
        else:
            print(f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

sources = [
    "https://hf-mirror.com/datasets/gsm8k/resolve/main/test.jsonl",
    "https://raw.githubusercontent.com/iamansinha/GSM8K/master/grade_school_math/data/test.jsonl",
    "https://raw.githubusercontent.com/atlasnq/grade-school-math/main/data/test.jsonl"
]

for url in sources:
    if download_file(url, "gsm8k_test.jsonl"):
        break
else:
    print("All sources failed. Please manually download from:")
    print("https://github.com/iamansinha/GSM8K/blob/master/grade_school_math/data/test.jsonl")