from typing import Dict, List, Optional, Tuple

import pandas as pd
from sklearn.model_selection import train_test_split

from .utils import load_input_any
from .rule_classifier import RuleBasedClassifier
from .quantum_classifier import QuantumSemanticClassifier
from .dictionaries import OTHER
from .evaluate import build_reports


def run_pipeline(input_path: str, output_prefix: str, seed: int = 42, max_rows: Optional[int] = None, evaluate: bool = False):
	df = load_input_any(input_path, max_rows=max_rows)
	if 'FACILITY_NAME' not in df.columns:
		raise ValueError("Input must contain FACILITY_NAME column")

	# Ensure string type
	df['FACILITY_NAME'] = df['FACILITY_NAME'].astype(str)

	# Rule-based classification
	rule = RuleBasedClassifier()
	results = df['FACILITY_NAME'].apply(lambda x: rule.classify_name(x))
	df['category_rule'] = results.apply(lambda r: r.category)
	df['rule_matched_categories'] = results.apply(lambda r: ",".join(r.matched_categories))
	df['rule_ambiguous'] = results.apply(lambda r: r.ambiguous)
	df['rule_reason'] = results.apply(lambda r: r.reason)

	# Prepare training data for quantum: non-ambiguous rows
	train_mask = ~df['rule_ambiguous']
	texts_train = df.loc[train_mask, 'FACILITY_NAME'].tolist()
	labels_train = df.loc[train_mask, 'category_rule'].tolist()

	# If no labels found (edge case), mark all as OTHER
	if len(set(labels_train)) < 1:
		df['category_quantum'] = OTHER
		df['final_category'] = df['category_rule']
		return df, None

	quant = QuantumSemanticClassifier(seed=seed)
	quant.fit(texts_train, labels_train, epochs=20, lr=0.2, batch_size=32)

	# Predict quantum for all to support evaluation
	quant_preds_all = quant.predict(df['FACILITY_NAME'].tolist())
	df['category_quantum'] = quant_preds_all

	# Resolve final category: use quantum where rule ambiguous, else rule
	final = []
	for is_amb, rcat, qcat in zip(df['rule_ambiguous'], df['category_rule'], df['category_quantum']):
		final.append(qcat if is_amb else rcat)
	df['final_category'] = final

	reports = None
	if evaluate:
		reports = build_reports(df)

	return df, reports