"""
🚀 Graha Cafe — Knowledge Base Ingestion Pipeline
===================================================

Scans `pipeline-data/` for .png, .jpg, .jpeg, .md files,
processes them through the RAG engine, and stores embeddings in Supabase pgvector.

Features:
  • Vision LLM OCR for images (png/jpg)
  • Smart chunking for markdown documents
  • Content-hash deduplication (skip already-ingested files)
  • Detailed progress & summary reporting

Usage:
    cd backend
    python -m pipeline.ingest           # Incremental (skip cached)
    python -m pipeline.ingest --force   # Re-ingest everything
    python -m pipeline.ingest --dry-run # Preview without ingesting
"""

import asyncio
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Fix Windows console encoding for emoji output
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ──────────────────────────────────────────────────────────
# Ensure backend/ is on sys.path for sibling package imports
# ──────────────────────────────────────────────────────────
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from services.rag_engine import process_document  # noqa: E402

# ──────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────
PIPELINE_DATA_DIR = BACKEND_DIR / "pipeline-data"
CACHE_FILE = PIPELINE_DATA_DIR / ".ingested_cache.json"
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".md"}


# ──────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────
def _hash(filepath: Path) -> str:
    """MD5 hash of file content for deduplication."""
    h = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_cache() -> dict:
    """Load previously ingested file hashes."""
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def _save_cache(cache: dict) -> None:
    """Persist dedup cache to disk."""
    CACHE_FILE.write_text(
        json.dumps(cache, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _discover() -> list[Path]:
    """Collect all supported files from pipeline-data/, sorted."""
    if not PIPELINE_DATA_DIR.exists():
        PIPELINE_DATA_DIR.mkdir(parents=True, exist_ok=True)
        return []
    files = []
    for ext in SUPPORTED_EXTENSIONS:
        files.extend(PIPELINE_DATA_DIR.rglob(f"*{ext}"))
    # Exclude hidden/cache files
    files = [f for f in files if not f.name.startswith(".")]
    return sorted(files)


def _size_str(path: Path) -> str:
    """Human-readable file size."""
    size = path.stat().st_size
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.1f} MB"


def _ext_emoji(ext: str) -> str:
    return {"md": "📝", "png": "🖼️", "jpg": "🖼️", "jpeg": "🖼️"}.get(ext, "📄")


# ──────────────────────────────────────────────────────────
# Core Pipeline
# ──────────────────────────────────────────────────────────
async def ingest_single(filepath: Path) -> tuple[str, int, float]:
    """
    Ingest one file → returns (status, chunk_count, elapsed_secs).
    """
    t0 = time.perf_counter()
    try:
        content = filepath.read_bytes()
        chunks = await process_document(content, filepath.name)
        return "ok", chunks, time.perf_counter() - t0
    except Exception as exc:
        return f"error: {exc}", 0, time.perf_counter() - t0


async def run_pipeline(*, force: bool = False, dry_run: bool = False) -> dict:
    """
    Main orchestrator.

    Returns summary dict:
      { total, processed, skipped, errors, total_chunks, elapsed }
    """
    print()
    print("=" * 62)
    print("  🚀  GRAHA CAFE — Knowledge Base Ingestion Pipeline")
    print("=" * 62)
    print(f"  📂  Source   : {PIPELINE_DATA_DIR}")
    mode = "DRY-RUN" if dry_run else ("FORCE" if force else "Incremental")
    print(f"  🔄  Mode     : {mode}")
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"  📅  Started  : {ts}")
    print("-" * 62)

    # ── Discover ──────────────────────────────────────────
    files = _discover()
    if not files:
        print("\n  ⚠️  No supported files found in pipeline-data/")
        print(f"     Supported extensions: {', '.join(sorted(SUPPORTED_EXTENSIONS))}")
        print("     Add .md / .png / .jpg files and run again.\n")
        return {"total": 0, "processed": 0, "skipped": 0, "errors": 0, "total_chunks": 0}

    print(f"\n  📋  Found {len(files)} file(s):\n")
    for f in files:
        ext = f.suffix.lstrip(".")
        print(f"      {_ext_emoji(ext)}  {f.name}  ({_size_str(f)})")

    if dry_run:
        print("\n  🏁  Dry-run complete — no files were ingested.\n")
        return {"total": len(files), "processed": 0, "skipped": 0, "errors": 0, "total_chunks": 0}

    # ── Load cache ────────────────────────────────────────
    cache = {} if force else _load_cache()

    # ── Process ───────────────────────────────────────────
    total_chunks = 0
    skipped = 0
    errors = 0
    processed = 0

    print(f"\n  {'─' * 56}")
    print("  ⚙️   Processing files...")
    print(f"  {'─' * 56}\n")

    for idx, fp in enumerate(files, 1):
        tag = f"[{idx}/{len(files)}]"
        file_hash = _hash(fp)

        # Dedup check
        if not force and fp.name in cache and cache[fp.name] == file_hash:
            print(f"    {tag}  ⏭️   {fp.name}  (cached, skipping)")
            skipped += 1
            continue

        ext = fp.suffix.lstrip(".")
        print(f"    {tag}  {_ext_emoji(ext)}  {fp.name} ...", end="  ", flush=True)

        status, chunks, elapsed = await ingest_single(fp)

        if status == "ok":
            total_chunks += chunks
            processed += 1
            cache[fp.name] = file_hash
            print(f"✅  {chunks} chunk(s)  ({elapsed:.1f}s)")
        else:
            errors += 1
            print(f"❌  {status}  ({elapsed:.1f}s)")

    # ── Save cache ────────────────────────────────────────
    _save_cache(cache)

    # ── Summary ───────────────────────────────────────────
    print(f"\n  {'=' * 56}")
    print("  📊  PIPELINE SUMMARY")
    print(f"  {'=' * 56}")
    print(f"    Total files      : {len(files)}")
    print(f"    Processed        : {processed}")
    print(f"    Skipped (cached) : {skipped}")
    print(f"    Errors           : {errors}")
    print(f"    Total chunks     : {total_chunks}")
    print(f"  {'=' * 56}")

    if errors:
        print("\n  ⚠️  Some files failed. Review errors above.")
    else:
        print("\n  ✅  Pipeline completed successfully!")
    print()

    return {
        "total": len(files),
        "processed": processed,
        "skipped": skipped,
        "errors": errors,
        "total_chunks": total_chunks,
    }


# ──────────────────────────────────────────────────────────
# CLI Entry-point
# ──────────────────────────────────────────────────────────
def main():
    force = "--force" in sys.argv
    dry_run = "--dry-run" in sys.argv
    asyncio.run(run_pipeline(force=force, dry_run=dry_run))


if __name__ == "__main__":
    main()
