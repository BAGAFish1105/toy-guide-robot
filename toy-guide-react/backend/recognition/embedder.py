from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor


BACKEND_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = BACKEND_DIR / "models" / "siglip-base-patch16-224"
MODEL_NAME = os.getenv("SIGLIP_MODEL_PATH", str(DEFAULT_MODEL_PATH))
PROCESSOR_FILES = (
    "config.json",
    "preprocessor_config.json",
    "special_tokens_map.json",
    "spiece.model",
    "tokenizer.json",
    "tokenizer_config.json",
)


def _processor_path(model_path: Path) -> Path:
    """Work around SentencePiece's inability to open non-ASCII paths on Windows."""
    try:
        str(model_path).encode("ascii")
        return model_path
    except UnicodeEncodeError:
        cache_root = Path(os.getenv("LOCALAPPDATA", tempfile.gettempdir()))
        processor_dir = cache_root / "toy-guide-robot" / "siglip-processor"
        processor_dir.mkdir(parents=True, exist_ok=True)
        for filename in PROCESSOR_FILES:
            source = model_path / filename
            if not source.is_file():
                raise FileNotFoundError(f"Local SigLIP processor file is missing: {source}")
            destination = processor_dir / filename
            if not destination.is_file() or destination.stat().st_size != source.stat().st_size:
                shutil.copy2(source, destination)
        return processor_dir


class SiglipEmbedder:
    """Lazy-friendly image embedder shared by indexing and API inference."""

    def __init__(self, model_name: str | Path = MODEL_NAME) -> None:
        self.model_path = Path(model_name).expanduser().resolve()
        if not self.model_path.is_dir():
            raise FileNotFoundError(
                f"Local SigLIP model directory does not exist: {self.model_path}. "
                "Set SIGLIP_MODEL_PATH to a complete local model directory."
            )
        weights_path = self.model_path / "model.safetensors"
        if not weights_path.is_file():
            raise FileNotFoundError(
                f"Local SigLIP safetensors weights are missing: {weights_path}"
            )
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.processor_path = _processor_path(self.model_path)
        self.processor = AutoProcessor.from_pretrained(
            self.processor_path,
            local_files_only=True,
            use_fast=False,
        )
        self.model = AutoModel.from_pretrained(
            self.model_path,
            local_files_only=True,
            use_safetensors=True,
        ).to(self.device).eval()

    @torch.inference_mode()
    def embed(self, images: Iterable[Image.Image], batch_size: int = 16) -> np.ndarray:
        items = [image.convert("RGB") for image in images]
        if not items:
            return np.empty((0, 0), dtype=np.float32)

        batches: list[np.ndarray] = []
        for start in range(0, len(items), batch_size):
            batch = items[start : start + batch_size]
            inputs = self.processor(images=batch, return_tensors="pt")
            inputs = {key: value.to(self.device) for key, value in inputs.items()}
            vectors = self.model.get_image_features(**inputs)
            vectors = torch.nn.functional.normalize(vectors, p=2, dim=-1)
            batches.append(vectors.cpu().float().numpy())
        return np.concatenate(batches, axis=0)
