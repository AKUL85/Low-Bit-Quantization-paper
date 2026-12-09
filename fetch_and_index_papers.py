#!/usr/bin/env python3
"""Build an OA paper library in the working directory. Requires requests and Poppler.
Run: python3 fetch_and_index_papers.py --help
"""

import argparse
import concurrent.futures
import csv
import hashlib
import html
import itertools
import json
import os
import re
import subprocess
import tempfile
import threading
import time
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import requests

META = Path("metadata")
PAPERS = Path("papers")
CACHE = META / ".cache"
MD = Path("Low-Bit Weight Quantization and Membership Privacy_ Review, Gap Analysis, and Paper Plan.md")
PDF = Path("Quantization Membership Inference Privacy Audit.pdf")
ARX = r"\b((?:0[7-9]|[12][0-9])(?:0[1-9]|1[0-2])\.\d{4,5})(?:v\d+)?\b"
LOCK = threading.Lock()
NEXT = {}
ERRORS = []
UA = "QuantizationPrivacyBibliography/1.0 (academic literature indexing)"
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}


def flat(s):
    return " ".join((s or "").split())


def key(s):
    s = unicodedata.normalize("NFKD", html.unescape(s or "")).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", s))


def unique(items):
    return list(dict.fromkeys(x for x in items if x))


def json_text(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def dump(name, obj):
    write(META / name, json_text(obj).encode())


def as_csv(name, rows, columns):
    import io

    stream = io.StringIO(newline="")
    out = csv.DictWriter(stream, fieldnames=columns)
    out.writeheader()
    for row in rows:
        out.writerow(
            {
                k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                for k, v in row.items()
                if k in columns
            }
        )
    write(META / name, stream.getvalue().encode())


def throttle(host):
    delay = {"export.arxiv.org": 3.1, "arxiv.org": 1.05, "api.semanticscholar.org": 1.1}.get(host, 0.35)
    with LOCK:
        now = time.monotonic()
        start = max(now, NEXT.get(host, now))
        NEXT[host] = start + delay
    time.sleep(max(0, start - now))


def fetch(url, pdf=False):
    """Cache metadata only. Allow retries on temporary failures and respect Retry-After."""
    ck = CACHE / hashlib.sha256(url.encode()).hexdigest()
    if not pdf and ck.exists():
        return ck.read_bytes()
    oa_search = url.startswith("https://api.openalex.org/works?")
    budget_file = CACHE / "openalex-search-reset"
    if oa_search and budget_file.exists() and time.time() < float(budget_file.read_text()):
        raise ValueError("OpenAlex anonymous search budget exhausted until UTC reset")
    for attempt in range(3):
        throttle(urlsplit(url).hostname)
        try:
            with requests.get(url, headers={"User-Agent": UA}, timeout=(8, 35), stream=True) as r:
                if oa_search and r.status_code == 429 and "insufficient budget" in r.text.lower():
                    tomorrow = (datetime.now(UTC) + timedelta(days=1)).replace(
                        hour=0, minute=0, second=0, microsecond=0
                    )
                    write(budget_file, str(tomorrow.timestamp()).encode())
                    raise ValueError("OpenAlex anonymous search budget exhausted until UTC reset")
                r.raise_for_status()
                chunks = []
                size = 0
                for chunk in r.iter_content(1 << 17):
                    if pdf and not chunks and b"%PDF-" not in chunk[:1024]:
                        raise ValueError("response is not PDF")
                    size += len(chunk)
                    if size > (160 if pdf else 40) * 1024**2:
                        raise ValueError("response exceeds size limit")
                    chunks.append(chunk)
                data = b"".join(chunks)
                if pdf:
                    if b"%%EOF" not in data[-8192:]:
                        raise ValueError("missing PDF end marker")
                elif data.lstrip().startswith(b"<html") or not data:
                    raise ValueError("unexpected API response")
                else:
                    write(ck, data)
                return data
        except (requests.RequestException, ValueError) as ex:
            status = getattr(getattr(ex, "response", None), "status_code", None)
            if (
                isinstance(ex, ValueError)
                or (status and status not in (408, 429, 500, 502, 503, 504))
                or attempt == 2
            ):
                raise
            reply = getattr(ex, "response", None)
            wait = reply.headers.get("Retry-After", "") if reply is not None else ""
            if wait.isdigit() and int(wait) > 90:
                raise
            time.sleep(max(2**attempt, int(wait) if wait.isdigit() else 0))


def get_api(url, parser):
    try:
        return parser(fetch(url))
    except (requests.RequestException, ValueError, ET.ParseError) as ex:
        ERRORS.append({"url": url, "error": str(ex)})
        return None


def pdftext(path, first=False):
    args = ["pdftotext"] + (["-f", "1", "-l", "1"] if first else []) + [str(path), "-"]
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False)
    return proc.stdout.decode("utf-8", "replace") if proc.returncode == 0 else ""


