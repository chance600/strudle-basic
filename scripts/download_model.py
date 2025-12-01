import os
import sys
from huggingface_hub import snapshot_download

def download_model():
    token = os.environ.get("HUGGINGFACE_HUB_TOKEN")
    if not token:
        print("Error: HUGGINGFACE_HUB_TOKEN not found in environment.")
        print("Please run: export HUGGINGFACE_HUB_TOKEN='your_token_here'")
        sys.exit(1)

    model_id = "mistralai/Mistral-7B-Instruct-v0.2"
    local_dir = "data/models/base"
    
    print(f"Downloading {model_id} to {local_dir}...")
    try:
        snapshot_download(
            repo_id=model_id,
            local_dir=local_dir,
            local_dir_use_symlinks=False,
            token=token
        )
        print("download_ok")
    except Exception as e:
        print(f"Download failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    download_model()
