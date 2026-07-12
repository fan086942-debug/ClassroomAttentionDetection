from pathlib import Path

import torch


def main():
    print(f"Project: {Path(__file__).resolve().parents[1]}")
    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        memory_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"GPU memory: {memory_gb:.1f} GB")


if __name__ == "__main__":
    main()