def extract_inputs():
    md = MD.read_text()
    pdf = subprocess.check_output(["pdftotext", "-layout", str(PDF), "-"]).decode()
    md_body, md_refs = md.split("\n## Sources\n", 1)
    pdf_body, pdf_refs = pdf.split("Works cited\n", 1)
    refs = []
    for doc, bibliography in [("doc:plan", md_refs), ("doc:audit", pdf_refs)]:
        bibliography = bibliography.replace("\u200b", "").replace("\f", "\n")
        entries = re.split(r"(?m)^\s*(\d+)\.\s*", bibliography)[1:]
        for n, entry in zip(entries[::2], entries[1::2]):
            raw = entry.strip()
            m = re.search(r"https?://", raw)
            title = raw[: m.start()] if m else raw
            title = flat(title).replace("\\[", "[").replace("\\]", "]")
            title = title.removesuffix("](").removeprefix("[").strip(" ,<")
            url = "".join(raw[m.start() :].split()).rstrip(")>") if m else None
            refs.append(
                {"document": doc, "number": int(n), "label": title, "url": url, "raw_entry": raw}
            )
    return {"doc:plan": md_body, "doc:audit": pdf_body}, refs


def atom(params):
    query = "https://export.arxiv.org/api/query?" + urlencode(params)
    root = get_api(query, ET.fromstring)
    papers = []
    for e in root.findall("a:entry", NS) if root is not None else []:
        m = re.search(ARX, e.findtext("a:id", "", NS))
        if not m:
            continue
        a = m.group(1)
        papers.append(
            {
                "arxiv": a,
                "title": flat(e.findtext("a:title", "", NS)),
                "abstract": flat(e.findtext("a:summary", "", NS)),
                "authors": [flat(i.text) for i in e.findall("a:author/a:name", NS)],
                "year": int(e.findtext("a:published", "", NS)[:4]),
                "journal_ref": flat(e.findtext("x:journal_ref", "", NS)),
                "doi": flat(e.findtext("x:doi", "", NS)).lower(),
            }
        )
    return query, papers


def mapped(func, items, workers=3):
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(func, items))


def arxiv_stage(plan, args, bodies, refs):
    reasons = defaultdict(list)
    for doc, body in bodies.items():
        for a in sorted(set(re.findall(ARX, body))):
            reasons[a].append(doc + " body identifier")
    for ref in refs:
        if str(ref["number"]) in plan["exclude_refs"].get(ref["document"], {}):
            continue
        for a in re.findall(ARX, ref["url"] or ""):
            reasons[a].append(ref["document"] + " #" + str(ref["number"]))
    for a in plan["arxiv_seeds"] + args.arxiv:
        reasons[a].append("curated method or foundation")
    for doc, hints in plan["reference_hints"].items():
        for n, hint in hints.items():
            if re.fullmatch(ARX, hint):
                reasons[hint].append(f"{doc} #{n} version lookup")
    results, log = {}, []
    ids = sorted(reasons.keys() - set(plan.get("exclude_ids", [])))
    for i in range(0, len(ids), 30):
        batch = ids[i : i + 30]
        url, rows = atom({"id_list": ",".join(batch), "max_results": len(batch)})
        log.append(
            {
                "provider": "arXiv",
                "url": url,
                "requested_ids": batch,
                "returned_ids": [r["arxiv"] for r in rows],
            }
        )
        results.update((r["arxiv"], r) for r in rows)
    for q in plan["queries"] + args.query:
        url, rows = atom(
            {"search_query": q, "start": 0, "max_results": args.limit, "sortBy": "relevance"}
        )
        keep = []
        for r in rows:
            if r["arxiv"] in plan.get("exclude_ids", []):
                continue
            if q in plan["queries"] and not re.search(
                plan["search_title_filter"], r["title"], re.IGNORECASE
            ):
                continue
            a = r["arxiv"]
            reasons[a].append("arXiv query: " + q)
            results[a] = r
            keep.append(a)
        log.append(
            {
                "provider": "arXiv",
                "url": url,
                "query": q,
                "returned_ids": [r["arxiv"] for r in rows],
                "included_ids": keep,
            }
        )
    for a in sorted(set(ids) - results.keys()):
        url, rows = atom({"id_list": a})
        if rows:
            results[a] = rows[0]
        else:
            ERRORS.append({"identifier": a, "error": "local/seed identifier not resolved by arXiv"})
    return results, reasons, log


OA_FIELDS = "id,doi,title,authorships,publication_year,primary_location,locations,abstract_inverted_index,referenced_works,cited_by_count,type"


def clean_label(label):
    label = re.sub(r"^(?:\[?(?:PDF|\d{4}\.\d{4,5})\]?\s*)+", "", label, flags=re.IGNORECASE)
    label = re.split(
        r" (?:[-—|] (?:arXiv|alphaXiv|OpenReview|IJCAI|MDPI|ResearchGate|PMC|GitHub)|\.{3})",
        label,
        flags=re.IGNORECASE,
    )[0]
    return flat(label.strip(" []()"))


