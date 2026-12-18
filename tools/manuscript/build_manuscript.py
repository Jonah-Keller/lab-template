#!/usr/bin/env python3
"""build_manuscript.py: Markdown sources + stats manifest + figure registry -> the Word submission set.

    python tools/manuscript/build_manuscript.py --journal nejm --project . --init   # once: copy the templates
    python tools/manuscript/build_manuscript.py --project .                        # every time after
    python tools/manuscript/build_manuscript.py --project . --strict --final       # before you submit

Reads (all paths relative to --project):
  manuscript/source/{main_text,main_materials,appendix,cover_letter}.md   what you write (from journals/<j>/)
  manuscript/metadata.yaml        title, authors, affiliations, declarations, the journal to build for
  manuscript/registry.yaml        figures and tables: id -> file, title, legend (order = number)
  manuscript/references.bib       BibTeX; cite with [@key] (pandoc citeproc)
  results/stats_manifest.yaml     every number in the text: key -> value (written by the analysis code)
Writes manuscript/submission/{main_text,main_materials,supplementary,cover_letter}.docx,
supplementary_tables/ (copies of the supplementary table files, labelled), and _build/ (the
filled Markdown handed to pandoc, for checking), then prints a word-count / limit report.

Tokens, written {{ ... }} anywhere in a source:
  {{ stat("key") }}               a number from the manifest, formatted for the journal (see below)
  {{ stat("key", "lo") }}         one field of a manifest entry (est, lo, hi, value, n, pct ...)
  {{ fig("id") }} {{ fig("id", "b") }}   "Figure 1" / "Figure 1B" (Nature: "Fig. 1b")
  {{ tab("id") }} {{ sfig("id") }} {{ stab("id") }}   table / supplementary figure / supplementary table label
  {{ figure("id") }}              the figure itself: image, then "Figure 1. Title. Legend" (own paragraph)
  {{ table("id") }}               the table itself, from its CSV, with title and note (own paragraph)
  {{ legend("id") }}              "Figure 1. Title. Legend" without the image (legend lists)
  {{ meta("key.sub") }}           a value from metadata.yaml
  {{ journal("key") }}            a value from journals/<j>/journal.yaml (name, article_type ...)
  {{ authors() }} {{ affiliations() }} {{ corresponding() }} {{ signature() }}   from metadata.yaml
  {{ count("abstract") }}         words in a counted region; "references" and "display_items" too
  {{ word_counts() }}             the whole word-count block for the title page
  {{ date() }}                    today, e.g. "3 December 2026"
  {{ pagebreak() }}               a page break
  {{ UPPER_CASE_NAME }}           a fill-by-hand placeholder: printed highlighted, listed in the report,
                                  and an error with --final
Counted regions: <!-- count:abstract --> ... <!-- /count:abstract --> (also body, key_points).
Any other <!-- comment --> is guidance for the author and never printed.

Manifest entries (results/stats_manifest.yaml):
  n_participants: 12345                          -> "12,345"
  primary_hr: {est: 0.78, lo: 0.66, hi: 0.92}    -> journal estimate+CI, e.g. NEJM "0.78 (0.66 to 0.92)"
  primary_p: {value: 0.0031, type: p}            -> NEJM "P=0.003", JAMA "P = .003"
  age_mean: {value: 62.37, digits: 1}            -> "62.4"
  median_fu: {text: "4.2 years (IQR 2.9 to 5.8)"}  -> used verbatim
A key missing from the manifest, registry or metadata stops the build and lists every missing key.
P values and CIs are formatted by figlib.fmt (figlib/python), so text and figures share one rule.

Design follows brain-avm genotype-phenotype analysis/submission/build_manuscript_from_source.py and
_source_markup.py (one Markdown source per document, every number a manifest token, the build stops on
a missing key, word counts computed from what is written, limits reported) and
trinetx-cohort-template/manuscript (pandoc + citeproc + AMA CSL + reference.docx, count_words.py).
"""
from __future__ import annotations

import argparse
import ast
import csv
import datetime as _dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import docx_post  # noqa: E402

