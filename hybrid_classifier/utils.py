import os
import re
from typing import Optional, Tuple

import chardet
import pandas as pd

AR_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
TATWEEL = "\u0640"

AR_NORMALIZATION_MAP = {
	"أ": "ا",
	"إ": "ا",
	"آ": "ا",
	"ى": "ي",
	"ي": "ي",
	"ئ": "ي",
	"ؤ": "و",
	"ة": "ه",
}

PUNCTUATION_PATTERN = re.compile(r"[\u0600-\u0605\u061B\u061F\u066A-\u066D\u06D4\-\.,\/\\!\?\(\)\[\]\{\}\|\+\=\*_\^%$#@~`:;\"']")
DIGITS_PATTERN = re.compile(r"[0-9\u0660-\u0669]+")
WHITESPACE_PATTERN = re.compile(r"\s+")


def normalize_arabic(text: str) -> str:
	if not isinstance(text, str):
		return ""
	text = text.strip()
	text = text.replace(TATWEEL, "")
	text = AR_DIACRITICS.sub("", text)
	for src, tgt in AR_NORMALIZATION_MAP.items():
		text = text.replace(src, tgt)
	text = PUNCTUATION_PATTERN.sub(" ", text)
	text = DIGITS_PATTERN.sub(" ", text)
	text = WHITESPACE_PATTERN.sub(" ", text)
	return text.strip()


def normalize_english(text: str) -> str:
	if not isinstance(text, str):
		return ""
	text = re.sub(r"\s+", " ", text.strip().lower())
	text = re.sub(r"[0-9]+", " ", text)
	text = re.sub(r"[^a-z\s]", " ", text)
	text = WHITESPACE_PATTERN.sub(" ", text)
	return text.strip()


def detect_encoding(path: str) -> Optional[str]:
	with open(path, 'rb') as f:
		raw = f.read(2000000)
	res = chardet.detect(raw)
	return res.get('encoding')


def load_input_any(path: str, max_rows: Optional[int] = None) -> pd.DataFrame:
	ext = os.path.splitext(path)[1].lower()
	if ext in [".csv", ".txt", ".tsv"]:
		enc = detect_encoding(path)
		delim = "," if ext == ".csv" else ("\t" if ext == ".tsv" else None)
		df = pd.read_csv(path, encoding=enc or 'utf-8', sep=delim, nrows=max_rows)
	elif ext in [".xlsx", ".xls"]:
		df = pd.read_excel(path, nrows=max_rows)
	else:
		raise ValueError(f"Unsupported file extension: {ext}")
	return df


AMBIGUOUS_MONTHLY_PATTERNS = [
	re.compile(r"\bالشهري\b"),
	re.compile(r"\bآل\s*ال?شهري\b"),
	re.compile(r"\bمن\s+شهر\s+الى\s+شهر\b"),
]

MONTHLY_KEYWORDS_AR = ["شهري", "شهريه", "سنه", "سنوي", "شهر"]


def is_ambiguous_monthly(name_ar_norm: str) -> bool:
	if not name_ar_norm:
		return False
	if any(p.search(name_ar_norm) for p in AMBIGUOUS_MONTHLY_PATTERNS):
		return True
	# If the monthly keyword appears as a surname-like token
	if " الشهري" in name_ar_norm or name_ar_norm.startswith("الشهري"):
		return True
	return False