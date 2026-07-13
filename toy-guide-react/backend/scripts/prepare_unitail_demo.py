from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from collections import defaultdict
from pathlib import Path, PurePosixPath


GALLERY_MARKER = "unitail-ocr/gallery/"
VAL_MARKER = "unitail-ocr/val_suite/product matching task/"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def normalize(name: str) -> str:
    return name.replace("\\", "/").lstrip("./")


def find_member(names: list[str], suffix: str) -> str:
    matches = [name for name in names if normalize(name).endswith(suffix)]
    if not matches:
        raise FileNotFoundError(f"Missing {suffix} in ZIP")
    return min(matches, key=len)


def parse_labels(content: str) -> list[tuple[str, str]]:
    rows = []
    for raw in content.splitlines():
        line = raw.strip().lstrip("\ufeff")
        if not line:
            continue
        parts = line.replace("\t", " ").split()
        if len(parts) < 2:
            continue
        path, label = " ".join(parts[:-1]), parts[-1]
        rows.append((normalize(path), label))
    return rows


def resolve_image(names: list[str], base_member: str, listed_path: str) -> str:
    lookup = {normalize(name): name for name in names}
    base = str(PurePosixPath(normalize(base_member)).parent)
    filename = PurePosixPath(listed_path).name
    candidates = [
        normalize(listed_path),
        normalize(f"{base}/{listed_path}"),
        normalize(f"{base}/imgs/{filename}"),
    ]
    for candidate in candidates:
        if candidate in lookup:
            return lookup[candidate]
    suffix_matches = [name for key, name in lookup.items() if key.endswith(f"/imgs/{filename}")]
    if len(suffix_matches) == 1:
        return suffix_matches[0]
    raise FileNotFoundError(f"Cannot resolve image listed as {listed_path}")


def safe_name(label: str, member: str) -> str:
    name = PurePosixPath(normalize(member)).name
    return f"{label.zfill(4)}_{name}" if not name.startswith(label.zfill(4)) else name


def prepare(zip_path: Path, output: Path, class_count: int = 30, max_queries: int = 8) -> None:
    if output.exists():
        shutil.rmtree(output)
    (output / "gallery").mkdir(parents=True)
    (output / "queries").mkdir()

    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        gallery_labels_file = find_member(names, GALLERY_MARKER + "class_label.txt")
        val_labels_file = find_member(names, VAL_MARKER + "class_label.txt")
        gallery_rows = parse_labels(archive.read(gallery_labels_file).decode("utf-8-sig"))
        val_rows = parse_labels(archive.read(val_labels_file).decode("utf-8-sig"))

        gallery_by_label: dict[str, str] = {}
        for path, label in gallery_rows:
            gallery_by_label.setdefault(label, resolve_image(names, gallery_labels_file, path))
        queries_by_label: dict[str, list[str]] = defaultdict(list)
        for path, label in val_rows:
            queries_by_label[label].append(resolve_image(names, val_labels_file, path))

        eligible = sorted(
            (label for label, images in queries_by_label.items() if len(images) >= 5 and label in gallery_by_label),
            key=lambda value: (int(value) if value.isdigit() else float("inf"), value),
        )[:class_count]
        if len(eligible) < class_count:
            raise RuntimeError(f"Only {len(eligible)} classes have a gallery image and at least 5 queries")

        catalog = []
        for label in eligible:
            display_label = label.zfill(4)
            gallery_member = gallery_by_label[label]
            gallery_name = safe_name(label, gallery_member)
            gallery_relative = Path("gallery") / gallery_name
            (output / gallery_relative).write_bytes(archive.read(gallery_member))

            query_dir = output / "queries" / display_label
            query_dir.mkdir()
            query_files = []
            for member in sorted(queries_by_label[label])[:max_queries]:
                filename = PurePosixPath(normalize(member)).name
                destination = query_dir / filename
                destination.write_bytes(archive.read(member))
                query_files.append(destination.relative_to(output).as_posix())
            catalog.append({
                "label": label,
                "name": f"Unitail公开商品 #{display_label}",
                "gallery_file": gallery_relative.as_posix(),
                "query_files": query_files,
            })

    (output / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared {len(catalog)} classes and {sum(len(x['query_files']) for x in catalog)} queries in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("zip_path", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parents[1] / "data" / "unitail_demo")
    args = parser.parse_args()
    prepare(args.zip_path.resolve(), args.output.resolve())
