"""Kaggle discovery adapter for AMFE/MLO/DREAM.

Metadata is committed only after human review. Downloads stay in a local cache
and are never treated as observed data until provenance and PIT checks pass.
The adapter uses Kaggle's public REST API and standard-library HTTP only.
"""
from __future__ import annotations

import argparse, hashlib, json, os, re, urllib.error, urllib.request, zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "protocols" / "kaggle_catalog.json"
CACHE = ROOT / "data" / "external" / "kaggle"
SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

def _auth_headers() -> dict[str, str]:
    token = os.getenv("KAGGLE_API_TOKEN", "").strip()
    if token:
        return {"Authorization": f"Bearer {token}"}
    user, key = os.getenv("KAGGLE_USERNAME", "").strip(), os.getenv("KAGGLE_KEY", "").strip()
    if user and key:
        import base64
        encoded = base64.b64encode(f"{user}:{key}".encode()).decode()
        return {"Authorization": f"Basic {encoded}"}
    raise RuntimeError("Kaggle credentials unavailable: set KAGGLE_API_TOKEN or KAGGLE_USERNAME/KAGGLE_KEY")

def _request(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "AMFE-Kaggle-Adapter/1.0", **_auth_headers()})
    with urllib.request.urlopen(req, timeout=60) as response:
        if response.status != 200:
            raise RuntimeError(f"Kaggle HTTP {response.status}: {url}")
        return response.read()

def metadata(slug: str) -> dict:
    if not SLUG_RE.fullmatch(slug):
        raise ValueError("dataset slug must look like owner/dataset")
    return json.loads(_request("https://www.kaggle.com/api/v1/datasets/view/" + slug))

def catalog_record(slug: str, meta: dict) -> dict:
    return {
        "dataset_id": slug,
        "owner_slug": meta.get("creatorName") or slug.split("/", 1)[0],
        "dataset_version": meta.get("currentVersionNumber"),
        "title": meta.get("title", ""),
        "original_publisher": None,
        "upstream_url": None,
        "dataset_license": meta.get("licenseName"),
        "retrieved_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "sha256": None,
        "observation_period": None,
        "available_at": None,
        "vintage": "UNKNOWN",
        "pit_usable": False,
        "status": "CATALOGUED",
        "notes": "Kaggle metadata only; review lineage, licence, release timing and schema before use."
    }

def add(slug: str) -> dict:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    record = catalog_record(slug, metadata(slug))
    data["datasets"] = [x for x in data["datasets"] if x["dataset_id"] != slug] + [record]
    data["datasets"].sort(key=lambda x: x["dataset_id"])
    CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record

def validate(path: Path = CATALOG) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "AMFE-KAGGLE-CATALOG/1.0"
    assert data["admission"] is False and data["status"] == "RESEARCH_ONLY"
    ids = [row["dataset_id"] for row in data["datasets"]]
    assert ids == sorted(set(ids))
    for row in data["datasets"]:
        assert SLUG_RE.fullmatch(row["dataset_id"])
        if row.get("pit_usable"):
            assert row.get("available_at") and row.get("sha256") and row.get("vintage") != "UNKNOWN"
    print(f"valid Kaggle catalog: {len(ids)} datasets")

def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--add", metavar="OWNER/DATASET")
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args(argv)
    if args.add:
        print(json.dumps(add(args.add), ensure_ascii=False, indent=2))
    if args.validate or not args.add:
        validate()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
