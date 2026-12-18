#!/usr/bin/env python3
"""Builds the APIx project report and extended abstract as PDF, DOCX and DOC.

    python report/build/build.py             # build everything from the report/data snapshot
    python report/build/build.py --refresh   # first copy the latest outputs into report/data

Sources are Markdown files in report/src. Text between <!-- full --> and <!-- /full -->
appears only in the full report, and text between <!-- portal --> and <!-- /portal -->
only in the portal report; the portal report must stay under the portal's
35,000-character limit. Sections whose heading carries {ea="b"} ... {ea="f"} are
reused in the extended abstract under the matching Amity heading.
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
from docx import Document
from pypdf import PdfReader

BUILD = Path(__file__).resolve().parent
REPORT = BUILD.parent
ROOT = REPORT.parent
SRC = REPORT / "src"
OUT = REPORT / "output"
DATA = REPORT / "data"
PORTAL_CHAR_LIMIT = 35_000
NAME = "APIx_Project_Report"

sys.path.insert(0, str(ROOT))
from airfare import config  # noqa: E402

details = json.loads((BUILD / "details.json").read_text())


# ------------------------------------------------------------------ data tables
def refresh_snapshot() -> None:
    (DATA / "figures").mkdir(parents=True, exist_ok=True)
    (DATA / "tables").mkdir(parents=True, exist_ok=True)
    for f in config.TABLE_DIR.glob("*"):
        shutil.copy2(f, DATA / "tables" / f.name)
    for f in config.FIG_DIR.glob("*.png"):
        shutil.copy2(f, DATA / "figures" / f.name)
    print("Snapshot refreshed from output/")


def csv(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(DATA / "tables" / f"{name}.csv", **kw)


def p_fmt(p: float) -> str:
    return "<\u00a00.001" if p < 0.001 else f"{p:.3f}"


def inr(v: float) -> str:
    return f"{v:,.0f}"


def md_table(df: pd.DataFrame, caption: str) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join(str(v).replace("|", "\\|") for v in row) + " |")
    return "\n".join(lines) + f"\n\n: {caption}\n"


def t_cleaning():
    labels = {
        "raw_rows": "Raw quotes (2 collection days, non-stop and any-stop samples)",
        "after_missing": "After removing missing values",
        "after_staleness": "After staleness filter (observed within 7 days)",
        "after_nonstop_check": "After non-stop consistency check",
        "outliers_flagged": "Implausible fares removed (< 0.25x or > 4x route median)",
        "clean_rows": "Clean quotes",
    }
    df = csv("cleaning_log")
    df["Step"] = df["step"].map(labels)
    df["Rows"] = df["rows"].map(lambda v: f"{v:,}")
    return md_table(df[["Step", "Rows"]], "Table 5.1: Data preparation summary")


def t_routes():
    df = csv("route_descriptives")
    out = pd.DataFrame(
        {
            "Route": df["route"],
            "n": df["n"],
            "Median (INR)": df["median"].map(inr),
            "Min": df["min"].map(inr),
            "Max": df["max"].map(inr),
            "CV %": df["cv_pct"],
            "Max/min": df["max_min_ratio"],
            "km": df["distance_km"],
            "INR/km": df["fare_per_km"],
        }
    )
    return md_table(out, "Table 5.2: Non-stop fares by route, 18 December 2026 collection")


def t_monthly():
    main = csv("index_monthly")
    dist = csv("index_monthly_distance_weighted")[["departure_month", "index"]]
    jev = csv("index_monthly_matched_jevons")[["departure_month", "index"]]
    anys = csv("index_monthly_any_stop")[["departure_month", "index"]]
    df = (
        main.merge(dist, on="departure_month", suffixes=("", "_dist"))
        .merge(jev, on="departure_month", suffixes=("", "_jev"))
        .merge(anys, on="departure_month", suffixes=("", "_any"))
    )
    out = pd.DataFrame(
        {
            "Departure month": pd.to_datetime(df["departure_month"]).dt.strftime("%b %Y"),
            "APIx (TPD)": df["index"].map("{:.1f}".format),
            "Distance-weighted": df["index_dist"].map("{:.1f}".format),
            "Matched Jevons": df["index_jev"].map("{:.1f}".format),
            "Any-stop sample": df["index_any"].map("{:.1f}".format),
            "Routes priced": df["routes_priced"],
        }
    )
    return md_table(out, "Table 5.3: Monthly Airfare Price Index by departure month (January 2027 = 100)")


def t_lead():
    df = csv("index_lead_time")
    days = {k: f"{a}–{b}" for k, (a, b) in config.LEAD_WINDOWS.items()}
    out = pd.DataFrame(
        {
            "Window": df["lead_window"],
            "Lead days": df["lead_window"].map(days),
            "Index": df["index"].map("{:.1f}".format),
            "Routes priced": df["routes_priced"],
            "Quotes": df["n_quotes"],
            "Geo. mean fare (INR)": df["avg_fare"].map(inr),
        }
    )
    return md_table(out, "Table 5.4: Lead-time index by advance-purchase window (T+30 = 100)")


def t_tests():
    df = csv("hypothesis_tests")
    out = pd.DataFrame(
        {
            "ID": df["id"],
            "Test": df["test"],
            "n": df["n"],
            "Statistic": df["statistic"],
            "p": df["p_value"].map(p_fmt),
            "Effect size": df["effect_size"]
            .str.replace("epsilon^2", "ε²", regex=False)
            .str.replace("rho", "ρ", regex=False),
            "Decision": df["decision"],
        }
    )
    return md_table(out, "Table 5.5: Results of hypothesis tests (α = 0.05)")


def t_factors():
    parts = []
    for name, label in [
        ("by_day_of_week", "Day of week"),
        ("by_carrier", "Carrier"),
        ("by_time_of_day", "Time of day"),
        ("by_festive", "Period"),
    ]:
        df = csv(name)
        key = df.columns[0]
        groups = df[key].astype(str)
        if name == "by_festive":
            groups = groups.map({"True": "Festive", "False": "Non-festive"})
        parts.append(
            pd.DataFrame(
                {
                    "Factor": [label] + [""] * (len(df) - 1),
                    "Group": groups,
                    "n": df["n"],
                    "Median fare (INR)": df["median_fare"].map(inr),
                    "vs route average": df["vs_route_avg_pct"].map("{:+.1f}%".format),
                }
            )
        )
    return md_table(pd.concat(parts), "Table 5.6: Fares by factor relative to the route average")


def pretty_term(term: str) -> str:
    m = re.match(r"C\((\w+), Treatment\('([^']+)'\)\)\[T\.(.+)\]", term)
    if not m:
        return "Festive period" if term == "festive" else term
    var, _, level = m.groups()
    if var == "airline":
        return config.AIRLINES.get(level, level)
    if var == "lead_window":
        return f"Window {level}"
    if var == "time_band":
        return level.split(" (")[0] + " departure"
    days = {"Mon": "Monday", "Wed": "Wednesday", "Thu": "Thursday", "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}
    return days.get(level, level)


def t_regression():
    df = csv("regression_coefficients", index_col=0)
    order = list(config.LEAD_WINDOWS)
    dows = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    def sort_key(term):
        m = re.search(r"\[T\.(.+)\]", term)
        level = m.group(1) if m else ""
        if "lead_window" in term:
            return (0, order.index(level))
        if "dow" in term:
            return (1, dows.index(level))
        if "airline" in term:
            return (2, level)
        if "time_band" in term:
            return (3, level)
        return (4, 0)

    df = df.loc[sorted(df.index, key=sort_key)]
    out = pd.DataFrame(
        {
            "Term": [pretty_term(t) for t in df.index],
            "Coefficient": df["coef"].map("{:.4f}".format),
            "SE": df["std_err"].map("{:.4f}".format),
            "Effect on fare": df["effect_pct"].map("{:+.1f}%".format),
            "p-value": df["p_value"].map(p_fmt),
        }
    )
    return md_table(
        out,
        "Table 5.7: OLS model of log fare with route fixed effects and HC3 standard errors "
        "(reference: T+30, Tuesday, IndiGo, day departure)",
    )


def t_collection():
    df = csv("index_collection_series")
    out = pd.DataFrame(
        {
            "Collection date": pd.to_datetime(df["collected_on"]).dt.strftime("%d %b %Y"),
            "Index": df["index"].map("{:.2f}".format),
            "Routes priced": df["routes_priced"],
            "Quotes": df["n_quotes"],
            "Geo. mean fare (INR)": df["avg_fare"].map(inr),
        }
    )
    return md_table(out, "Table 5.8: Collection-date series for departures 7–37 days ahead")


TABLES = {
    "cleaning": t_cleaning,
    "routes": t_routes,
    "monthly": t_monthly,
    "lead": t_lead,
    "tests": t_tests,
    "factors": t_factors,
    "regression": t_regression,
    "collection": t_collection,
}


# ------------------------------------------------------------------ text processing
def fill(text: str) -> str:
    text = re.sub(r"\{\{TABLE:(\w+)\}\}", lambda m: TABLES[m.group(1)](), text)
    text = re.sub(
        r"\{\{FILE:(\w+)\}\}",
        lambda m: (DATA / "tables" / f"{m.group(1)}.txt").read_text().rstrip(),
        text,
    )
    for key, value in details.items():
        text = text.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{[A-Z_:a-z]+\}\}", text)
    if leftover:
        raise SystemExit(f"Unfilled placeholders: {sorted(set(leftover))}")
    return text


# Blocks that start a line also consume their trailing newline; inline blocks do not.
FULL_BLOCK = re.compile(r"^<!-- full -->.*?<!-- /full -->\n|<!-- full -->.*?<!-- /full -->", re.S | re.M)
PORTAL_BLOCK = re.compile(r"^<!-- portal -->.*?<!-- /portal -->\n|<!-- portal -->.*?<!-- /portal -->", re.S | re.M)


def variant(text: str, full: bool) -> str:
    """Keep full-only blocks in the full report and portal-only blocks in the portal report."""
    keep, drop = ("full", PORTAL_BLOCK) if full else ("portal", FULL_BLOCK)
    text = drop.sub("", text)
    for marker in (f"<!-- {keep} -->", f"<!-- /{keep} -->"):
        text = re.sub(rf"^{marker}\n", "", text, flags=re.M).replace(marker, "")
    return text


SECTION = re.compile(r"^## (\d+)\.(\d+) ", re.M)


def renumber_sections(text: str) -> str:
    """Number level-2 sections consecutively within each chapter and update references."""
    mapping, counters = {}, {}
    for chap, num in SECTION.findall(text):
        counters[chap] = counters.get(chap, 0) + 1
        mapping[f"{chap}.{num}"] = f"{chap}.{counters[chap]}"
    text = SECTION.sub(lambda m: f"## {mapping[m.group(1) + '.' + m.group(2)]} ", text)
    return re.sub(r"\bSection (\d+\.\d+)\b", lambda m: f"Section {mapping.get(m.group(1), m.group(1))}", text)


CAPTION = re.compile(r"^(?:!\[|: )(Figure|Table) (\w+)\.(\d+):", re.M)


def renumber(text: str, per_chapter: bool = True) -> str:
    """Number figures and tables consecutively and update references to them."""
    mapping, counters = {}, {}
    for kind, chap, num in CAPTION.findall(text):
        key = (kind, chap if per_chapter else "")
        counters[key] = counters.get(key, 0) + 1
        mapping[f"{kind} {chap}.{num}"] = (
            f"{kind} {chap}.{counters[key]}" if per_chapter else f"{kind} {counters[key]}"
        )
    return re.sub(r"\b(Figure|Table) \w+\.\d+\b", lambda m: mapping.get(m.group(0), m.group(0)), text)


def check_references(text: str, label: str) -> None:
    captions = {f"{k} {c}.{n}" if c else f"{k} {n}" for k, c, n in re.findall(r"^(?:!\[|: )(Figure|Table) (?:(\w+)\.)?(\d+):", text, re.M)}
    cited = set(re.findall(r"\b(?:Figure|Table) (?:\w+\.)?\d+\b", text))
    missing = sorted(cited - captions)
    if missing:
        raise SystemExit(f"{label}: references without a matching caption: {missing}")


def with_widths(text: str) -> str:
    return re.sub(r"(!\[[^\]]*\]\([^)]+\))(?!\{)", r"\1{width=100%}", text)


def pandoc(args, text):
    return subprocess.run(
        ["pandoc", "--columns=100000", *args], input=text, text=True, capture_output=True, check=True, cwd=ROOT
    ).stdout


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def key(text: str) -> str:
    return re.sub(r"\s+", "", text)


# ------------------------------------------------------------------ PDF
def build_pdf(front: str, rest: str, target: Path, title: str, toc: bool = True) -> int:
    css = (BUILD / "report.css").read_text()
    body = pandoc(["-f", "markdown", "-t", "html5", "--wrap=none"], front)
    if toc:
        body += '\n<div data-custom-style="Front Heading"><p>Table of Contents</p></div>\n<div id="toc-slot"></div>\n'
    body += pandoc(["-f", "markdown", "-t", "html5", "--wrap=none"], rest)
    all_md = front + rest
    figures = re.findall(r"^!\[(Figure [^\]]+)\]", all_md, re.M)
    tables = re.findall(r"^: (Table [^\n]+)", all_md, re.M)
    headings = [
        (int(m.group(1)), html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip())
        for m in re.finditer(r"<h([12]) id=\"[^\"]+\"[^>]*>(.*?)</h\1>", body, re.S)
    ]

    def row(level, text, page):
        return (
            f'<div class="toc-row lvl{level}"><span>{html.escape(text)}</span>'
            f'<span class="dots"></span><span class="pg">{page}</span></div>'
        )

    def toc_html(pages):
        rows = [row(level, text, pages.get(key(text), "")) for level, text in headings]
        rows.append('<div class="list-heading">List of Figures</div>')
        rows += [row(2, text, pages.get(key(text), "")) for text in figures]
        rows.append('<div class="list-heading">List of Tables</div>')
        rows += [row(2, text, pages.get(key(text), "")) for text in tables]
        return "\n".join(rows)

    def render(pages, pdf):
        doc = (
            f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f'<base href="file://{ROOT}/"><style>{css}</style></head><body>'
            + body.replace('<div id="toc-slot"></div>', toc_html(pages))
            + "</body></html>"
        )
        page = BUILD / "report.html"
        page.write_text(doc)
        subprocess.run(["node", str(BUILD / "print-pdf.mjs"), str(page), str(pdf)], check=True, capture_output=True)

    def read_pages(pdf):
        reader = PdfReader(str(pdf))
        pages = {}

        def walk(items):
            for item in items:
                if isinstance(item, list):
                    walk(item)
                else:
                    # Wrapped headings lose their line-break space in the outline.
                    pages.setdefault(key(item.title), reader.get_destination_page_number(item) + 1)

        walk(reader.outline)
        texts = [norm(p.extract_text() or "") for p in reader.pages]
        first_body = min((pages.get(key(h), 1) for _, h in headings if h.startswith("Chapter")), default=1)
        for caption in figures + tables:
            needle = norm(caption)[:45]
            for index in range(first_body - 1, len(texts)):
                if needle in texts[index]:
                    pages[key(caption)] = index + 1
                    break
        return pages, len(reader.pages)

    if not toc:
        render({}, target)
        return len(PdfReader(str(target)).pages)
    tmp = BUILD / "pass1.pdf"
    render({}, tmp)
    pages, _ = read_pages(tmp)
    render(pages, target)
    check, count = read_pages(target)
    tmp.unlink()
    if check != pages:
        print("  note: page numbers shifted after inserting the TOC; running a third pass")
        render(check, target)
    return count


# ------------------------------------------------------------------ DOCX / DOC
def build_docx(front: str, rest: str, target: Path, title: str, toc: bool = True) -> None:
    md = front
    if toc:
        figures = re.findall(r"^!\[(Figure [^\]]+)\]", front + rest, re.M)
        tables = re.findall(r"^: (Table [^\n]+)", front + rest, re.M)
        md += (
            '\n\n::: {custom-style="Front Heading"}\nTable of Contents\n:::\n\n'
            "```{=openxml}\n"
            '<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            "<w:r><w:t>Right-click here and choose Update Field to build the table of contents.</w:t></w:r>"
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>\n'
            "```\n\n"
            + "**List of Figures**\n\n" + "\n".join(f"- {c}" for c in figures)
            + "\n\n**List of Tables**\n\n" + "\n".join(f"- {c}" for c in tables) + "\n"
        )
    md += "\n\n" + rest
    subprocess.run(
        [
            "pandoc", "--columns=100000", "-f", "markdown", "-t", "docx",
            f"--reference-doc={BUILD / 'reference.docx'}", f"--resource-path={ROOT}",
            "-o", str(target),
        ],
        input=md, text=True, check=True, cwd=ROOT,
    )
    document = Document(str(target))
    document.core_properties.title = title
    document.core_properties.author = details["STUDENT"]
    document.save(str(target))
    subprocess.run(["textutil", "-convert", "doc", str(target), "-output", str(target.with_suffix(".doc"))], check=True)


def docx_chars(path: Path) -> tuple[int, int]:
    document = Document(str(path))
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts += [cell.text for cell in row.cells]
    text = "\n".join(parts)
    return len(text), len(text.split())


# ------------------------------------------------------------------ extended abstract
EA_HEADINGS = {
    "b": "(b) Study Hypotheses",
    "c": "(c) Literature Review",
    "d": "(d) Research Methodology",
    "e": "(e) Results",
    "f": "(f) Implications for Theory and Practice",
}
HEADING = re.compile(r'^(#{1,3}) (.+?)(?:\s*\{ea="(\w)"\})?\s*$')


def strip_ea_tags(text: str) -> str:
    return re.sub(r'\s*\{ea="\w"\}', "", text)


def ea_sections(text: str) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {k: [] for k in EA_HEADINGS}
    current, level, lines = None, 0, []
    for line in text.splitlines() + ["# END"]:
        m = HEADING.match(line)
        if m and (current is None or len(m.group(1)) <= level):
            if current:
                groups[current].append("\n".join(lines).strip())
            current, lines = None, []
            if m.group(3):
                current, level = m.group(3), len(m.group(1))
                title = re.sub(r"^\d+(\.\d+)*\s+", "", m.group(2))
                lines = [f"## {title}"]
            continue
        if current:
            lines.append(line)
    return groups


def build_extended_abstract(portal_text: str) -> None:
    sections = ea_sections(portal_text)
    body = "# (a) Abstract\n\n" + fill((REPORT / "src-ea" / "abstract.md").read_text())
    for key, heading in EA_HEADINGS.items():
        body += f"\n\n# {heading}\n\n" + "\n\n".join(sections[key])
    refs = (SRC / "08-back.md").read_text()
    body += "\n\n" + FULL_BLOCK.sub("", refs)
    body = body.replace("described in Section 2.3", "described in the literature review")
    body = body.replace("the regression in Section 5.5", "the multivariate model")
    body = renumber(strip_ea_tags(body), per_chapter=False)
    check_references(body, "Extended abstract")
    front = fill(
        """::: {custom-style="Cover Text"}