DOCS = ["main_text", "main_materials", "appendix", "cover_letter"]          # build order
OUT_NAME = {"main_text": "main_text", "main_materials": "main_materials",
            "appendix": "supplementary", "cover_letter": "cover_letter"}
TOKEN = re.compile(r"\{\{\s*(.*?)\s*\}\}", re.S)
PLACEHOLDER = re.compile(r"([A-Z][A-Z0-9_]*)(?::[^{}]*)?\Z", re.S)   # {{NAME}} or {{NAME: hint}}
COMMENT = re.compile(r"<!--.*?-->", re.S)
REGION = re.compile(r"<!--\s*count:(\w+)\s*-->(.*?)<!--\s*/count:\1\s*-->", re.S)
CITE = re.compile(r"\[[^\[\]]*?@[^\[\]]*?\]")
CITE_KEY = re.compile(r"-?@([A-Za-z0-9_][\w:.#$%&+?<>~/-]*)")
PAGEBREAK = '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'


class BuildError(SystemExit):
    pass


# ---------------------------------------------------------------- inputs
def load_yaml(path: Path, what: str, required=True):
    if not path.exists():
        if required:
            raise BuildError(f"missing {what}: {path}")
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def find_journals_dir(project: Path, arg: str | None) -> Path:
    for cand in ([Path(arg)] if arg else []) + [project / "journals", project / "vendor" / "journals", HERE.parent / "journals", HERE.parent.parent / "journals"]:
        if (cand / "nejm" / "journal.yaml").exists() or any(cand.glob("*/journal.yaml")):
            return cand.resolve()
    raise BuildError("no journals/ folder found; pass --journals-dir")


def import_figlib_fmt(project: Path):
    """figlib.fmt from the project, or from the lab-template repo this tool sits in."""
    try:
        import figlib.fmt as f  # installed
        return f
    except ImportError:
        pass
    for root in (project / "figlib" / "python", project / "vendor" / "figlib" / "python",
                 HERE.parent / "figlib" / "python", HERE.parent.parent / "figlib" / "python"):
        if (root / "figlib" / "fmt.py").exists():
            sys.path.insert(0, str(root))
            import figlib.fmt as f
            return f
    return None


class Registry:
    """manuscript/registry.yaml: four lists; an item's number is its position in its list."""
    KINDS = {"figures": "figure", "tables": "table",
             "supplementary_figures": "supp_figure", "supplementary_tables": "supp_table"}

    def __init__(self, data: dict, project: Path):
        self.project, self.items = project, {}
        for section, kind in self.KINDS.items():
            for i, it in enumerate(data.get(section) or [], start=1):
                if it["id"] in self.items:
                    raise BuildError(f"registry: id {it['id']!r} used twice")
                self.items[it["id"]] = dict(it, kind=kind, n=i)

    def get(self, rid, kinds=None):
        it = self.items.get(rid)
        if it is None or (kinds and it["kind"] not in kinds):
            return None
        return it

    def main_count(self):
        return sum(1 for it in self.items.values() if it["kind"] in ("figure", "table"))


