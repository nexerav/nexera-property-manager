# Copyright (C) 2026 Nexera Ventures
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Read an address off a municipal rates statement.

The file never leaves the machine: pypdf reads the text layer in memory and the bytes are dropped
when the request ends. A scanned statement has no text layer, and reading one needs OCR, which is a
Premium feature, so that case is refused with a sentence a landlord can act on.

The reader is layout-agnostic on purpose. Every municipality prints its statement differently, so
nothing here depends on a column position, a table, or a fixed label. It looks for the shape of an
address in South Africa: a street number, a street name, and a street type, with an optional unit,
stand, or erf marker nearby. The owner confirms the result on screen before anything is saved.
"""

import re
from io import BytesIO

try:  # pragma: no cover - covered through the public functions
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - requirements.txt pins it
    PdfReader = None

MAX_BYTES = 5_000_000
MAX_PAGES = 10
MAX_CANDIDATES = 20

STREET_TYPES = (
    "street", "st", "road", "rd", "avenue", "ave", "drive", "dr", "lane", "ln",
    "close", "crescent", "cres", "way", "boulevard", "blvd", "place", "pl",
    "court", "ct", "terrace", "circle", "square", "sq", "gardens", "park",
)
UNIT_WORDS = ("unit", "stand", "erf", "portion", "flat", "apartment", "suite", "shop", "plot")
LABELS = ("address:", "property:", "site:", "premises:", "stand address:", "situated at")
NOISE = (
    "vat", "total", "balance", "account", "meter", "reading", "due date", "invoice",
    "statement", "payment", "arrear", "interest", "deposit", "rateable",
)

STREET = re.compile(r"\b(" + "|".join(STREET_TYPES) + r")\b\.?", re.IGNORECASE)
NUMBERED = re.compile(r"^\s*\d{1,5}[a-z]?\b", re.IGNORECASE)
UNIT = re.compile(r"\b(" + "|".join(UNIT_WORDS) + r")\s*([0-9]{1,5}[a-z]?)\b", re.IGNORECASE)
MONEY = re.compile(r"\bR\s?\d|\b\d[\d\s]*[.,]\d{2}\b")
DATE = re.compile(r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b|\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b")


class StatementError(Exception):
    """A refusal the screen can show word for word."""


def extract_text(blob):
    """Return the text layer of a PDF, or raise StatementError with a plain reason."""
    if not blob:
        raise StatementError("Choose a PDF first.")
    if len(blob) > MAX_BYTES:
        raise StatementError("Keep the statement under 5 MB.")
    if not bytes(blob[:5]).startswith(b"%PDF-"):
        raise StatementError("That is not a PDF. Export the statement as PDF and try again.")
    if PdfReader is None:
        raise StatementError("This install cannot read PDFs. Type the property in below.")
    try:
        reader = PdfReader(BytesIO(blob))
        if getattr(reader, "is_encrypted", False):
            try:
                reader.decrypt("")
            except Exception:  # noqa: BLE001 - any failure means we cannot read it
                raise StatementError(
                    "This PDF is password protected. Open it, print or export it as a plain PDF, then upload that."
                )
        pages = list(reader.pages)[:MAX_PAGES]
        text = "\n".join((page.extract_text() or "") for page in pages)
    except StatementError:
        raise
    except Exception:  # noqa: BLE001 - a broken file must not reach the screen as a stack trace
        raise StatementError("This PDF could not be read. Try exporting it again.")
    if not text.strip():
        raise StatementError(
            "This PDF is a picture. Reading it needs OCR, which is a Premium feature. "
            "Type the property in below."
        )
    return text


def find_addresses(text):
    """Return address candidates found in the text, best first, with no duplicates."""
    lines = [_tidy(line) for line in (text or "").splitlines()]
    lines = [line for line in lines if line]
    found = []
    seen = set()
    for index, line in enumerate(lines):
        candidate = _strip_label(line)
        if not _looks_like_address(candidate):
            continue
        address = _pretty(_with_locality(candidate, lines, index))
        unit = _unit_marker(line)
        if not unit and index:
            unit = _unit_marker(lines[index - 1])
        # A block of units shares one street address, so the unit is part of the
        # identity. Without it, Unit 3 and Unit 4 collapse into one row.
        key = re.sub(r"[^a-z0-9]", "", f"{unit} {address}".casefold())
        if not key or key in seen:
            continue
        seen.add(key)
        name = f"{_pretty(unit)} - {address}" if unit else address
        found.append({
            "name": name[:120],
            "address": address[:200],
            "confidence": "high" if NUMBERED.search(candidate) else "low",
        })
        if len(found) >= MAX_CANDIDATES:
            break
    return found


def _tidy(line):
    return re.sub(r"\s+", " ", (line or "").replace("\u00a0", " ")).strip(" \t.,;:-")


def _strip_label(line):
    lowered = line.casefold()
    for label in LABELS:
        if lowered.startswith(label):
            return line[len(label):].strip(" :")
    return line


def _looks_like_address(line):
    if not (5 <= len(line) <= 120):
        return False
    if not STREET.search(line):
        return False
    if not any(char.isdigit() for char in line):
        return False
    if MONEY.search(line) or DATE.search(line):
        return False
    lowered = line.casefold()
    return not any(word in lowered for word in NOISE)


def _with_locality(line, lines, index):
    """Append the next line when it looks like a suburb or city, never when it does not."""
    if index + 1 >= len(lines):
        return line
    following = _strip_label(lines[index + 1])
    if not (3 <= len(following) <= 60):
        return line
    if any(char.isdigit() for char in following):
        return line
    lowered = following.casefold()
    if any(word in lowered for word in NOISE) or STREET.search(following):
        return line
    if line.casefold().endswith(lowered):
        return line
    return f"{line}, {following}"


def _unit_marker(line):
    match = UNIT.search(line or "")
    if not match:
        return ""
    return f"{match.group(1)} {match.group(2)}"


def _pretty(line):
    """A statement prints in capitals; a form reads better in title case."""
    if line and line.isupper():
        return line.title()
    return line
