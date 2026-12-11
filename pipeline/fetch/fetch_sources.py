#!/usr/bin/env python3
# Copyright 2026 Paul Zedeck
# SPDX-License-Identifier: Apache-2.0
"""Fetch PolicyForge root-evidence PDFs and record their provenance.

For every corpus/**/manifest.json, downloads each root_evidence artifact whose
status is pending_fetch, saves it beside the manifest, and writes back the
SHA-256, size, retrieval time (UTC), final URL and Last-Modified header.

  python3 pipeline/fetch/fetch_sources.py            # fetch pending sources
  python3 pipeline/fetch/fetch_sources.py --verify   # re-hash committed PDFs
  python3 pipeline/fetch/fetch_sources.py --dry-run  # list what would be fetched

Standard library only. Only https URLs on govinfo.gov are fetched, and a
response that is not a PDF is rejected rather than saved.
"""
import argparse
import datetime
import hashlib
import json
import pathlib
import sys
import urllib.parse
import urllib.request

ALLOWED_HOSTS = {"www.govinfo.gov", "govinfo.gov"}
USER_AGENT = "PolicyForge-research-fetch/0.1 (+https://github.com/IronCloudForge/policyforge)"
REPO = pathlib.Path(__file__).resolve().parents[2]


def host_ok(url):
    u = urllib.parse.urlsplit(url)
    return u.scheme == "https" and u.hostname in ALLOWED_HOSTS


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp:
        final_url = resp.geturl()
        if not host_ok(final_url):
            raise ValueError(f"redirected off the allowed hosts: {final_url}")
        body = resp.read()
        return body, final_url, resp.headers.get("Last-Modified")


def save_manifest(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    failures = 0
    for mpath in sorted((REPO / "corpus").rglob("manifest.json")):
        data = json.loads(mpath.read_text(encoding="utf-8"))
        changed = False
        for art in data.get("source_artifacts", []):
            local = mpath.parent / art["local_path"]
            rel = local.relative_to(REPO)
            if not args.verify and art.get("role") != "root_evidence":
                continue  # eCFR pulls are made by ecfr_pull.py; --verify checks them too
            if args.verify:
                if art.get("status") != "fetched":
                    print(f"PENDING  {rel}")
                    continue
                ok = local.exists() and sha256_file(local) == art["sha256"]
                print(f"{'OK      ' if ok else 'MISMATCH'} {rel}")
                failures += not ok
                continue
            if art.get("status") == "fetched":
                continue
            if not host_ok(art["url"]):
                print(f"SKIP     {rel}: host not allowed: {art['url']}")
                failures += 1
                continue
            if args.dry_run:
                print(f"WOULD    {rel} <- {art['url']}")
                continue
            try:
                body, final_url, last_mod = fetch(art["url"])
                if not body.startswith(b"%PDF-"):
                    raise ValueError("response is not a PDF")
            except Exception as exc:  # report and continue with the rest
                print(f"FAIL     {rel}: {exc}")
                failures += 1
                continue
            local.write_bytes(body)
            art.update({
                "final_url": final_url,
                "sha256": hashlib.sha256(body).hexdigest(),
                "bytes": len(body),
                "retrieved_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "http_last_modified": last_mod,
                "status": "fetched",
            })
            changed = True
            print(f"FETCHED  {rel} {art['sha256'][:12]} {len(body)} bytes")
        if changed:
            save_manifest(mpath, data)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
