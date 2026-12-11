#!/usr/bin/env python3
# Copyright 2026 Paul Zedeck
# SPDX-License-Identifier: Apache-2.0
"""Pull a point-in-time snapshot of one CFR part from the eCFR versioner API.

  python3 pipeline/fetch/ecfr_pull.py --title 14 --part 43            # pin to eCFR's up_to_date_as_of
  python3 pipeline/fetch/ecfr_pull.py --title 14 --part 43 --date 2026-11-23
  python3 pipeline/fetch/ecfr_pull.py --title 14 --part 43 --dry-run

Writes corpus/far/<title>-cfr-<part>/ecfr-<date>/ containing:
  part-<part>.xml     full XML of the part on that date   (versioner /full)
  versions.json       amendment history up to that date   (versioner /versions)
  ancestry.json       the part's place in the title        (versioner /ancestry)
  titles.json         eCFR currency dates at pull time     (versioner /titles)
  manifest.json       provenance: request URLs, SHA-256, bytes, retrieval time

Every pull is pinned to an explicit date and never to "current": eCFR text is
only claimed to be up to date as of the title's up_to_date_as_of date, so a
later date is refused. eCFR describes itself as authoritative but unofficial;
the annual CFR edition on govinfo stays the legal anchor and the two are
cross-checked in Phase 0. Standard library only; no API key is needed.
"""
import argparse
import datetime
import gzip
import hashlib
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://www.ecfr.gov/api/versioner/v1"
USER_AGENT = "PolicyForge-research-fetch/0.1 (+https://github.com/IronCloudForge/policyforge)"
REPO = pathlib.Path(__file__).resolve().parents[2]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url):
    """Return (body bytes, final URL, Last-Modified). Kept separate so tests can stub it.

    The /full endpoint answers 406 unless the request allows compression, so every
    request sends Accept-Encoding: gzip. The body is decompressed before it is
    hashed or saved, so the recorded SHA-256 is of the XML or JSON itself.
    """
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        final = resp.geturl()
        if urllib.parse.urlsplit(final).hostname != "www.ecfr.gov":
            raise ValueError(f"redirected off www.ecfr.gov: {final}")
        body = resp.read()
        encoding = (resp.headers.get("Content-Encoding") or "identity").strip().lower()
        if encoding == "gzip":
            body = gzip.decompress(body)
        elif encoding != "identity":
            raise ValueError(f"unexpected Content-Encoding {encoding!r} from {final}")
        return body, final, resp.headers.get("Last-Modified")


def url(path, **query):
    q = urllib.parse.urlencode(query, safe="[]")
    return f"{BASE}/{path}" + (f"?{q}" if q else "")


def title_dates(titles_body, title):
    for t in json.loads(titles_body)["titles"]:
        if int(t["number"]) == int(title):
            return {k: t.get(k) for k in ("up_to_date_as_of", "latest_amended_on", "latest_issue_date")}
    raise ValueError(f"title {title} not in titles.json")


def artifact(role, fmt, request_url, local_path, body, final_url, last_mod, retrieved_at):
    return {
        "role": role, "format": fmt, "url": request_url, "final_url": final_url, "url_verified": True,
        "local_path": local_path, "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
        "retrieved_at": retrieved_at, "http_last_modified": last_mod, "status": "fetched",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--title", type=int, default=14)
    ap.add_argument("--part", type=int, default=43)
    ap.add_argument("--date", help="point-in-time date YYYY-MM-DD; default: the title's up_to_date_as_of")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite an existing snapshot folder")
    args = ap.parse_args(argv)
    if args.date and not DATE_RE.match(args.date):
        ap.error("--date must be YYYY-MM-DD")

    t_url = url("titles.json")
    t_body, t_final, t_lm = get(t_url)
    t_time = now_utc()
    dates = title_dates(t_body, args.title)
    asof = dates["up_to_date_as_of"]
    date = args.date or asof
    if date > asof:
        print(f"refused: {date} is after eCFR's up_to_date_as_of for title {args.title} ({asof})", file=sys.stderr)
        return 2

    sel = {"part": str(args.part)}
    reqs = [
        ("working_source", "xml", url(f"full/{date}/title-{args.title}.xml", **sel), f"part-{args.part}.xml"),
        ("version_history", "json", url(f"versions/title-{args.title}.json", **{"issue_date[lte]": date}, **sel), "versions.json"),
        ("ancestry", "json", url(f"ancestry/{date}/title-{args.title}.json", **sel), "ancestry.json"),
    ]
    out = REPO / "corpus" / "far" / f"{args.title}-cfr-{args.part}" / f"ecfr-{date}"
    if args.dry_run:
        print(f"date {date} (up_to_date_as_of {asof}) -> {out.relative_to(REPO)}")
        for _, _, u, name in reqs:
            print(f"  {name:<14} <- {u}")
        return 0
    if out.exists() and not args.force:
        print(f"refused: {out.relative_to(REPO)} exists; pass --force to replace it", file=sys.stderr)
        return 2

    # Fetch everything before writing anything, so a failed request leaves no partial folder.
    arts, bodies = [], []
    for role, fmt, u, name in reqs:
        body, final, lm = get(u)
        if fmt == "xml" and not body.lstrip().startswith(b"<"):
            raise ValueError(f"{name}: response is not XML")
        if fmt == "json":
            json.loads(body)  # refuse to record a non-JSON body
        bodies.append((name, body))
        arts.append(artifact(role, fmt, u, name, body, final, lm, now_utc()))
        print(f"FETCHED  {name:<14} {arts[-1]['sha256'][:12]} {len(body)} bytes")
    out.mkdir(parents=True, exist_ok=True)
    for name, body in bodies:
        (out / name).write_bytes(body)
    (out / "titles.json").write_bytes(t_body)
    arts.append(artifact("currency_record", "json", t_url, "titles.json", t_body, t_final, t_lm, t_time))

    manifest = {
        "$schema": "../../../../schemas/source-manifest.schema.json",
        "id": f"{args.title}cfr-part{args.part}-ecfr-{date}",
        "title": f"{args.title} CFR Part {args.part}, eCFR point-in-time snapshot as of {date}",
        "document_class": "ecfr_point_in_time_part",
        "binding_status": "codified_regulation",
        "authority_note": "eCFR is an authoritative but unofficial editorial compilation. The annual CFR edition on govinfo is the legal anchor; differences are logged in Phase 0.",
        "identifiers": {"cfr_title": args.title, "cfr_part": args.part, "ecfr_point_in_time_date": date},
        "publication": {"publisher": "Office of the Federal Register (eCFR)"},
        "ecfr_currency": dates,
        "source_artifacts": arts,
        "cross_checks": [],
        "references": [],
        "known_issues": [],
        "metadata_verification": {"method": "eCFR versioner API v1", "checked_on": t_time[:10]},
        "derived_artifacts": [],
        "readiness": "unassessed",
        "snapshot": {"checked_on": t_time[:10], "monitored": False},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"WROTE    {(out / 'manifest.json').relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
