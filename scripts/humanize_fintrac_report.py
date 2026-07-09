"""Humanize the FinTrac final report draft via humanizeai.pro.

Workflow
--------
1. Read ``docs/FinTrac_Final_Report_Draft.docx`` and walk the body in
   document order, grouping every body paragraph + eligible table cell
   under the most-recent Heading paragraph. This produces one "section"
   per heading (e.g. "Abstract", "1.1 Project Briefing", "2. Aim and
   Objectives", etc.). Titles, headings, table header rows, and short
   label cells are left untouched because the user asked for "titles
   excluded".
2. For each section whose body content totals at least ``MIN_SECTION_WORDS``
   words (humanizeai.pro rejects requests under 30 words), submit the
   whole section in ONE request to the Free + Standard humanizer with the
   items joined by blank lines.
3. Capture the ``POST https://www.humanizeai.pro/api/process`` response
   off the network (same data you see in DevTools -> Network -> process
   -> Response), pull ``result[0].text``, and split it back on blank
   lines. When the count matches the section's item count we map 1:1.
   When it doesn't (because the humanizer occasionally merges or splits
   paragraphs) we fall back to per-item submission for that section only,
   so paragraphs never drift across heading boundaries.
4. Write the humanized text into a clone of the original document so that
   styles, headings, lists, tables, page breaks, headers, and footers stay
   intact. The output is ``docs/FinTrac_Final_Report_Draft_Humanized.docx``.

The browser opens in **headed** mode so you can solve any captcha or
Cloudflare challenge on the first run. Results are cached per section
(and per item, in fallback mode) in ``docs/.humanize_cache.json`` so the
run is fully resumable: closing the browser, Ctrl+C, or rerunning all
just pick up where they left off.

Usage
-----
    python3 scripts/humanize_fintrac_report.py             # full run
    python3 scripts/humanize_fintrac_report.py --dry-run   # show section plan
    python3 scripts/humanize_fintrac_report.py --raw-out out.txt   # also dump raw blob
    python3 scripts/humanize_fintrac_report.py --limit 3   # only first 3 sections
    python3 scripts/humanize_fintrac_report.py --from N    # start from section N (1-based)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[1]
INPUT_DOCX = REPO_ROOT / "docs" / "FinTrac_Final_Report_Draft.docx"
OUTPUT_DOCX = REPO_ROOT / "docs" / "FinTrac_Final_Report_Draft_Humanized.docx"
CACHE_FILE = REPO_ROOT / "docs" / ".humanize_cache.json"
PROFILE_DIR = Path.home() / ".humanizeai-profile"

URL = "https://www.humanizeai.pro/"

# Styles that should NEVER be sent for humanizing - they are "titles".
TITLE_STYLES = {
    "Heading 1",
    "Heading 2",
    "Heading 3",
    "Heading 4",
    "Title",
    "Subtitle",
    "TOC Heading",
}

# Paragraphs / table cells shorter than this many words are also skipped
# (e.g. "Iteration", "1", "Student Name") - they look like labels.
MIN_WORDS = 12

# humanizeai.pro Free tier rejects requests under 30 words. If a section's
# total body content is below this, we skip humanizing it (the originals
# are kept as-is in the output docx).
MIN_SECTION_WORDS = 30

# humanizeai.pro Free tier silently rejects requests above ~4000 words.
# If a single section is bigger than this we slice it into sub-batches.
MAX_SECTION_WORDS = 3800

# Blank-line separator used between paragraphs in both the request and
# the response.
PARA_SEP = "\n\n"
PARA_SPLIT_RE = re.compile(r"\n{2,}")

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


# ---------------------------------------------------------------------------
# Document parsing
# ---------------------------------------------------------------------------


@dataclass
class Item:
    """A single piece of text to humanize, anchored to its docx location."""

    key: str            # "para:<idx>" or "cell:<ti>:<ri>:<ci>:<pi>"
    text: str
    style: str
    word_count: int
    humanized: str | None = None


@dataclass
class Section:
    """A heading plus all of its body items (paragraphs + table cells)."""

    heading_text: str  # text of the most recent heading (or "<preamble>")
    heading_level: int  # 0 = preamble, 1 = Heading 1, 2 = Heading 2, ...
    items: list[Item]

    @property
    def total_words(self) -> int:
        return sum(it.word_count for it in self.items)


def _word_count(text: str) -> int:
    return len(re.findall(r"\S+", text))


def _looks_like_title(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return True
    words = stripped.split()
    if len(words) <= 8 and stripped == stripped.title():
        return True
    if stripped.endswith(":") and len(words) <= 6:
        return True
    return False


def _heading_level(style_name: str) -> int | None:
    """Return 1/2/3/... for Heading N styles, else None."""
    m = re.match(r"Heading\s+(\d+)", style_name)
    if m:
        return int(m.group(1))
    if style_name == "Title":
        return 1
    if style_name == "Subtitle":
        return 2
    return None


def _walk_body(doc: Document):
    """Yield ``('para', paragraph_index, paragraph)`` / ``('table', table_index,
    table)`` tuples in document order."""
    para_by_elem = {p._element: (i, p) for i, p in enumerate(doc.paragraphs)}
    tbl_by_elem = {t._element: (i, t) for i, t in enumerate(doc.tables)}
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            hit = para_by_elem.get(child)
            if hit is not None:
                yield ("para", hit[0], hit[1])
        elif child.tag == qn("w:tbl"):
            hit = tbl_by_elem.get(child)
            if hit is not None:
                yield ("table", hit[0], hit[1])


def collect_sections(doc: Document) -> list[Section]:
    """Group body items under their nearest preceding heading."""
    sections: list[Section] = [Section("<preamble>", 0, [])]
    current = sections[0]

    for kind, idx, obj in _walk_body(doc):
        if kind == "para":
            p: Paragraph = obj
            style = p.style.name
            text = p.text.strip()
            lvl = _heading_level(style)
            if lvl is not None and text:
                # Start a new section.
                current = Section(text, lvl, [])
                sections.append(current)
                continue
            if not text or style in TITLE_STYLES:
                continue
            wc = _word_count(text)
            if wc < MIN_WORDS or _looks_like_title(text):
                continue
            current.items.append(Item(f"para:{idx}", text, style, wc))
        elif kind == "table":
            tbl: Table = obj
            for ri, row in enumerate(tbl.rows):
                if ri == 0:
                    continue  # header row: column labels
                for ci, cell in enumerate(row.cells):
                    for pi, p in enumerate(cell.paragraphs):
                        if p.style.name in TITLE_STYLES:
                            continue
                        text = p.text.strip()
                        if not text:
                            continue
                        wc = _word_count(text)
                        if wc < MIN_WORDS:
                            continue
                        current.items.append(
                            Item(f"cell:{idx}:{ri}:{ci}:{pi}", text, p.style.name, wc)
                        )

    # Drop empty sections (e.g. headings with no body) for clean reporting.
    return [s for s in sections if s.items]


def all_items(sections: list[Section]) -> list[Item]:
    out: list[Item] = []
    for s in sections:
        out.extend(s.items)
    return out


# ---------------------------------------------------------------------------
# Cache helpers (so re-runs are free if the input hasn't changed)
# ---------------------------------------------------------------------------


def _hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def load_cache() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text("utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def cache_get(cache: dict, original_text: str) -> str | None:
    """Look up a humanized result; treat entries that equal the original
    (i.e. failures cached by older buggy code) as a miss so we retry."""
    val = cache.get(_hash(original_text))
    if val is None:
        return None
    if val.strip() == original_text.strip():
        return None
    return val


def save_cache(cache: dict) -> None:
    CACHE_FILE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), "utf-8")


# ---------------------------------------------------------------------------
# Humanizer driver (Playwright)
# ---------------------------------------------------------------------------


class HumanizerSession:
    """Wraps a Playwright Chromium session against humanizeai.pro."""

    def __init__(self, headless: bool = False) -> None:
        from playwright.sync_api import sync_playwright

        self._pw = sync_playwright().start()
        PROFILE_DIR.mkdir(exist_ok=True)
        self.ctx = self._pw.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=headless,
            slow_mo=80,
            viewport={"width": 1366, "height": 900},
            user_agent=USER_AGENT,
            locale="en-US",
            args=["--disable-blink-features=AutomationControlled"],
        )
        self.page = self.ctx.pages[0] if self.ctx.pages else self.ctx.new_page()
        self._last_response: dict | None = None
        self.page.on("response", self._on_response)

        self.page.goto(URL, wait_until="domcontentloaded")
        self.page.wait_for_timeout(2500)
        self._dismiss_login_modal()
        self._select_modes()

    def close(self) -> None:
        try:
            self.ctx.close()
        finally:
            self._pw.stop()

    # ---- mode selection ----

    def _select_modes(self) -> None:
        """Make sure Free + Standard are the active modes."""
        for label in ("Free", "Standard"):
            try:
                loc = self.page.locator(
                    f'li.ModeSelection_item__HZ8DY:has-text("{label}")'
                ).first
                loc.click(timeout=2000)
                self.page.wait_for_timeout(120)
            except Exception:
                pass  # already selected or layout changed

    # ---- modal dismissal ----

    def _dismiss_login_modal(self) -> bool:
        """Close the sign-up / login pop-up by clicking its X.

        Returns True if a modal was found and closed.
        """
        # 1) Wait briefly for a modal to materialise.
        self.page.wait_for_timeout(500)

        # 2) Try the most likely X-close selectors. The pop-up's close button
        #    is usually a button with an SVG / aria-label "Close" inside a
        #    container whose class name includes "Modal" or "Promo".
        candidate_selectors = [
            'div[class*="Modal_modal"] button[aria-label*="lose"]',
            'div[class*="Modal_modal"] button[aria-label*="ismiss"]',
            'div[class*="SignUpPromoModal"] button[aria-label*="lose"]',
            'div[class*="PromoModal"] button[aria-label*="lose"]',
            'div[class*="Modal_modal"] button[class*="close" i]',
            'div[class*="SignUpPromoModal"] button[class*="close" i]',
            'div[class*="PromoModal"] button[class*="close" i]',
            'div[class*="Modal_modal"] [class*="closeIcon" i]',
            'div[class*="Modal_modal"] [class*="closeButton" i]',
            # Last resort: any small icon-button inside a visible modal.
            'div[class*="Modal_modal"] button:has(svg)',
            'div[class*="SignUpPromoModal"] button:has(svg)',
        ]
        for sel in candidate_selectors:
            try:
                btn = self.page.locator(sel).first
                if btn.count() and btn.is_visible():
                    btn.click(timeout=1500, force=True)
                    self.page.wait_for_timeout(300)
                    return True
            except Exception:
                continue

        # 3) Try pressing Escape.
        try:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(200)
        except Exception:
            pass

        # 4) If a modal overlay is still there, nuke it from the DOM. This
        #    is safe because the modal is purely a promo overlay - the
        #    underlying editor remains functional.
        removed = self.page.evaluate(
            """
            () => {
              const selectors = [
                '[class*="SignUpPromoModal"]',
                '[class*="PromoModal"]',
                '[class*="Modal_modal"]',
                '[class*="Modal_modalOverlay"]',
                '[class*="Modal_blurredOverlay"]',
                '[class*="Modal_overlay"]',
              ];
              let n = 0;
              for (const s of selectors) {
                for (const el of document.querySelectorAll(s)) {
                  el.remove();
                  n += 1;
                }
              }
              return n;
            }
            """
        )
        return bool(removed)

    # ---- network handler ----

    def _on_response(self, resp) -> None:
        try:
            if "/api/process" not in resp.url:
                return
            if resp.request.method != "POST":
                return
            if resp.status != 200:
                return  # ignore 403/rate-limit responses; wait for a real success
            try:
                self._last_response = resp.json()
            except Exception:
                self._last_response = {"_raw": resp.text(), "_status": resp.status}
        except Exception as exc:  # pragma: no cover - defensive
            print(f"[warn] response handler error: {exc}", file=sys.stderr)

    # ---- core humanize call ----

    def reset_page(self) -> None:
        """Reload the page so the textarea/button are in a fresh state.

        The site disables the Humanize button after a successful run until
        the input is meaningfully changed, and the previous output stays
        rendered until reload. Calling this before each batch is the
        simplest way to guarantee a clean state.
        """
        self.page.goto(URL, wait_until="domcontentloaded")
        self.page.wait_for_timeout(1500)
        self._dismiss_login_modal()
        self._select_modes()

    @staticmethod
    def _timeout_for_words(word_count: int) -> int:
        """Scale wait time with payload; cap so short items don't hang 3 minutes."""
        return min(90, max(35, word_count // 3 + 25))

    def humanize(self, text: str, timeout_s: int | None = None, reset: bool = True) -> str:
        """Submit ``text`` and return ``result[0].text`` from /api/process."""
        wc = len(text.split())
        if timeout_s is None:
            timeout_s = self._timeout_for_words(wc)

        if reset:
            self.reset_page()
        self._last_response = None
        self._dismiss_login_modal()

        ta = self.page.locator('textarea[placeholder*="Paste your text here"]').first
        ta.click(timeout=10000)
        ta.fill(text)
        self.page.wait_for_timeout(400)

        self._dismiss_login_modal()
        self.page.locator('button:has-text("Humanize AI")').first.click(force=True, timeout=10000)
        print(
            f"[humanize] submitted {wc}w, waiting for /api/process "
            f"(up to {timeout_s}s, reset={'yes' if reset else 'no'})...",
            flush=True,
        )

        start = time.time()
        last_heartbeat = start
        deadline = start + timeout_s
        while time.time() < deadline:
            if self._last_response is not None:
                break
            now = time.time()
            if now - last_heartbeat >= 15:
                elapsed = int(now - start)
                print(
                    f"[humanize]   ... still waiting ({elapsed}s / {timeout_s}s)",
                    flush=True,
                )
                last_heartbeat = now
            self.page.wait_for_timeout(500)
        if self._last_response is None:
            raise TimeoutError(f"No /api/process response within {timeout_s}s")

        return self._extract_text(self._last_response)

    @staticmethod
    def _extract_text(payload: dict) -> str:
        if not isinstance(payload, dict):
            raise ValueError(f"Unexpected response type: {type(payload)}")
        if payload.get("_raw"):
            raise RuntimeError(
                f"Non-JSON response (status {payload.get('_status')}): "
                f"{payload['_raw'][:300]}"
            )
        result = payload.get("result")
        if not isinstance(result, list) or not result:
            raise ValueError(f"No 'result' array in response: {str(payload)[:300]}")
        first = result[0]
        if isinstance(first, dict) and "text" in first:
            return first["text"]
        if isinstance(first, str):
            return first
        raise ValueError(f"Unrecognised result entry: {first!r}")


# ---------------------------------------------------------------------------
# Paragraph mapping
# ---------------------------------------------------------------------------




# ---------------------------------------------------------------------------
# Docx rebuild
# ---------------------------------------------------------------------------


def _replace_paragraph_text(paragraph: Paragraph, new_text: str) -> None:
    """Replace paragraph text while preserving the first run's formatting."""
    runs = paragraph.runs
    if not runs:
        paragraph.add_run(new_text)
        return
    first = runs[0]
    first.text = new_text
    for extra in runs[1:]:
        extra._element.getparent().remove(extra._element)


def write_humanized_docx(items: list[Item], src: Path, dst: Path) -> None:
    doc = Document(str(src))
    by_key = {it.key: it for it in items if it.humanized is not None}

    for idx, p in enumerate(doc.paragraphs):
        it = by_key.get(f"para:{idx}")
        if it is None:
            continue
        _replace_paragraph_text(p, it.humanized or it.text)

    for ti, tbl in enumerate(doc.tables):
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                for pi, p in enumerate(cell.paragraphs):
                    it = by_key.get(f"cell:{ti}:{ri}:{ci}:{pi}")
                    if it is None:
                        continue
                    _replace_paragraph_text(p, it.humanized or it.text)

    doc.save(str(dst))


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------


def _log(msg: str) -> None:
    print(f"[humanize] {msg}", flush=True)


class BrowserClosed(RuntimeError):
    """The user closed the browser window; abort the run."""


def _is_browser_closed_error(exc: Exception) -> bool:
    """Return True if ``exc`` indicates the browser/page was closed."""
    msg = str(exc).lower()
    return (
        "target page" in msg
        or "browser has been closed" in msg
        or "browser closed" in msg
        or "targetclosederror" in msg
        or exc.__class__.__name__ == "TargetClosedError"
    )


def chunk_items(items: list[Item], max_words: int) -> list[list[Item]]:
    """Split items into word-bounded chunks without breaking a single item."""
    chunks: list[list[Item]] = []
    current: list[Item] = []
    current_wc = 0
    for it in items:
        if it.word_count > max_words:
            if current:
                chunks.append(current)
                current = []
                current_wc = 0
            chunks.append([it])
            continue
        if current and current_wc + it.word_count > max_words:
            chunks.append(current)
            current = [it]
            current_wc = it.word_count
        else:
            current.append(it)
            current_wc += it.word_count
    if current:
        chunks.append(current)
    return chunks


def _humanize_with_retry(
    session: HumanizerSession,
    text: str,
    label: str,
    *,
    reset: bool = True,
) -> str:
    """Call session.humanize() with retry. Returns blob or empty string.

    Raises ``BrowserClosed`` immediately if the page/context was closed.
    On timeout, the next attempt always reloads the page (``reset=True``).
    """
    attempts = 0
    last_err: Exception | None = None
    do_reset = reset
    while attempts < 3:
        attempts += 1
        try:
            blob = session.humanize(text, reset=do_reset)
            if not blob.strip():
                raise ValueError("empty response text")
            return blob
        except Exception as exc:
            if _is_browser_closed_error(exc):
                raise BrowserClosed(str(exc)) from exc
            last_err = exc
            _log(f"{label}: attempt {attempts} failed: {exc}")
            do_reset = True  # hung page or timeout -> full reload next try
            time.sleep(2)
    _log(f"{label}: giving up after 3 attempts (last error: {last_err})")
    return ""


def _apply_blob_to_items(items: list[Item], blob: str, cache: dict) -> bool:
    """Map humanized blob to items 1:1. Returns True on success."""
    parts = split_paragraphs(blob)
    if len(parts) != len(items):
        return False
    for it, out in zip(items, parts):
        it.humanized = out
        cache[_hash(it.text)] = out
    save_cache(cache)
    return True


def _process_item_batch(
    session: HumanizerSession,
    items: list[Item],
    label: str,
    cache: dict,
    *,
    reset_first: bool,
) -> list[str]:
    """Humanize a batch of items; return blob strings for raw output assembly."""
    if not items:
        return []
    if sum(it.word_count for it in items) < MIN_SECTION_WORDS:
        for it in items:
            it.humanized = it.text
        return [it.text for it in items]

    if all(cache_get(cache, it.text) is not None for it in items):
        for it in items:
            it.humanized = cache_get(cache, it.text)
        _log(f"{label}: per-item cache hit")
        return [it.humanized or "" for it in items]

    joined = PARA_SEP.join(it.text for it in items)
    _log(f"{label}: submitting {len(items)} items ({sum(it.word_count for it in items)}w)...")
    blob = _humanize_with_retry(session, joined, label, reset=reset_first)
    if blob and _apply_blob_to_items(items, blob, cache):
        _log(f"{label}: 1:1 mapping ok ({len(blob.split())}w out)")
        return [it.humanized or "" for it in items]

    if blob:
        parts = split_paragraphs(blob)
        _log(
            f"{label}: got {len(parts)} paragraphs for {len(items)} items - "
            f"trying smaller chunks (avoid slow per-item mode)"
        )
        if len(items) > 1:
            mid = len(items) // 2
            left = _process_item_batch(
                session, items[:mid], f"{label} [chunk A]", cache, reset_first=True
            )
            right = _process_item_batch(
                session, items[mid:], f"{label} [chunk B]", cache, reset_first=False
            )
            return left + right

    # Last resort: per-item (no page reload between items — much faster).
    _log(f"{label}: per-item fallback for {len(items)} item(s)")
    out: list[str] = []
    need_reset = True
    for ii, it in enumerate(items, start=1):
        item_label = f"{label}  item {ii}/{len(items)} ({it.word_count}w)"
        cached = cache_get(cache, it.text)
        if cached is not None:
            it.humanized = cached
            out.append(cached)
            _log(f"{item_label}: cache hit")
            need_reset = False
            continue
        if it.word_count < MIN_SECTION_WORDS:
            _log(f"{item_label}: <{MIN_SECTION_WORDS}w - keeping original")
            it.humanized = it.text
            out.append(it.text)
            continue
        single = _humanize_with_retry(
            session, it.text, item_label, reset=need_reset
        )
        need_reset = False
        if not single:
            _log(f"{item_label}: keeping original (failed)")
            it.humanized = it.text
            out.append(it.text)
            continue
        it.humanized = single.strip()
        cache[_hash(it.text)] = it.humanized
        save_cache(cache)
        out.append(it.humanized)
    return out


def _process_section(
    session_holder: list[HumanizerSession | None],
    sec: Section,
    sec_index: int,
    sec_count: int,
    cache: dict,
    headless: bool,
) -> str:
    """Humanize all body items under one heading (chunked if very large)."""
    label = (
        f"section {sec_index}/{sec_count} [{sec.heading_text[:48]}] "
        f"({len(sec.items)} items, {sec.total_words}w)"
    )

    if sec.total_words < MIN_SECTION_WORDS:
        _log(f"{label}: <{MIN_SECTION_WORDS} words - leaving originals as-is")
        for it in sec.items:
            it.humanized = it.text
        return PARA_SEP.join(it.text for it in sec.items)

    if len(sec.items) > 15 and sec.heading_level == 0:
        _log(
            f"{label}: no Word headings detected — processing in ~{MAX_SECTION_WORDS}w "
            f"chunks (add Heading 1/2 styles in Word for faster, cleaner runs)"
        )

    if session_holder[0] is None:
        session_holder[0] = HumanizerSession(headless=headless)
    session = session_holder[0]

    chunks = chunk_items(sec.items, MAX_SECTION_WORDS)
    all_parts: list[str] = []
    for ci, chunk in enumerate(chunks, start=1):
        chunk_label = (
            f"{label} part {ci}/{len(chunks)}"
            if len(chunks) > 1
            else label
        )
        parts = _process_item_batch(
            session,
            chunk,
            chunk_label,
            cache,
            reset_first=(ci == 1),
        )
        all_parts.extend(parts)
    return PARA_SEP.join(all_parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=INPUT_DOCX, help="Source docx")
    parser.add_argument("--output", type=Path, default=OUTPUT_DOCX, help="Destination docx")
    parser.add_argument("--limit", type=int, default=None,
                        help="Only process the first N sections (useful for testing)")
    parser.add_argument("--from", dest="from_index", type=int, default=1,
                        help="Start from section N (1-based). Items before N are still "
                             "read from the cache when writing the docx")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show the section plan but don't open the browser")
    parser.add_argument("--headless", action="store_true",
                        help="Run browser headless (NOT recommended)")
    parser.add_argument("--raw-out", type=Path, default=None,
                        help="If set, also write the concatenated raw humanized blob "
                             "(sections joined by blank lines) to this file")
    args = parser.parse_args()

    if not args.input.exists():
        _log(f"ERROR: input file not found: {args.input}")
        return 2

    _log(f"Reading {args.input}")
    src_doc = Document(str(args.input))
    sections = collect_sections(src_doc)
    total_items = sum(len(s.items) for s in sections)
    total_words = sum(s.total_words for s in sections)
    _log(
        f"Collected {len(sections)} sections / {total_items} items / "
        f"{total_words} words"
    )

    if args.dry_run:
        for i, sec in enumerate(sections, start=1):
            tag = "SKIP" if sec.total_words < MIN_SECTION_WORDS else "humanize"
            _log(
                f"  section {i:3d} [H{sec.heading_level}] {sec.heading_text[:60]:60s} "
                f"{len(sec.items):3d} items {sec.total_words:5d}w  -> {tag}"
            )
        return 0

    cache = load_cache()
    start_idx = max(1, args.from_index) - 1
    end_idx = len(sections)
    if args.limit is not None:
        end_idx = min(len(sections), start_idx + args.limit)
    _log(f"Processing sections {start_idx + 1}..{end_idx} of {len(sections)}")

    raw_blobs: list[str] = []
    session_holder: list[HumanizerSession | None] = [None]
    aborted = False
    try:
        for i in range(start_idx, end_idx):
            try:
                blob = _process_section(
                    session_holder,
                    sections[i],
                    sec_index=i + 1,
                    sec_count=len(sections),
                    cache=cache,
                    headless=args.headless,
                )
                raw_blobs.append(blob)
            except BrowserClosed as exc:
                _log(f"ABORT: browser was closed ({exc}); stopping.")
                _log("Re-run the script to resume from cache.")
                aborted = True
                break
    finally:
        if session_holder[0] is not None:
            try:
                session_holder[0].close()
            except Exception:
                pass

    # Fill in any items outside the process range from cache so the docx
    # can still be rebuilt end-to-end when --limit / --from are used.
    for sec in sections:
        for it in sec.items:
            if it.humanized is None:
                it.humanized = cache_get(cache, it.text) or it.text

    if args.raw_out:
        args.raw_out.write_text(PARA_SEP.join(raw_blobs), "utf-8")
        _log(f"Wrote concatenated raw humanized blob to {args.raw_out}")

    items = all_items(sections)
    _log(f"Writing humanized docx to {args.output}")
    write_humanized_docx(items, args.input, args.output)
    _log("Done." if not aborted else "Stopped early; partial output written.")
    return 0 if not aborted else 1


def split_paragraphs(blob: str) -> list[str]:
    """Split the humanized blob on blank lines."""
    return [seg.strip() for seg in PARA_SPLIT_RE.split(blob) if seg.strip()]


if __name__ == "__main__":
    sys.exit(main())
