import argparse
import os
import sys
import pandas as pd

from hybrid_classifier.pipeline import run_pipeline
from hybrid_classifier.evaluate import run_evaluation


def parse_args():
	parser = argparse.ArgumentParser(description="Hybrid Rule-Based + Quantum Semantic Classification")
	parser.add_argument("--input", required=True, help="Path to input file (CSV/XLSX/TXT) with FACILITY_NAME column")
	parser.add_argument("--output", default="output/predictions", help="Output path prefix (without extension)")
	parser.add_argument("--evaluate", action="store_true", help="Run evaluation with train/test split and print reports")
	parser.add_argument("--seed", type=int, default=42, help="Random seed")
	parser.add_argument("--max_rows", type=int, default=None, help="Optionally limit rows for faster runs")
	return parser.parse_args()


def main():
	args = parse_args()
	os.makedirs(os.path.dirname(args.output), exist_ok=True)

	result_df, reports = run_pipeline(
		input_path=args.input,
		output_prefix=args.output,
		seed=args.seed,
		max_rows=args.max_rows,
		evaluate=args.evaluate,
	)

	print("\nPreview (first 20 rows):")
	print(result_df.head(20).to_string(index=False))

	csv_out = args.output + ".csv"
	xlsx_out = args.output + ".xlsx"
	result_df.to_csv(csv_out, index=False)
	result_df.to_excel(xlsx_out, index=False)
	print(f"\nSaved: {csv_out}\nSaved: {xlsx_out}")

	if reports is not None:
		print("\nEvaluation reports:")
		for name, text in reports.items():
			print(f"\n=== {name} ===\n{text}")


if __name__ == "__main__":
	main()