def align(q, title):
    """Only accept identical titles, punctuation variants, or a long verbatim prefix."""
    a, b = key(q), key(title)
    if not a or not b:
        return False
    return a == b or (len(a.split()) >= 6 and b.startswith(a + " "))


def inv_abstract(inv):
    return " ".join(
        w for _, w in sorted((i, w) for w, positions in (inv or {}).items() for i in positions)
    )


def surname(author):
    return key(author.split(",")[0] if "," in author else author.split()[-1])


def lookup(q):
    url = "https://api.openalex.org/works?" + urlencode(
        {
            "filter": "title.search:" + q.replace(",", " ").replace("|", " "),
            "per_page": 5,
            "select": OA_FIELDS,
        }
    )
    data = get_api(url, json.loads)
    rows = [w for w in (data or {}).get("results", []) if align(q, w.get("title"))]
    # A truncated source label can name more than one work. Leave it unresolved.
    if len({key(w["title"]) for w in rows}) > 1:
        rows = [w for w in rows if key(w["title"]) == key(q)]
    return q, rows


def crossref_lookup(q):
    url = "https://api.crossref.org/works?" + urlencode({"query.bibliographic": q, "rows": 3})
    data = get_api(url, json.loads)
    rows = [
        w
        for w in (data or {}).get("message", {}).get("items", [])
        if align(q, (w.get("title") or [""])[0])
    ]
    if len({key(w["title"][0]) for w in rows}) > 1:
        rows = [w for w in rows if key(q) == key(w["title"][0])]
    return q, rows[0] if rows else None


def oa_preprint(w):
    return (
        w["type"] == "preprint"
        or "arxiv" in str(w.get("doi")).lower()
        or "arxiv" in key(((w.get("primary_location") or {}).get("source") or {}).get("display_name"))
    )


def doi_record(doi):
    # OpenAlex singleton reads use the public identifier lookup endpoint.
    url = (
        "https://api.openalex.org/works/https://doi.org/" + doi + "?" + urlencode({"select": OA_FIELDS})
    )
    return doi, get_api(url, json.loads)


def doi_value(s):
    return re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s or "", flags=re.IGNORECASE).lower().strip()


def oa_content(w):
    loc = w.get("primary_location") or {}
    source = loc.get("source") or {}
    authors = [
        a["author"]["display_name"] for a in w["authorships"] if a.get("author", {}).get("display_name")
    ]
    return {
        "title": html.unescape(w["title"]),
        "authors": authors,
        "year": w["publication_year"],
        "venue": loc.get("raw_source_name") or source.get("display_name"),
        "doi": doi_value(w.get("doi")),
        "url": loc.get("landing_page_url") or w.get("doi") or w["id"],
        "abstract": inv_abstract(w.get("abstract_inverted_index")),
    }


def cr_content(w):
    date = w.get("published") or w.get("issued") or {}
    year = (date.get("date-parts") or [[None]])[0][0]
    return {
        "title": html.unescape(w["title"][0]),
        "authors": [
            flat(a.get("given", "") + " " + a.get("family", a.get("name", "")))
            for a in w.get("author", [])
        ],
        "year": year,
        "venue": next(iter(w.get("container-title", [])), None),
        "doi": doi_value(w["DOI"]),
        "url": w["URL"],
        "abstract": flat(html.unescape(re.sub("<[^>]+>", " ", w.get("abstract", "")))),
    }


