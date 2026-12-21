import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUB = ROOT / "public"
BASE = "https://ricambirobotcheck.it"
REDIRECTS_PATH = PUB / "_redirects"
BROKEN_REDIR_TOKEN = "/guida/sostituzione-:id/"

RE_META = re.compile(r"<meta\b[^>]*>", re.I)
RE_ROBOTS_NAME = re.compile(r'name\s*=\s*["\']robots["\']', re.I)
RE_NOINDEX = re.compile(r"\bnoindex\b", re.I)
RE_ABS = re.compile(r"(https://ricambirobotcheck\.it)(/[A-Za-z0-9/_.%+-]+\.html)(?=[\'\"?#<\s&,;)]|$)")
RE_REL_HREF = re.compile(r"(href\s*=\s*[\'\"])(/[A-Za-z0-9/_.%+-]+\.html)(?=[?#\'\"])", re.I)
RE_DIAG_REDIR = re.compile(r"^/diagnosi/([^/\s]+)\.html\s+/diagnosi/\1/\s+301\s*$")


def strip_noindex(text):
    changed = False

    def _fix(m):
        nonlocal changed
        tag = m.group(0)
        if RE_ROBOTS_NAME.search(tag) and RE_NOINDEX.search(tag):
            new_tag = RE_NOINDEX.sub("index", tag)
            if new_tag != tag:
                changed = True
            return new_tag
        return tag

    return RE_META.sub(_fix, text), changed


def main():
    if not PUB.is_dir():
        raise SystemExit(f"Cartella public/ mancante: {PUB}")

    # 1) Leggi _redirects esistente: rimuovi wildcard rotta e preserva eventuali /diagnosi/*.html gia registrati
    kept_lines = []
    removed_broken = 0
    diag_stems = set()
    if REDIRECTS_PATH.is_file():
        for raw in REDIRECTS_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line:
                continue
            if BROKEN_REDIR_TOKEN in line:
                removed_broken += 1
                continue
            m = RE_DIAG_REDIR.match(line)
            if m:
                diag_stems.add(m.group(1))
                continue
            kept_lines.append(line)

    # 2) Trova e rimuovi doppioni public/diagnosi/*.html SOLO se esiste public/diagnosi/<stem>/index.html
    deleted_diag = 0
    skipped_diag_no_twin = []
    diag_dir = PUB / "diagnosi"
    if diag_dir.is_dir():
        for fp in sorted(diag_dir.glob("*.html")):
            stem = fp.stem
            twin = diag_dir / stem / "index.html"
            if twin.is_file():
                diag_stems.add(stem)
                fp.unlink()
                deleted_diag += 1
            else:
                skipped_diag_no_twin.append(fp.name)

    # 3) Scrivi public/_redirects pulito (<= 2000 regole statiche Cloudflare Pages)
    diag_rules = [f"/diagnosi/{s}.html /diagnosi/{s}/ 301" for s in sorted(diag_stems)]
    final_redirects = kept_lines + diag_rules
    if len(final_redirects) > 2000:
        raise SystemExit(f"Troppi redirect statici per Cloudflare Pages: {len(final_redirects)}")
    REDIRECTS_PATH.write_text("\n".join(final_redirects) + "\n", encoding="utf-8")

    # 4) Costruisci mappa esatta di riscrittura URL (.html -> URL pulito 200 OK)
    url_map = {f"/diagnosi/{s}.html": f"/diagnosi/{s}/" for s in diag_stems}
    for p in sorted(PUB.rglob("*.html")):
        if p.name == "404.html" or p.name.startswith("google"):
            continue
        if p.name == "index.html":
            parent = p.parent.relative_to(PUB).as_posix()
            if parent and parent != "." and not (PUB / (parent + ".html")).is_file():
                url_map.setdefault(f"/{parent}.html", f"/{parent}/")
            continue
        rel = "/" + p.relative_to(PUB).as_posix()
        if rel not in url_map:
            url_map[rel] = rel[:-5]

    unmapped_links = set()

    def _sub_abs(m):
        path = m.group(2)
        if path in url_map:
            return m.group(1) + url_map[path]
        if not path.rsplit("/", 1)[-1].startswith("google"):
            unmapped_links.add(path)
        return m.group(0)

    def _sub_rel(m):
        path = m.group(2)
        if path in url_map:
            return m.group(1) + url_map[path]
        if not path.rsplit("/", 1)[-1].startswith("google"):
            unmapped_links.add(path)
        return m.group(0)

    # 5) Aggiorna tutti i file HTML in public/ (e togli noindex SOLO su diagnosi/*/index.html)
    html_modified = 0
    ni_removed = 0
    for p in sorted(PUB.rglob("*.html")):
        if p.name.startswith("google"):
            continue
        src = p.read_text(encoding="utf-8", errors="ignore")
        dst = src
        is_diag_index = (p.parent.parent == diag_dir and p.name == "index.html")
        if is_diag_index:
            dst, did_ni = strip_noindex(dst)
            if did_ni:
                ni_removed += 1
        dst = RE_ABS.sub(_sub_abs, dst)
        dst = RE_REL_HREF.sub(_sub_rel, dst)
        if dst != src:
            p.write_text(dst, encoding="utf-8")
            html_modified += 1

    # 6) Aggiorna tutte le sitemap-*.xml e feed.xml
    xml_modified = 0
    for xp in sorted(list(PUB.glob("sitemap-*.xml")) + ([PUB / "feed.xml"] if (PUB / "feed.xml").is_file() else [])):
        src = xp.read_text(encoding="utf-8", errors="ignore")
        dst = RE_ABS.sub(_sub_abs, src)
        if dst != src:
            xp.write_text(dst, encoding="utf-8")
            xml_modified += 1

    print(
        f"FIX_SEO_DONE: broken_redir_removed={removed_broken} diag_deleted={deleted_diag} "
        f"diag_skipped={len(skipped_diag_no_twin)} diag_rules={len(diag_rules)} "
        f"redirects_tot={len(final_redirects)} ni_removed={ni_removed} "
        f"html_mod={html_modified} xml_mod={xml_modified} unmapped={len(unmapped_links)}"
    )
    if skipped_diag_no_twin:
        print("DIAG_SKIPPED_EX:", skipped_diag_no_twin[:3])
    if unmapped_links:
        print("UNMAPPED_EX:", sorted(unmapped_links)[:5])


if __name__ == "__main__":
    main()