# ---------------------------------------------------------------- rendering
class Renderer:
    def __init__(self, ctx):
        self.c = ctx
        self.missing: list[str] = []
        self.placeholders: set[str] = set()
        self.fig_order: list[str] = []   # first-citation order in main_text, for the order check

    # -- helpers
    def _miss(self, what):
        self.missing.append(what)
        return f"[MISSING {what}]"

    def _label(self, it, panel=None):
        lab = self.c["journal"]["labels"][it["kind"]].format(n=it["n"])
        if panel:
            case = self.c["journal"]["labels"].get("panel_case", "upper")
            lab += panel.upper() if case == "upper" else panel.lower()
        return lab

    def _fmt_scalar(self, v, digits=None, kind=None):
        f = self.c["fmt"]
        if kind == "p":
            if f is None:
                raise BuildError("P-value formatting needs figlib (figlib/python/figlib/fmt.py) - not found")
            return f.fmt_p(v, self.c["journal_key"])
        if isinstance(v, bool) or v is None:
            return str(v)
        if isinstance(v, int):
            return f"{v:,}"
        if isinstance(v, float):
            return f"{v:,.{digits}f}" if digits is not None else f"{v:g}"
        return str(v)

    # -- token functions
    def stat(self, key, part=None):
        ent = self.c["manifest"].get(key)
        if ent is None:
            return self._miss(f"stat {key}")
        if not isinstance(ent, dict):
            return self._fmt_scalar(ent) if part is None else self._miss(f"stat {key}.{part}")
        digits = ent.get("digits")
        if part == "ci":   # the interval alone, in the journal's form: "0.66 to 0.92" / "0.66-0.92"
            if not {"lo", "hi"} <= ent.keys():
                return self._miss(f"stat {key}.lo/hi")
            d = 2 if digits is None else digits
            a, b = f"{float(ent['lo']):.{d}f}", f"{float(ent['hi']):.{d}f}"
            style = self.c["journal"].get("est_ci_format", "nejm")
            if style == "nejm" or float(ent["lo"]) < 0 or float(ent["hi"]) < 0:
                return f"{a} to {b}"
            return f"{a}-{b}" if style == "jama" else f"{a}–{b}"
        if part is not None:
            if part not in ent:
                return self._miss(f"stat {key}.{part}")
            return self._fmt_scalar(ent[part], 2 if digits is None and part in ("est", "lo", "hi") else digits)
        if "text" in ent:
            return str(ent["text"])
        if {"est", "lo", "hi"} <= ent.keys():
            if self.c["fmt"] is None:
                raise BuildError("estimate+CI formatting needs figlib (figlib/python/figlib/fmt.py) - not found")
            return self.c["fmt"].fmt_est_ci(ent["est"], ent["lo"], ent["hi"], digits=digits or 2,
                                            journal=self.c["journal_key"])
        if "value" in ent:
            return self._fmt_scalar(ent["value"], digits, ent.get("type"))
        return self._miss(f"stat {key} (entry has no text/value/est)")

    def _ref(self, rid, kinds, panel=None):
        it = self.c["registry"].get(rid, kinds)
        if it is None:
            return self._miss(f"registry {'/'.join(kinds)} {rid}")
        if self.doc == "main_text" and rid not in self.fig_order:
            self.fig_order.append(rid)
        return self._label(it, panel)

    def fig(self, rid, panel=None):
        return self._ref(rid, ("figure",), panel)

    def tab(self, rid):
        return self._ref(rid, ("table",))

    def sfig(self, rid, panel=None):
        return self._ref(rid, ("supp_figure",), panel)

    def stab(self, rid):
        return self._ref(rid, ("supp_table",))

    def _caption(self, it):
        sep = self.c["journal"]["labels"].get("caption_sep", ". ")
        title = (it.get("title") or "").strip()
        legend = " ".join((it.get("legend") or it.get("note") or "").split())
        return f"**{self._label(it)}{sep}{title}**" + (f" {legend}" if legend else "")

    def legend(self, rid):
        it = self.c["registry"].get(rid)
        return self._caption(it) if it else self._miss(f"registry item {rid}")

    def _file(self, it):
        p = self.c["project"] / it["file"]
        if p.suffix.lower() in (".pdf", ".svg", ".eps", ".tif", ".tiff"):
            png = p.with_suffix(".png")
            if png.exists():
                return png
        if not p.exists():
            self._miss(f"file {it['file']} (registry {it['id']})")
            return None
        return p

    def figure(self, rid, width="6.5in"):
        it = self.c["registry"].get(rid, ("figure", "supp_figure"))
        if it is None:
            return self._miss(f"registry figure {rid}")
        p = self._file(it)
        if p is None:
            return f"[MISSING figure file for {rid}]"
        # image in its own paragraph (no figure caption duplication), legend paragraph right after
        return f"![]({p.resolve().as_posix()}){{width={width}}}\\\n\n{self._caption(it)}"

    def table(self, rid):
        it = self.c["registry"].get(rid, ("table", "supp_table"))
        if it is None:
            return self._miss(f"registry table {rid}")
        p = self._file(it)
        if p is None:
            return f"[MISSING table file for {rid}]"
        if p.suffix.lower() not in (".csv", ".tsv"):
            return f"{self._caption(it)} (provided as a separate file: {p.name})"
        with p.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.reader(fh, delimiter="\t" if p.suffix.lower() == ".tsv" else ","))
        esc = lambda s: s.replace("|", "\\|").strip()  # noqa: E731
        lines = ["| " + " | ".join(esc(c) for c in rows[0]) + " |",
                 "|" + "|".join("---" for _ in rows[0]) + "|"]
        lines += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows[1:]]
        sep = self.c["journal"]["labels"].get("caption_sep", ". ")
        cap = f"**{self._label(it)}{sep}{(it.get('title') or '').strip()}**"
        note = " ".join((it.get("note") or it.get("legend") or "").split())
        return cap + "\n\n" + "\n".join(lines) + ("\n\n" + note if note else "")

    def meta(self, key):
        cur = self.c["meta"]
        for part in key.split("."):
            if not isinstance(cur, dict) or part not in cur:
                return self._miss(f"metadata {key}")
            cur = cur[part]
        return str(cur).strip()

    def journal(self, key):
        cur = self.c["journal"]
        for part in key.split("."):
            if not isinstance(cur, dict) or cur.get(part) is None:
                return self._miss(f"journal.yaml {key}")
            cur = cur[part]
        return str(cur)

    def _authors(self):
        a = self.c["meta"].get("authors")
        if not a:
            self._miss("metadata authors")
            return []
        return a

    def authors(self):
        affs = list((self.c["meta"].get("affiliations") or {}).keys())
        out = []
        for au in self._authors():
            nums = ",".join(str(affs.index(x) + 1) if x in affs else self._miss(f"affiliation {x}")
                            for x in au.get("affiliations", []))
            marks = ("\\*" if au.get("equal") else "") + ("†" if au.get("equal_senior") else "")
            sup = nums + ("," if nums and marks else "") + marks
            deg = f", {au['degrees']}" if au.get("degrees") else ""
            out.append(f"{au['name']}{deg}" + (f"^{sup.replace(' ', '')}^" if sup else ""))
        return "; ".join(out)

    def affiliations(self):
        affs = self.c["meta"].get("affiliations") or {}
        lines = [f"^{i}^ {txt}" for i, txt in enumerate(affs.values(), start=1)]
        au = self._authors()
        if any(a.get("equal") for a in au):
            lines.append("\\* These authors contributed equally.")
        if any(a.get("equal_senior") for a in au):
            lines.append("† These authors contributed equally as senior authors.")
        return "\\\n".join(lines)

    def _corr(self):
        for a in self._authors():
            if a.get("corresponding"):
                return a
        self._miss("metadata: an author with corresponding: true")
        return {}

    def corresponding(self):
        a = self._corr()
        parts = [f"{a.get('name', '')}{', ' + a['degrees'] if a.get('degrees') else ''}",
                 a.get("address", ""), a.get("email", ""), a.get("phone", "")]
        return "\\\n".join(p for p in parts if p)

    def signature(self):
        a = self._corr()
        lines = [f"{a.get('name', '')}{', ' + a['degrees'] if a.get('degrees') else ''}"]
        lines += [x for x in (a.get("title"), a.get("department"), a.get("institution"), a.get("email")) if x]
        return "\\\n".join(lines)

    def count(self, name):
        return f"\x00COUNT:{name}\x00"   # filled after every document has been rendered once

    def word_counts(self):
        return "\x00WORDCOUNTS\x00"

    def date(self):
        d = _dt.date.today()
        return f"{d.day} {d:%B %Y}"

    def pagebreak(self):
        return PAGEBREAK

    FUNCS = {"stat", "fig", "tab", "sfig", "stab", "figure", "table", "legend", "meta", "journal",
             "authors", "affiliations", "corresponding", "signature", "count", "word_counts", "date",
             "pagebreak"}

    # -- driver
    def _call(self, src, where):
        m = PLACEHOLDER.match(src)
        if m:
            self.placeholders.add(m.group(1))
            return "{{" + " ".join(src.split()) + "}}"
        try:
            node = ast.parse(src, mode="eval").body
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in self.FUNCS):
                raise ValueError
            args = [ast.literal_eval(a) for a in node.args]
            kw = {k.arg: ast.literal_eval(k.value) for k in node.keywords}
        except (SyntaxError, ValueError):
            raise BuildError(f"{where}: cannot read token {{{{ {src} }}}} - expected e.g. "
                             f'{{{{ stat("key") }}}}; functions: {", ".join(sorted(self.FUNCS))}')
        return getattr(self, node.func.id)(*args, **kw)

    def render(self, text, doc):
        self.doc = doc
        # comments are author guidance: drop them, but keep the count markers for now
        text = COMMENT.sub(lambda m: m.group(0) if re.match(r"<!--\s*/?count:", m.group(0)) else "", text)
        out = TOKEN.sub(lambda m: str(self._call(m.group(1), f"{doc}.md")), text)
        # placeholders can also arrive inside values (metadata.yaml, registry legends)
        self.placeholders.update(re.findall(r"\{\{([A-Z][A-Z0-9_]*)(?::[^{}]*)?\}\}", out))
        return out