def aggregate(a, oas, cr, plan, why):
    oas = sorted(
        {w["id"]: w for w in oas}.values(),
        key=lambda w: (oa_preprint(w), -(w.get("cited_by_count") or 0)),
    )
    ax = a.get("arxiv") if a else None
    ax_url = "https://arxiv.org/abs/" + ax if ax else None
    source = oa_content(oas[0]) if oas else (cr_content(cr) if cr else {})
    primary_published = bool((oas and not oa_preprint(oas[0])) or cr)
    paper = dict(source)
    if a:
        if not primary_published:
            paper.update(
                title=a["title"],
                authors=a["authors"],
                year=a["year"],
                venue=a["journal_ref"] or "arXiv",
                url=ax_url,
            )
        paper["abstract"] = paper.get("abstract") or a["abstract"]
    dois = unique(
        [doi_value(w.get("doi")) for w in oas]
        + [doi_value(cr["DOI"]) if cr else "", a.get("doi") if a else ""]
    )
    paper["doi"] = next(
        (d for d in dois if not d.startswith("10.48550/arxiv.")), next(iter(dois), None)
    )
    if ax in plan["publisher_records"]:
        paper["title"], paper["year"], paper["venue"], paper["url"] = plan["publisher_records"][ax]
        if "doi.org/" in paper["url"]:
            paper["doi"] = doi_value(paper["url"])
            dois = unique([paper["doi"]] + dois)
    if not ax:
        for w in oas:
            for loc in w.get("locations", []):
                u = loc.get("landing_page_url") or ""
                match = re.search(r"(?:arxiv\.org/abs/|10\.48550/arxiv\.)" + ARX, u, re.IGNORECASE)
                if match:
                    ax = match.group(1)
                    break
            if ax:
                break
    aliases = unique(
        [paper["title"], a["title"] if a else ""]
        + [w["title"] for w in oas]
        + plan["aliases"].get(ax, [])
    )
    identity = (
        "arxiv:" + ax
        if ax
        else ("doi:" + paper["doi"] if paper["doi"] else "openalex:" + oas[0]["id"].rsplit("/", 1)[-1])
    )
    candidates = ["https://arxiv.org/pdf/" + ax] if ax else []
    for w in oas:
        candidates.extend(
            loc["pdf_url"] for loc in w.get("locations", []) if loc.get("is_oa") and loc.get("pdf_url")
        )
    candidates.extend(plan.get("pdf_mirrors", {}).get(ax or paper["doi"] or paper["title"], []))
    paper.update(
        id=identity,
        arxiv_id=ax,
        preprint_year=a["year"] if a else None,
        title_variants=aliases,
        dois=dois,
        openalex_ids=[w["id"] for w in oas],
        pdf_candidates=unique(candidates),
        pdf_url=next(iter(candidates), None),
        references_openalex=sorted({u for w in oas for u in (w.get("referenced_works") or [])}),
        references_doi=sorted(
            {doi_value(r.get("DOI")) for r in (cr or {}).get("reference", []) if r.get("DOI")}
        ),
        cited_by_count_by_record={w["id"]: w.get("cited_by_count") for w in oas},
        discovery=sorted(set(why)),
        metadata_sources=unique(
            [ax_url, paper.get("url")] + [w["id"] for w in oas] + [cr["URL"] if cr else ""]
        ),
    )
    return paper


def resolve(plan, arxiv, reasons, refs, log):
    q_for_ax = {i: unique([a["title"]] + plan["aliases"].get(i, [])) for i, a in arxiv.items()}
    seed_titles = list(plan["titles"])
    ref_q = {}
    for r in refs:
        d, n = r["document"], str(r["number"])
        if n in plan["exclude_refs"].get(d, {}) or not r["url"]:
            continue
        h = plan["reference_hints"].get(d, {}).get(n)
        if not h and re.search(ARX, r["url"]):
            continue
        if h and re.fullmatch(ARX, h):
            continue
        q = h or clean_label(r["label"])
        if len(q.split()) >= 3:
            ref_q[(d, n)] = q
    qs = unique(
        seed_titles + list(ref_q.values()) + list(itertools.chain.from_iterable(q_for_ax.values()))
    )
    oa = dict(mapped(lookup, qs, 4))
    identifiers = {}
    for i, a in arxiv.items():
        ids = ["10.48550/arXiv." + i]
        if a.get("doi"):
            ids.append(a["doi"])
        published_url = plan["publisher_records"].get(i, ["", 0, "", ""])[3]
        if "doi.org/" in published_url:
            ids.append(doi_value(published_url))
        identifiers[i] = unique(ids)
    single = dict(mapped(doi_record, unique(itertools.chain.from_iterable(identifiers.values())), 4))
    log.append(
        {
            "provider": "OpenAlex",
            "mode": "exact DOI singleton",
            "queries": {d: w["id"] if w else None for d, w in single.items()},
        }
    )
    log.append(
        {
            "provider": "OpenAlex",
            "mode": "title.search, up to 5 per query; exact or unique long prefix",
            "queries": {q: [w["id"] for w in ws] for q, ws in oa.items()},
        }
    )
    need_cr = [
        q
        for q in unique(seed_titles + list(ref_q.values()))
        if not oa.get(q) and not any(align(q, a["title"]) for a in arxiv.values())
    ]
    cr = dict(mapped(crossref_lookup, need_cr, 3))
    log.append(
        {
            "provider": "Crossref",
            "mode": "bibliographic lookup, up to 3 per query",
            "queries": {q: w["DOI"] if w else None for q, w in cr.items()},
        }
    )
    papers = {}
    for i, a in arxiv.items():
        matches = [
            w
            for q in q_for_ax[i]
            for w in oa.get(q, [])
            if not w.get("authorships")
            or any(
                surname(a["authors"][0]) in key(y["author"]["display_name"]).split()
                for y in w["authorships"]
            )
        ]
        matches.extend(single[d] for d in identifiers[i] if single.get(d))
        p = aggregate(a, matches, None, plan, reasons[i])
        papers[p["id"]] = p
    for q in unique(seed_titles + list(ref_q.values())):
        ws = oa.get(q, [])
        x = cr.get(q)
        if not ws and not x:
            continue
        p = aggregate(None, ws, x, plan, ["title lookup: " + q])
        existing = next(
            (
                v
                for v in papers.values()
                if v["id"] == p["id"]
                or set(v["openalex_ids"]) & set(p["openalex_ids"])
                or set(map(key, v["title_variants"])) & set(map(key, p["title_variants"]))
                or set(v["dois"]) & set(p["dois"])
            ),
            None,
        )
        if existing:
            for field in (
                "title_variants",
                "discovery",
                "dois",
                "openalex_ids",
                "references_openalex",
                "references_doi",
                "pdf_candidates",
                "metadata_sources",
            ):
                existing[field] = unique(existing[field] + p[field])
            existing["cited_by_count_by_record"].update(p["cited_by_count_by_record"])
            if not existing.get("abstract"):
                existing["abstract"] = p["abstract"]
        else:
            papers[p["id"]] = p
    for extra in plan.get("primary_supplements", []):
        record = next(
            (
                p
                for p in papers.values()
                if p["id"] == extra["id"]
                or (extra.get("doi") and extra["doi"] in p["dois"])
                or key(extra["title"]) in map(key, p["title_variants"])
            ),
            None,
        )
        if record is None:
            record = {
                "id": extra["id"],
                "arxiv_id": None,
                "preprint_year": None,
                "doi": None,
                "dois": [],
                "openalex_ids": [],
                "references_openalex": [],
                "references_doi": [],
                "cited_by_count_by_record": {},
                "discovery": [],
                "metadata_sources": [],
                "pdf_candidates": [],
                "title_variants": [],
                "abstract": None,
            }
            papers[record["id"]] = record
        for k in ("title", "authors", "year", "venue", "abstract", "url", "doi"):
            if extra.get(k):
                record[k] = extra[k]
        record["dois"] = unique(record["dois"] + [record.get("doi")])
        record["discovery"] = unique(record["discovery"] + ["primary-source verification"])
        record["title_variants"] = unique(record["title_variants"] + [extra["title"]])
        record["metadata_sources"] = unique(record["metadata_sources"] + extra["sources"])
        record["pdf_candidates"] = unique(record["pdf_candidates"] + extra.get("pdf_candidates", []))
        record["pdf_url"] = next(iter(record["pdf_candidates"]), None)
    return list(papers.values()), ref_q


