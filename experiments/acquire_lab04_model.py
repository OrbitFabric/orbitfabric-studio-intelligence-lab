"""Explicit download step for the pinned public model, separate from inference."""
import argparse
from pathlib import Path
from urllib.request import urlretrieve

from orbitfabric_intelligence.neural_ranker import MODEL_FILES, MODEL_ID, REVISION


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    for path in MODEL_FILES:
        target = args.directory / path
        target.parent.mkdir(parents=True, exist_ok=True)
        urlretrieve(f"https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/{path}", target)


if __name__ == "__main__":
    main()
