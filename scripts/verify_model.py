import sys
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

def verify():
    model_path = "data/models/base"
    print(f"Verifying model at {model_path}...")
    try:
        print("Loading tokenizer...")
        AutoTokenizer.from_pretrained(model_path)
        print("Loading model...")
        AutoModelForCausalLM.from_pretrained(model_path, torch_dtype=torch.float16, device_map="auto")
        print("model_ok")
    except Exception as e:
        print(f"Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    verify()