def annotate_inputs(papers, bodies, refs, plan):
    by_id = {p["id"]: p for p in papers}
    for r in refs:
        doc, n = r["document"], str(r["number"])
        issue = plan["exclude_refs"].get(doc, {}).get(n)
        r.update(paper_id=None, resolution=issue or "unresolved", match_basis=None)
        if issue or not r["url"]:
            continue
        m = re.search(ARX, r["url"])
        h = plan["reference_hints"].get(doc, {}).get(n)
        paper = by_id.get("arxiv:" + (m.group(1) if m else h or ""))
        basis = "link identifier" if m else "curated version match"
        if not paper:
            title = h or clean_label(r["label"])
            hits = [
                p
                for p in papers
                if any(align(title, t) for t in p["title_variants"])
                or r["url"] in p["metadata_sources"]
            ]
            if len(hits) == 1:
                paper = hits[0]
                basis = "title or publisher link" if not h else "curated title"
        if paper:
            r.update(paper_id=paper["id"], resolution="linked", match_basis=basis)
            u = r["url"]
            host = urlsplit(u).hostname or ""
            if (
                u.startswith("https://")
                and (
                    host.endswith((".edu", ".edu.au", ".ac.uk", ".ac.jp"))
                    or host
                    in {
                        "arxiv.org",
                        "proceedings.mlr.press",
                        "raw.githubusercontent.com",
                        "www.usenix.org",
                        "ijcai.org",
                        "www.ijcai.org",
                        "www.ndss-symposium.org",
                        "openreview.net",
                        "proceedings.neurips.cc",
                        "proceedings.iclr.cc",
                        "crysp.petsymposium.org",
                        "www.imo.universite-paris-saclay.fr",
                        "aclanthology.org",
                    }
                )
                and (re.search(r"\.pdf(?:\?|$)", u) or "/pdf?id=" in u)
            ):
                paper["pdf_candidates"] = unique(paper["pdf_candidates"] + [u])
    for p in papers:
        p["source_mentions"] = []
        for doc, body in bodies.items():
            nums = [r["number"] for r in refs if r["document"] == doc and r["paper_id"] == p["id"]]
            nbody = key(body)
            terms = [
                t
                for t in p["title_variants"]
                if len(key(t).split()) >= 4 and " " + key(t) + " " in " " + nbody + " "
            ]
            for cue, target in plan.get("body_mentions", {}).items():
                if re.search(cue, body, re.IGNORECASE) and (
                    p["arxiv_id"] == target or any(align(target, t) for t in p["title_variants"])
                ):
                    terms.append(re.search(cue, body, re.IGNORECASE).group())
            if p["arxiv_id"] and re.search(re.escape(p["arxiv_id"]) + r"(?!\d)", body):
                terms.append(p["arxiv_id"])
            if nums or terms:
                p["source_mentions"].append(
                    {"document": doc, "reference_numbers": nums, "body_matches": unique(terms)}
                )
        p["matched_keywords"] = sorted(
            k
            for k, rx in plan["topics"].items()
            if re.search(rx, " ".join(p["title_variants"] + [p.get("abstract") or ""]), re.IGNORECASE)
        )


