from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BACKEND_DIR = Path(__file__).parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from recognition.embedder import SiglipEmbedder  # noqa: E402


def main() -> None:
    data_dir = BACKEND_DIR / "data" / "unitail_demo"
    catalog = json.loads((data_dir / "catalog.json").read_text(encoding="utf-8"))
    images = []
    for item in catalog:
        with Image.open(data_dir / item["gallery_file"]) as image:
            images.append(image.convert("RGB"))
    vectors = SiglipEmbedder().embed(images)
    np.savez_compressed(
        data_dir / "gallery_index.npz",
        vectors=vectors,
        labels=np.asarray([str(item["label"]) for item in catalog]),
    )
    print(f"Indexed {len(catalog)} gallery images: {vectors.shape}")


if __name__ == "__main__":
    main()
