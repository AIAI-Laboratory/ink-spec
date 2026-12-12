import argparse
import json
import re
from pathlib import Path


def words(value):
    return set(re.findall(r"[^\W_]+", value.casefold()))


def main():
    parser = argparse.ArgumentParser(description="Find local reference diagrams with reusable Python drawing scripts.")
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--kind", default="", help="Preferred figure kind, e.g. model-anatomy.")
    parser.add_argument("--variant", default="", help="Preferred structural variant, e.g. multi-branch-fusion.")
    parser.add_argument("--query", default="", help="Keywords describing the content and layout.")
    parser.add_argument("--limit", type=int, default=6)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    root = args.workspace.resolve()
    references = root / "references"
    catalog = references / "catalog.json"
    if not catalog.is_file():
        parser.error(f"Reference catalog not found: {catalog}")

    query_words = words(args.query)
    candidates = []
    for entry in json.loads(catalog.read_text(encoding="utf-8")):
        folder = root / "redrawn-figures" / entry["id"]
        script = folder / "draw.py"
        preview = folder / "fig.png"
        image = references / (entry.get("reference_image") or entry["image"])
        if not all(path.is_file() for path in (script, preview, image)):
            continue

        kinds = entry.get("kinds") or []
        variant = entry.get("variant") or ""
        terms = " ".join([
            entry.get("title") or "",
            " ".join(kinds),
            variant,
            entry.get("what") or "",
            " ".join(entry.get("tags") or []),
            " ".join(entry.get("objects") or []),
        ])
        kind_rank = 2 if kinds and args.kind == kinds[0] else int(args.kind in kinds)
        variant_rank = int(bool(args.variant) and args.variant == variant)
        keywords = sorted(query_words & words(terms))
        rank = (kind_rank + 2 * variant_rank, len(keywords))
        candidates.append((rank, {
            "id": entry["id"],
            "title": entry["title"],
            "kinds": kinds,
            "variant": variant,
            "matched_keywords": keywords,
            "reference_image": str(image),
            "preview": str(preview),
            "script": str(script),
        }))

    candidates.sort(key=lambda item: (-item[0][0], -item[0][1], item[1]["id"]))
    print(json.dumps({
        "eligible_count": len(candidates),
        "matches": [item for _, item in candidates[:args.limit]],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
