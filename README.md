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

## AI Slide Generator (HTML -> PPTX)

This tool asks for a prompt and slide count, uses the AI Refinery model to draft slide
content, renders HTML slides with a light earth brown theme, and converts them into a
16:9 PPTX using python-pptx.

### Setup

```bash
pip install -r requirements.txt
```

Set AI Refinery credentials (required to use the model):

```bash
export AI_REFINERY_API_URL="https://your-ai-refinery-endpoint"
export AI_REFINERY_API_KEY="your-api-key"
export AI_REFINERY_MODEL="ai-refinery"
export AI_REFINERY_API_MODE="chat"  # or "completion" if your endpoint expects prompts
```

### Run

```bash
python slide_generator.py --prompt "Your topic here" --slides 6
```

Interactive mode (prompts for input and slide count):

```bash
python slide_generator.py
```

Fallback mode without AI Refinery:

```bash
python slide_generator.py --no-ai --prompt "Your topic here" --slides 6
```

Outputs (default):
- `output/slides/slides.html`
- `output/slides/slides.pptx`