EXTENDED ABSTRACT
:::

::: {custom-style="Cover Title"}
APIx
:::

::: {custom-style="Cover Subtitle"}
{{TITLE}}
:::

::: {custom-style="Cover Text"}
{{PROGRAM}}
:::

::: {custom-style="Cover Bold"}
{{STUDENT}}
:::

::: {custom-style="Cover Text"}
Enrollment Number: {{ENROLLMENT}}
:::

::: {custom-style="Cover Text"}
Under the guidance of {{GUIDE}}, {{ORG}}
:::

::: {custom-style="Cover Text"}
{{UNIVERSITY}}, {{MONTH_YEAR}}
:::
"""
    )
    body = with_widths(body)
    title = f"Extended Abstract: {details['TITLE']}"
    pdf = OUT / "APIx_Extended_Abstract.pdf"
    pages = build_pdf(front, "\n\n" + body, pdf, title, toc=False)
    docx = OUT / "APIx_Extended_Abstract.docx"
    build_docx(front, body, docx, title, toc=False)
    words = len(re.sub(r"\(#[^)]*\)|[#*|`>:-]", " ", body.split("# References")[0]).split())
    print(f"Extended abstract: {pages} pages, about {words:,} words before references -> {pdf.name}")


# ------------------------------------------------------------------ main
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="copy latest output/ tables and figures first")
    args = parser.parse_args()
    if args.refresh or not (DATA / "tables").exists():
        refresh_snapshot()
    OUT.mkdir(exist_ok=True)
    subprocess.run([sys.executable, str(BUILD / "make-reference.py")], check=True, capture_output=True)

    files = sorted(SRC.glob("*.md"))
    front_src = fill(files[0].read_text())
    rest_src = fill("\n\n".join(f.read_text() for f in files[1:]))

    for full in (False, True):
        name = f"{NAME}_Full" if full else NAME
        front = strip_ea_tags(variant(front_src, full))
        rest = with_widths(renumber(renumber_sections(strip_ea_tags(variant(rest_src, full)))))
        check_references(rest, name)
        title = details["TITLE"]
        pages = build_pdf(front, "\n\n" + rest, OUT / f"{name}.pdf", title)
        build_docx(front, rest, OUT / f"{name}.docx", title)
        chars, words = docx_chars(OUT / f"{name}.docx")
        size = (OUT / f"{name}.pdf").stat().st_size / 1e6
        print(f"{name}: {pages} pages, {words:,} words, {chars:,} characters, PDF {size:.2f} MB")
        if not full and chars > PORTAL_CHAR_LIMIT:
            print(f"  WARNING: portal report exceeds {PORTAL_CHAR_LIMIT:,} characters")
        if not full:
            # Plain text for pasting into a plagiarism checker.
            text = pandoc(["-f", "markdown", "-t", "plain", "--wrap=none"], front + "\n\n" + rest)
            (OUT / f"{name}.txt").write_text(re.sub(r"\n{3,}", "\n\n", text))

    build_extended_abstract(renumber_sections(variant(rest_src, False)))
    (BUILD / "report.html").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