# ---------------------------------------------------------------- counting
def words(md: str) -> int:
    md = COMMENT.sub("", md)
    md = CITE.sub("", md)
    md = "\n".join(l for l in md.splitlines() if not l.lstrip().startswith("#"))
    md = re.sub(r"[*_^~`\\]", "", md)
    return len([w for w in re.findall(r"\S+", md) if re.search(r"[A-Za-z0-9]", w)])


def regions(md: str) -> dict:
    out = {}
    for name, body in REGION.findall(md):
        out[name] = out.get(name, 0) + words(body)
    return out


def cited_keys(md: str) -> list[str]:
    keys = []
    for grp in CITE.findall(COMMENT.sub("", md)):
        for k in CITE_KEY.findall(grp):
            if k not in keys:
                keys.append(k)
    return keys


# ---------------------------------------------------------------- build
def run_pandoc(md_path: Path, out: Path, ctx, bib: Path | None):
    cmd = ["pandoc", str(md_path), "-f", "markdown+superscript+subscript", "-o", str(out),
           "--reference-doc", str(ctx["jdir"] / "reference.docx"), "--resource-path", str(ctx["project"])]
    if bib is not None:
        cmd += ["--citeproc", "--bibliography", str(bib), "--csl", str(ctx["jdir"] / ctx["journal"]["csl"]),
                "-M", "link-citations=false", "-M", "suppress-bibliography=false"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise BuildError(f"pandoc failed on {md_path.name}:\n{r.stderr.strip()}")
    warn = [l for l in r.stderr.splitlines() if l.strip()]
    for l in warn:
        if "Citeproc: citation" in l and "not found" in l:
            raise BuildError(f"{md_path.name}: {l.strip()} (add it to references.bib)")
    return warn


def init_sources(project: Path, jdir: Path, journals_dir: Path, force: bool):
    src = project / "manuscript" / "source"
    src.mkdir(parents=True, exist_ok=True)
    for d in DOCS:
        dst = src / f"{d}.md"
        if dst.exists() and not force:
            raise BuildError(f"{dst} exists; pass --force to overwrite it with the {jdir.name} template")
        shutil.copyfile(jdir / f"{d}.md", dst)
    for name in ("metadata.yaml", "registry.yaml"):
        dst = project / "manuscript" / name
        if not dst.exists():
            shutil.copyfile(journals_dir / "_shared" / name, dst)
    meta = project / "manuscript" / "metadata.yaml"
    txt = meta.read_text(encoding="utf-8")
    txt, n = re.subn(r"(?m)^journal:.*$", f"journal: {jdir.name}", txt)
    meta.write_text(txt if n else f"journal: {jdir.name}\n" + txt, encoding="utf-8")
    print(f"copied the {jdir.name} templates to {src.relative_to(project)}/ and set journal: {jdir.name} "
          f"in manuscript/metadata.yaml")


def build(project: Path, journal_key: str | None, journals_dir: Path, strict=False, final=False,
          only=None) -> dict:
    meta = load_yaml(project / "manuscript" / "metadata.yaml", "manuscript/metadata.yaml")
    journal_key = journal_key or meta.get("journal")
    if not journal_key:
        raise BuildError("no journal: pass --journal or set journal: in manuscript/metadata.yaml")
    jdir = journals_dir / journal_key
    jcfg = load_yaml(jdir / "journal.yaml", f"journal profile for {journal_key}")
    if not (jdir / "reference.docx").exists():
        raise BuildError(f"{jdir}/reference.docx missing: run tools/manuscript/make_reference_docx.py {journal_key}")
    manifest = load_yaml(project / "results" / "stats_manifest.yaml", "results/stats_manifest.yaml")
    reg = Registry(load_yaml(project / "manuscript" / "registry.yaml", "manuscript/registry.yaml"), project)
    bib = project / meta.get("bibliography", "manuscript/references.bib")
    bib = bib if bib.exists() else None
    ctx = dict(project=project, journal=jcfg, journal_key=journal_key, jdir=jdir, meta=meta,
               manifest=manifest, registry=reg, fmt=import_figlib_fmt(project))

    src_dir = project / "manuscript" / "source"
    docs = [d for d in DOCS if (only is None or d in only)]
    for d in docs:
        if not (src_dir / f"{d}.md").exists():
            raise BuildError(f"missing {src_dir / (d + '.md')}: run with --init --journal {journal_key} first")

    # pass 1: every token except counts
    R = Renderer(ctx)
    rendered = {d: R.render((src_dir / f"{d}.md").read_text(encoding="utf-8"), d) for d in docs}
    if R.missing:
        raise BuildError("build stopped, missing keys:\n  " + "\n  ".join(sorted(set(R.missing))))

    # counts from what is written
    counts = {}
    for d in docs:
        for k, v in regions(rendered[d]).items():
            counts[k] = counts.get(k, 0) + v
    counts["references"] = len(cited_keys(rendered.get("main_text", "")))
    counts["display_items"] = reg.main_count()
    lim = jcfg.get("limits") or {}
    limit_of = {"abstract": lim.get("abstract_words"), "body": lim.get("body_words"),
                "key_points": lim.get("key_points_words"), "references": lim.get("references"),
                "display_items": lim.get("display_items")}
    label = {"abstract": "Abstract", "body": "Main text", "key_points": "Key Points",
             "references": "References", "display_items": "Figures and tables"}

    def wc_block():
        rows = []
        for k in ("abstract", "key_points", "body", "display_items", "references"):
            if k in counts and (k != "key_points" or limit_of[k]):
                lm = limit_of.get(k)
                rows.append(f"{label[k]}: {counts[k]:,}" + (f" (limit {lm:,})" if lm else ""))
        return "\\\n".join(rows)

    out_dir = project / "manuscript" / "submission"
    build_dir = out_dir / "_build"
    build_dir.mkdir(parents=True, exist_ok=True)
    marked = 0
    for d in docs:
        md = rendered[d].replace("\x00WORDCOUNTS\x00", wc_block())
        md = re.sub(r"\x00COUNT:(\w+)\x00",
                    lambda m: f"{counts[m.group(1)]:,}" if m.group(1) in counts
                    else (_ for _ in ()).throw(BuildError(f"{d}.md: count(\"{m.group(1)}\") has no "
                                                         f"<!-- count:{m.group(1)} --> region")), md)
        md = COMMENT.sub("", md)
        md_path = build_dir / f"{OUT_NAME[d]}.md"
        md_path.write_text(md, encoding="utf-8")
        out = out_dir / f"{OUT_NAME[d]}.docx"
        run_pandoc(md_path, out, ctx, bib if cited_keys(md) else None)
        dx = jcfg["docx"]
        marked += docx_post.postprocess(
            out, font=dx["font"], size_pt=dx["size_pt"],
            line_spacing=dx.get("cover_letter_line_spacing", 1.0) if d == "cover_letter" else dx["line_spacing"],
            margins_in=dx["margins_in"], line_numbers=d in (dx.get("line_numbers") or []),
            page_numbers=bool(dx.get("page_numbers")) and d != "cover_letter")
        print(f"  wrote {out.relative_to(project)}")

    # supplementary table files, labelled, next to the documents (NEJM's supplementary_tables/)
    st_dir = out_dir / "supplementary_tables"
    for it in reg.items.values():
        if it["kind"] == "supp_table" and (project / it["file"]).exists():
            st_dir.mkdir(exist_ok=True)
            lab = R._label(it).replace(" ", "_").replace(".", "")
            shutil.copyfile(project / it["file"], st_dir / f"{lab}_{it['id']}{Path(it['file']).suffix}")

    # report
    problems = []
    print(f"\n{jcfg.get('short', journal_key)} {jcfg.get('article_type', '')}: word-count and limit report")
    for k in ("abstract", "key_points", "body", "display_items", "references"):
        if k not in counts:
            continue
        lm = limit_of.get(k)
        status = "" if not lm else ("ok" if counts[k] <= lm else f"OVER by {counts[k] - lm:,}")
        if lm and counts[k] > lm:
            problems.append(f"{label[k]} over limit")
        print(f"  {label[k]:<20}{counts[k]:>7,}" + (f" / {lm:,}  {status}" if lm else "   (no limit set)"))
    main_figs = [i for i, it in reg.items.items() if it["kind"] in ("figure", "table")]
    order = [r for r in R.fig_order if r in main_figs]
    want = sorted(order, key=lambda r: (reg.items[r]["kind"], reg.items[r]["n"]))
    by_kind = lambda seq, k: [r for r in seq if reg.items[r]["kind"] == k]  # noqa: E731
    for k in ("figure", "table"):
        if by_kind(order, k) != by_kind(want, k):
            print(f"  note: main-text {k}s are first cited out of numbering order: {by_kind(order, k)}")
        uncited = [r for r in main_figs if reg.items[r]["kind"] == k and r not in order]
        if uncited and "main_text" in docs:
            print(f"  note: {k}s never cited in the main text: {uncited}")
    if R.placeholders:
        print(f"  placeholders still to fill ({len(R.placeholders)}, highlighted in Word): "
              + ", ".join(sorted(R.placeholders)))
        if final:
            problems.append("unfilled placeholders")
    if final and jcfg.get("required"):
        print("  journal checklist (check by hand; details in journals/%s/README.md):" % journal_key)
        for item in jcfg["required"]:
            print(f"    [ ] {item}")
    if problems and (strict or final):
        raise BuildError("FAILED: " + "; ".join(problems))
    return dict(counts=counts, placeholders=sorted(R.placeholders), marked_runs=marked, problems=problems)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project", default=".", help="project root (default: .)")
    ap.add_argument("--journal", help="nejm | jama | jns | nature | natneuro (default: journal: in metadata.yaml)")
    ap.add_argument("--journals-dir", help="folder holding <journal>/journal.yaml (default: found)")
    ap.add_argument("--init", action="store_true", help="copy the journal's templates into manuscript/source/")
    ap.add_argument("--force", action="store_true", help="with --init: overwrite existing sources")
    ap.add_argument("--strict", action="store_true", help="exit non-zero when a limit is exceeded")
    ap.add_argument("--final", action="store_true", help="also fail on unfilled {{PLACEHOLDERS}}")
    ap.add_argument("--only", help="comma list of documents: " + ",".join(DOCS))
    a = ap.parse_args(argv)
    project = Path(a.project).resolve()
    jd = find_journals_dir(project, a.journals_dir)
    if a.init:
        if not a.journal:
            raise BuildError("--init needs --journal")
        init_sources(project, jd / a.journal, jd, a.force)
    print(f"building in {project}")
    return build(project, a.journal, jd, strict=a.strict, final=a.final,
                 only=a.only.split(",") if a.only else None)


if __name__ == "__main__":
    main()
