"""Download the official LogHub BGL / HDFS 2k raw log samples for local use.

The AgentGuard public repository intentionally does NOT redistribute the LogHub
BGL/HDFS raw logs or derived JSONL files. This script fetches the raw 2k samples
from the official logpai/loghub repository and verifies their SHA-256 checksums.
Run the conversion scripts afterwards to produce local derived JSONL files.

Examples:
    python scripts/download_loghub_data.py
    python scripts/download_loghub_data.py --dataset BGL
    python scripts/download_loghub_data.py --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

from _bootstrap import ROOT

# Official LogHub (logpai/loghub) raw sample URLs and pinned SHA-256 checksums.
# BGL: BlueGene/L supercomputer logs (Oliner & Stearley, DSN 2007).
# HDFS: Hadoop HDFS logs (Xu et al., SOSP 2009).
# The datasets are provided by LogHub for research or academic work only; this
# repository does not bundle them.
DATASETS = {
    "BGL": {
        "filename": "BGL_2k.log",
        "url": "https://raw.githubusercontent.com/logpai/loghub/master/BGL/BGL_2k.log",
        "sha256": "2A819EA540909DB682005C9CF948387A40729B5C2E9F19D430E29CE704825496",
        "note": "Loghub BGL_2k public research sample (BlueGene/L)",
    },
    "HDFS": {
        "filename": "HDFS_2k.log",
        "url": "https://raw.githubusercontent.com/logpai/loghub/master/HDFS/HDFS_2k.log",
        "sha256": "7C967000980C086ED55FA6544BA4F05FE66D44622795E890C68CAF8BBB635035",
        "note": "Loghub HDFS_2k public research sample (Hadoop HDFS)",
    },
}

DEFAULT_OUTPUT_DIR = ROOT / "data" / "downloaded_loghub"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def download_dataset(name: str, output_dir: Path, dry_run: bool = False) -> Path:
    info = DATASETS[name]
    target = output_dir / info["filename"]
    if dry_run:
        print(f"[dry-run] would download {name}: {info['url']}")
        print(f"[dry-run] would save to: {target}")
        print(f"[dry-run] expected sha256: {info['sha256']}")
        return target
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(info["url"], timeout=60) as response:
            data = response.read()
    except Exception as exc:  # network / HTTP errors
        raise RuntimeError(
            f"Failed to download {name} from {info['url']}: {exc}"
        ) from exc
    actual = hashlib.sha256(data).hexdigest().upper()
    if actual != info["sha256"]:
        raise RuntimeError(
            f"SHA-256 mismatch for {name}: expected {info['sha256']}, got {actual}. "
            "The upstream file may have changed; verify the official source and "
            "update the pinned hash in this script if needed."
        )
    target.write_bytes(data)
    print(f"Downloaded {name}: {target} ({len(data)} bytes, sha256 {actual})")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Download the official LogHub BGL/HDFS 2k raw log samples for local use. "
            "This repository does not redistribute these third-party files."
        ),
        epilog=(
            "License: the LogHub datasets are freely available for research or academic "
            "work. For any usage or distribution please refer to "
            "https://github.com/logpai/loghub and cite the LogHub paper (ISSRE 2023) "
            "plus the original BGL (DSN 2007) / HDFS (SOSP 2009) papers. See "
            "THIRD_PARTY_NOTICES.md for details."
        ),
    )
    parser.add_argument(
        "--dataset",
        choices=sorted(DATASETS),
        default="all",
        help="Dataset to download: BGL, HDFS, or all (default: all)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Local directory to save the raw logs (default: data/downloaded_loghub/)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the download plan and expected hashes without downloading",
    )
    args = parser.parse_args()

    selected = sorted(DATASETS) if args.dataset == "all" else [args.dataset]
    failures = []
    for name in selected:
        try:
            download_dataset(name, args.output_dir, dry_run=args.dry_run)
        except (RuntimeError, OSError) as exc:
            failures.append(str(exc))
            print(f"ERROR: {exc}", file=sys.stderr)
    if failures:
        raise SystemExit(1)

    if args.dry_run:
        print()
        print("Next steps after download:")
        print("  python scripts/convert_loghub_bgl.py data/downloaded_loghub/BGL_2k.log")
        print("  python scripts/convert_loghub_hdfs.py data/downloaded_loghub/HDFS_2k.log")


if __name__ == "__main__":
    main()
