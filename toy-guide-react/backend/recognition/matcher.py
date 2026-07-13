from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
from PIL import Image

from .embedder import SiglipEmbedder


class UnitailMatcher:
    def __init__(self, data_dir: Path, uncertain_margin: float = 0.03) -> None:
        self.data_dir = Path(data_dir)
        self.uncertain_margin = uncertain_margin
        self.unknown_score = float(os.getenv("VISION_UNKNOWN_SCORE", "0.2"))
        self.catalog_path = self.data_dir / "catalog.json"
        self.index_path = self.data_dir / "gallery_index.npz"
        self._embedder: SiglipEmbedder | None = None
        self._catalog: list[dict] | None = None
        self._vectors: np.ndarray | None = None
        self._labels: list[str] | None = None

    @property
    def ready(self) -> bool:
        return self.catalog_path.is_file() and self.index_path.is_file()

    def _load(self) -> None:
        if not self.ready:
            raise RuntimeError("Unitail demo catalog/index is not ready. Run the prepare and build scripts first.")
        if self._catalog is None:
            self._catalog = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        if self._vectors is None:
            with np.load(self.index_path, allow_pickle=False) as index:
                self._vectors = index["vectors"].astype(np.float32)
                self._labels = [str(label) for label in index["labels"].tolist()]
        if self._embedder is None:
            self._embedder = SiglipEmbedder()

    def match(self, image: Image.Image, top_k: int = 3) -> dict:
        started_at = time.perf_counter()
        self._load()
        assert self._embedder is not None and self._vectors is not None
        assert self._labels is not None and self._catalog is not None

        query = self._embedder.embed([image])[0]
        scores = self._vectors @ query
        order = np.argsort(scores)[::-1][: min(top_k, len(scores))]
        by_label = {str(item["label"]): item for item in self._catalog}
        candidates = []
        for index in order:
            label = self._labels[int(index)]
            item = by_label[label]
            candidates.append({
                "label": label,
                "name": item["name"],
                "score": round(float(scores[index]), 6),
                "gallery_image_url": f"/unitail-data/{item['gallery_file']}",
            })
        margin = float(scores[order[0]] - scores[order[1]]) if len(order) > 1 else 1.0
        top_score = float(scores[order[0]])
        if top_score < self.unknown_score:
            status = "unknown"
        elif margin >= self.uncertain_margin:
            status = "matched"
        else:
            status = "uncertain"
        return {
            "status": status,
            "backend": "siglip",
            "margin": round(margin, 6),
            "inference_ms": round((time.perf_counter() - started_at) * 1000),
            "candidates": candidates,
        }
