import argparse
import json
import re
from pathlib import Path

# Strictly scoped to the bundled plugin directory (plugins/paper-diagram-drawing/)
PLUGIN_ROOT = Path(__file__).resolve().parents[3]


def words(value):
    return set(re.findall(r"[^\W_]+", value.casefold()))


def inside_plugin(path: Path) -> bool:
    try:
        path.resolve().relative_to(PLUGIN_ROOT)
        return True
    except ValueError:
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Find bundled reference diagrams and Python drawing scripts strictly inside the plugin folder."
    )
    parser.add_argument("--kind", default="", help="Preferred figure kind, e.g. model-anatomy.")
    parser.add_argument("--variant", default="", help="Preferred structural variant, e.g. multi-branch-fusion.")
    parser.add_argument("--query", default="", help="Keywords describing the content and layout.")
    parser.add_argument("--limit", type=int, default=6)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    references = PLUGIN_ROOT / "references"
    redrawn = PLUGIN_ROOT / "redrawn-figures"
    catalog = references / "catalog.json"
    if not catalog.is_file():
        parser.error(f"Bundled plugin reference catalog not found: {catalog}")

    query_words = words(args.query)
    candidates = []
    for entry in json.loads(catalog.read_text(encoding="utf-8")):
        folder = redrawn / entry["id"]
        script = folder / "draw.py"
        preview = folder / "fig.png"
        image = references / (entry.get("reference_image") or entry["image"])
        if not all(path.is_file() and inside_plugin(path) for path in (script, preview, image)):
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
            "reference_image": str(image.resolve()),
            "preview": str(preview.resolve()),
            "script": str(script.resolve()),
        }))

    candidates.sort(key=lambda item: (-item[0][0], -item[0][1], item[1]["id"]))
    print(json.dumps({
        "plugin_root": str(PLUGIN_ROOT),
        "eligible_count": len(candidates),
        "matches": [item for _, item in candidates[:args.limit]],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
