# Hybrid Rule-Based + Quantum Semantic Classification

This project classifies facility names into predefined categories using a hybrid rule-based + quantum semantic approach. It supports Arabic/English text, handles ambiguous Arabic terms (e.g., "شهري" vs family name "الشهري"), and falls back to a quantum semantic classifier for ambiguous/conflict cases.

## Quick start

1) Install dependencies:

```bash
pip install -r requirements.txt
```

2) Run classification:

```bash
python main.py --input path/to/data.csv --output out/predictions
```

- Input may be CSV, XLSX, or TXT and must contain a column `FACILITY_NAME`.
- The script will auto-detect encoding for CSV/TXT, normalize Arabic text, run rule-based classification, train a small Variational Quantum Classifier (VQC) on weak labels, and resolve ambiguous cases.
- Outputs:
  - `out/predictions.csv`
  - `out/predictions.xlsx`
  - Preview of first 20 rows printed to console

3) Evaluation (optional):

```bash
python main.py --input path/to/data.csv --evaluate
```

This produces rule-only, quantum-only, and hybrid reports using weak labels derived from the rule engine on non-ambiguous rows.

## Notes
- The VQC uses TF-IDF + TruncatedSVD to a small latent space, then angle encoding into a PennyLane circuit with variational layers. It trains on non-ambiguous rule-labeled data and predicts ambiguous/conflict rows.
- If insufficient data exists to train the quantum model, the script falls back to a classical LogisticRegression.