from typing import Dict

from sklearn.metrics import classification_report


def build_reports(df) -> Dict[str, str]:
	# Weak-label eval: compare each approach to the hybrid-final on non-ambiguous rows,
	# and compare quantum to rule on ambiguous rows as proxy.
	reports = {}

	# Overall comparison using final_category as pseudo-ground-truth
	true = df['final_category']
	reports['rule_vs_final'] = classification_report(true, df['category_rule'], zero_division=0)
	reports['quantum_vs_final'] = classification_report(true, df['category_quantum'], zero_division=0)

	# On ambiguous subset, see how quantum aligns with final (should be identical by construction)
	amb = df['rule_ambiguous']
	if amb.any():
		reports['quantum_on_ambiguous'] = classification_report(df.loc[amb, 'final_category'], df.loc[amb, 'category_quantum'], zero_division=0)

	return reports