def valid_pdf(path):
    if not path.is_file() or not path.stat().st_size:
        return False
    return (
        subprocess.run(
            ["pdfinfo", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False
        ).returncode
        == 0
    )


def matches_front(path, paper):
    text = key(pdftext(path, first=True).replace("-\n", ""))
    for t in paper["title_variants"]:
        title = key(t)
        if len(title.split()) >= 3 and title.replace(" ", "") in text.replace(" ", ""):
            return True
        if (
            len(title.split()) < 3
            and title in text[:400]
            and all(surname(a) in text[:500] for a in paper["authors"][:2])
        ):
            return True
    return False


def inventory():
    return sorted(
        p
        for p in Path(".").rglob("*")
        if p.is_file()
        and p.suffix.lower() in {".md", ".pdf", ".bib"}
        and not any(x.startswith(".") for x in p.parts)
        and p.parts[0] not in ("metadata", "papers")
    )


def scan_existing(paths):
    existing = []
    for path in paths:
        if path.suffix.lower() == ".pdf" and path != PDF and valid_pdf(path):
            existing.append((path, key(pdftext(path, first=True).replace("-\n", ""))))
    return existing


def download(p, existing, old, metadata_only):
    oldrow = old.get(p["id"], {})
    stem = (
        p["arxiv_id"]
        or re.sub(r"[^a-z0-9]+", "-", key(p["title"])).strip("-")[:90]
        + "-"
        + hashlib.sha256(p["id"].encode()).hexdigest()[:8]
    )
    dest = PAPERS / (str(p["year"] or "nd") + "_" + stem + ".pdf")
    p.update(
        local_path=None,
        download_status="unavailable",
        downloaded_from=None,
        sha256=None,
        download_errors=[],
    )

    def located(path, status, url=None):
        p.update(
            download_status=status,
            local_path=path.as_posix(),
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            downloaded_from=url,
            pdf_url=url or next(iter(p["pdf_candidates"]), None),
        )

    oldpath = Path(oldrow["local_path"]) if oldrow.get("local_path") else None
    if (
        oldpath
        and not oldpath.is_absolute()
        and ".." not in oldpath.parts
        and valid_pdf(oldpath)
        and hashlib.sha256(oldpath.read_bytes()).hexdigest() == oldrow.get("sha256")
    ):
        located(oldpath, "existing", oldrow.get("downloaded_from"))
        return
    for path, text in existing:
        if any(len(key(t).split()) >= 4 and key(t) in text[:2300] for t in p["title_variants"]):
            located(path, "existing")
            return
    if valid_pdf(dest) and matches_front(dest, p):
        located(dest, "existing", oldrow.get("downloaded_from"))
        return
    if metadata_only:
        p["download_status"] = "not_requested"
        return
    if dest.exists():
        dest = dest.with_name(
            dest.stem + "-" + hashlib.sha256(p["id"].encode()).hexdigest()[:8] + ".pdf"
        )
        if dest.exists():
            p["download_errors"].append({"error": "filename collision; existing file preserved"})
            return
    for url in p["pdf_candidates"]:
        if urlsplit(url).scheme not in ("https", "http"):
            continue
        tmp = None
        try:
            data = fetch(url, pdf=True)
            with tempfile.NamedTemporaryFile(dir=PAPERS, suffix=".part", delete=False) as f:
                tmp = Path(f.name)
                f.write(data)
            if not valid_pdf(tmp):
                raise ValueError("Poppler could not parse PDF")
            canonical = p["arxiv_id"] and url == "https://arxiv.org/pdf/" + p["arxiv_id"]
            if not canonical and not matches_front(tmp, p):
                raise ValueError("first-page title could not be verified")
            os.replace(tmp, dest)
            located(dest, "downloaded", url)
            return
        except (requests.RequestException, ValueError, OSError) as e:
            p["download_errors"].append({"url": url, "error": str(e)})
        finally:
            if tmp:
                tmp.unlink(missing_ok=True)
    if not p["pdf_candidates"]:
        p["download_errors"].append({"error": "no direct open-access PDF identified"})


def incoming_citations(papers, seeds, log):
    for paper in papers:
        paper.setdefault("citing_works_sample", [])
        if paper["id"] not in seeds:
            continue
        scheme, identifier = paper["id"].split(":", 1)
        url = f"https://api.semanticscholar.org/graph/v1/paper/{scheme.upper()}:{identifier}/citations?"
        url += urlencode({"fields": "title,externalIds,url", "limit": 100})
        response = get_api(url, json.loads)
        if response is not None:
            paper["citing_works_sample"] = [
                x["citingPaper"] for x in response.get("data", []) if x.get("citingPaper")
            ]
        log.append(
            {
                "provider": "Semantic Scholar",
                "url": url,
                "paper": paper["id"],
                "returned": len(response["data"]) if response and "data" in response else None,
                "next_offset": (response or {}).get("next"),
            }
        )


def graphs(papers, threshold):
    evidence = defaultdict(list)
    oa = {k: p["id"] for p in papers for k in p["openalex_ids"]}
    dois = {k: p["id"] for p in papers for k in p["dois"]}
    by_id = {p["id"]: p for p in papers}

    def cite(src, dst, method):
        if dst and src != dst:
            evidence[(src, dst)].append(method)

    for p in papers:
        pid = p["id"]
        for citing in p.get("citing_works_sample", []):
            ids = citing.get("externalIds") or {}
            arxiv_key = "arxiv:" + str(ids.get("ArXiv", ""))
            src = arxiv_key if arxiv_key in by_id else dois.get(doi_value(ids.get("DOI")))
            if src:
                cite(src, pid, "Semantic Scholar citingPaper: " + str(citing.get("paperId")))
        for r in p["references_openalex"]:
            cite(pid, oa.get(r), "OpenAlex referenced_works: " + r)
        for r in p["references_doi"]:
            cite(pid, dois.get(r), "Crossref reference DOI: " + r)
        if p["local_path"]:
            txt = pdftext(Path(p["local_path"]))
            headings = list(re.finditer(r"(?im)^\s*(?:\d+\.?\s+)?(?:references|bibliography)\s*$", txt))
            if headings:
                refs = txt[headings[0].end() :]
                refs = re.split(
                    r"(?im)^\s*(?:appendix\s+[A-Z](?:\s|:)|supplementary materials?\s*$|[A-Z]\.\s+Appendix)",
                    refs,
                )[0]
                nrefs = " " + key(re.sub(r"(?<=\w)-\s*\n(?=[a-z])", "", refs)) + " "
                for other in papers:
                    for t in other["title_variants"]:
                        if len(key(t).split()) >= 5 and " " + key(t) + " " in nrefs:
                            cite(pid, other["id"], "PDF bibliography, exact normalized title: " + t)
                            break
    edges = []
    for (src, dst), ev in evidence.items():
        edges.append(
            {
                "source": src,
                "target": dst,
                "relation": "cites",
                "directed": True,
                "weight": 1.0,
                "evidence": unique(ev),
            }
        )
    for p in papers:
        pid = p["id"]
        p["references"] = sorted(dst for src, dst in evidence if src == pid)
        p["citations"] = sorted(src for src, dst in evidence if dst == pid)
        for m in p["source_mentions"]:
            edges.append(
                {
                    "source": m["document"],
                    "target": pid,
                    "relation": "source_mentions",
                    "directed": True,
                    "weight": 1.0,
                    "evidence": ["bibliography #" + str(n) for n in m["reference_numbers"]]
                    + ["body: " + s for s in m["body_matches"]],
                }
            )
    for a, b in itertools.combinations(sorted(by_id), 2):
        x, y = set(by_id[a]["matched_keywords"]), set(by_id[b]["matched_keywords"])
        shared = sorted(x & y)
        if len(shared) >= 2:
            weight = len(shared) / len(x | y)
            if weight >= threshold:
                edges.append(
                    {
                        "source": a,
                        "target": b,
                        "relation": "keyword_overlap",
                        "directed": False,
                        "weight": round(weight, 6),
                        "evidence": shared,
                    }
                )
    return sorted(edges, key=lambda e: (e["relation"], e["source"], e["target"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=META / "search_plan.json")
    parser.add_argument(
        "--query", action="append", default=[], help="extra arXiv API search expression, repeatable"
    )
    parser.add_argument("--arxiv", action="append", default=[], help="extra arXiv ID, repeatable")
    parser.add_argument("--limit", type=int, default=10, help="maximum arXiv results per topic query")
    parser.add_argument(
        "--similarity",
        type=float,
        default=0.30,
        help="minimum Jaccard weight with at least two shared keywords",
    )
    parser.add_argument("--metadata-only", action="store_true", help="skip new PDF transfers")
    parser.add_argument(
        "--refresh", action="store_true", help="request fresh API metadata for this run"
    )
    args = parser.parse_args()
    if not 1 <= args.limit <= 200 or not 0 <= args.similarity <= 1:
        parser.error("use a limit from 1 to 200 and a similarity from 0 to 1")
    PAPERS.mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True, parents=True)
    import fcntl

    with (CACHE / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.refresh:
            for ck in CACHE.iterdir():
                if re.fullmatch("[0-9a-f]{64}", ck.name):
                    ck.unlink()
        run(args)


def run(args):
    plan = json.loads(args.plan.read_text())
    paths = inventory()
    bodies, refs = extract_inputs()
    a, why, log = arxiv_stage(plan, args, bodies, refs)
    print(f"Resolved {len(a)} arXiv records. Looking up publication versions.", flush=True)
    papers, _ = resolve(plan, a, why, refs, log)
    if not papers:
        raise SystemExit("No records resolved. Existing index files have been preserved.")
    oldfile = META / "papers.json"
    old = {p["id"]: p for p in json.loads(oldfile.read_text())} if oldfile.exists() else {}
    # A later query extends the library. Changes of identifier (e.g. a conference
    # DOI later linked to arXiv) should also reuse the same physical download.
    old_files = dict(old)
    aliases = {}
    for p in papers:
        for alias in [p["id"]] + p["dois"] + p["openalex_ids"] + list(map(key, p["title_variants"])):
            aliases[alias] = p
    for prior in old.values():
        matches = [
            aliases[a]
            for a in [prior["id"]]
            + prior["dois"]
            + prior["openalex_ids"]
            + list(map(key, prior["title_variants"]))
            if a in aliases
        ]
        if matches:
            p = matches[0]
            p["discovery"] = unique(p["discovery"] + prior["discovery"])
            if prior.get("local_path"):
                old_files[p["id"]] = prior
        else:
            papers.append(prior)
    annotate_inputs(papers, bodies, refs, plan)
    for p in papers:
        p["abstract_type"] = plan.get("abstract_types", {}).get(
            p["id"], "source abstract" if p.get("abstract") else "unavailable"
        )
        p["access_note"] = plan.get("access_notes", {}).get(p["id"])
    incoming_citations(papers, plan.get("incoming_seed_ids", []), log)
    oldpaths = {Path(p["local_path"]) for p in old.values() if p.get("local_path")}
    existing = scan_existing(paths + sorted(set(PAPERS.glob("*.pdf")) - oldpaths))
    print(f"Checking open PDFs for {len(papers)} works.", flush=True)
    mapped(lambda p: download(p, existing, old_files, args.metadata_only), papers, 4)
    papers.sort(key=lambda p: (p.get("year") or 0, p["title"].casefold()))
    edges = graphs(papers, args.similarity)
    docs = [
        {
            "id": d,
            "path": str(path),
            "title": title,
            "numbered_entries": sum(r["document"] == d for r in refs),
            "themes": plan["source_themes"][d],
        }
        for d, path, title in [
            ("doc:plan", MD, "Does Low-Bit Weight Quantization Protect or Leak Membership Privacy?"),
            ("doc:audit", PDF, "Does Low-Bit Quantization Protect or Leak Privacy?"),
        ]
    ]
    issues = [
        {
            "id": p["id"],
            "title": p["title"],
            "status": p["download_status"],
            "access_note": p["access_note"],
            "errors": p["download_errors"],
        }
        for p in papers
        if p["download_errors"]
    ]
    now = datetime.now(UTC).isoformat()
    counts = {r: sum(e["relation"] == r for e in edges) for r in sorted({e["relation"] for e in edges})}
    stats = {
        "run_utc": now,
        "papers": len(papers),
        "new_pdfs": sum(p["download_status"] == "downloaded" for p in papers),
        "indexed_pdfs_in_papers": len(
            {p["local_path"] for p in papers if (p["local_path"] or "").startswith("papers/")}
        ),
        "unavailable": sum(p["download_status"] == "unavailable" for p in papers),
        "edges": counts,
        "input_inventory": [str(p) for p in paths],
        "sources": docs,
    }
    for name, obj in [
        ("papers.json", papers),
        ("graph_edges.json", edges),
        ("source_references.json", refs),
        ("source_documents.json", docs),
        ("download_issues.json", issues),
        ("run_summary.json", stats),
        (
            "search_log.json",
            {
                "run_utc": now,
                "searches": log,
                "metadata_errors": ERRORS,
                "scope": "Rank-limited topical searches plus source and foundation lookups.",
            },
        ),
    ]:
        dump(name, obj)
    as_csv(
        "papers.csv",
        papers,
        [
            "id",
            "title",
            "authors",
            "year",
            "venue",
            "abstract",
            "abstract_type",
            "access_note",
            "url",
            "pdf_url",
            "local_path",
            "download_status",
            "downloaded_from",
            "sha256",
            "arxiv_id",
            "doi",
            "dois",
            "openalex_ids",
            "title_variants",
            "preprint_year",
            "matched_keywords",
            "references",
            "citations",
            "citing_works_sample",
            "references_openalex",
            "references_doi",
            "cited_by_count_by_record",
            "source_mentions",
            "discovery",
            "metadata_sources",
            "pdf_candidates",
            "download_errors",
        ],
    )
    as_csv("graph_edges.csv", edges, ["source", "target", "relation", "directed", "weight", "evidence"])
    for doc in docs:
        print(doc["path"], "—", doc["themes"]["focus"])
    print(json_text({k: v for k, v in stats.items() if k not in ("sources", "input_inventory")}))
    for p in papers:
        if p["download_status"] == "unavailable":
            print("No verified PDF:", p["title"])
    print("Graph and paper tables: metadata/{papers,graph_edges}.{json,csv}")


if __name__ == "__main__":
    main()
