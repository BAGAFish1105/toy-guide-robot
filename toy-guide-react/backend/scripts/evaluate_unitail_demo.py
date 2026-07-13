from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from PIL import Image

BACKEND_DIR = Path(__file__).parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from recognition.matcher import UnitailMatcher  # noqa: E402


def main() -> None:
    data_dir = BACKEND_DIR / "data" / "unitail_demo"
    catalog = json.loads((data_dir / "catalog.json").read_text(encoding="utf-8"))
    matcher = UnitailMatcher(data_dir)
    total = top1 = top3 = uncertain = 0
    elapsed = 0.0
    for item in catalog:
        for relative_path in item["query_files"]:
            # Evaluation deliberately uses val query files only, never gallery_file.
            with Image.open(data_dir / relative_path) as image:
                started = time.perf_counter()
                result = matcher.match(image.convert("RGB"))
                elapsed += time.perf_counter() - started
            labels = [candidate["label"] for candidate in result["candidates"]]
            total += 1
            uncertain += int(result["status"] == "uncertain")
            top1 += int(bool(labels) and labels[0] == str(item["label"]))
            top3 += int(str(item["label"]) in labels)
    if not total:
        raise RuntimeError("No val query images found")
    print(f"Queries: {total}")
    print(f"Top-1 Accuracy: {top1 / total:.4%}")
    print(f"Top-3 Accuracy: {top3 / total:.4%}")
    print(f"Uncertain: {uncertain}/{total} ({uncertain / total:.4%})")
    print(f"Average recognition time: {elapsed / total * 1000:.2f} ms/image")


if __name__ == "__main__":
    main()
