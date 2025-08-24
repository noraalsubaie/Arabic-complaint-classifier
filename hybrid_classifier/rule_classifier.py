from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .dictionaries import (
	CATEGORY_PRIORITY,
	KEYWORDS_AR,
	KEYWORDS_EN,
	HOUSING,
	YEARLY_MONTHLY,
	DMC,
	PRIVATE,
	OTHER,
)
from .utils import normalize_arabic, normalize_english, is_ambiguous_monthly


@dataclass
class RuleResult:
	category: Optional[str]
	matched_categories: List[str]
	ambiguous: bool
	reason: str


class RuleBasedClassifier:
	def __init__(self) -> None:
		self.keyword_priority_en = KEYWORDS_EN
		self.keyword_priority_ar = KEYWORDS_AR
		self.category_priority = CATEGORY_PRIORITY

	def classify_name(self, name: str) -> RuleResult:
		name_en = normalize_english(name)
		name_ar = normalize_arabic(name)

		matches: List[str] = []
		debug: List[str] = []

		# Arabic search
		for category, keywords in self.keyword_priority_ar.items():
			for kw in keywords:
				if kw in name_ar:
					matches.append(category)
					debug.append(f"AR:{kw}")
					break

		# English search
		for category, keywords in self.keyword_priority_en.items():
			for kw in keywords:
				kw_norm = kw.lower()
				if kw_norm in name_en:
					matches.append(category)
					debug.append(f"EN:{kw_norm}")
					break

		ambiguous = False

		# Exception for monthly ambiguity in Arabic
		if any(kw in name_ar for kw in ["شهري", "شهريه", "شهر", "سنوي", "سنه"]):
			if is_ambiguous_monthly(name_ar):
				ambiguous = True
				debug.append("EXC:ambiguous_monthly")
				# Remove YEARLY_MONTHLY from matches so VQC can decide
				matches = [m for m in matches if m != YEARLY_MONTHLY]

		# Deduplicate
		matches = list(dict.fromkeys(matches))

		if len(matches) == 0:
			# If no match at all, default to OTHER
			return RuleResult(category=OTHER, matched_categories=[], ambiguous=False, reason="none_matched")

		if len(matches) > 1:
			# Multiple categories matched: choose by priority but also mark conflict
			ambiguous = True
			best = sorted(matches, key=lambda c: self.category_priority.get(c, 999))[0]
			return RuleResult(category=best, matched_categories=matches, ambiguous=ambiguous, reason="conflict")

		# Single match
		return RuleResult(category=matches[0], matched_categories=matches, ambiguous=ambiguous, reason=",".join(debug))