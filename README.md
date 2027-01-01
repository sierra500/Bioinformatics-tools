# Bioinformatics Toolkit

A collection of five interactive Python utilities covering sequence alignment, protein structure prediction, solubility prediction, thermostability (Tm) prediction, and UniProt/BLAST database retrieval.

## Modules

| Module | Script | Purpose |
|---|---|---|
| BLAST+ install & call | `blast_installer.py` | Download/install BLAST+, IgBLAST, Magic-BLAST, SRPRISM and run commands |
| ESMFold query | `esmfold_query.py` | Predict protein 3D structure with ESMFold and export PDB |
| Solubility prediction | `solubility_prediction.py` | Batch protein solubility prediction via Novopro web tool |
| Tm value prediction | `tm_prediction.py` | Batch protein Tm prediction via DeepStabP web tool |
| Database fetch & call | `database_fetch_call.py` | Download UniProt databases, build BLAST DB, run BLASTP and export results |

## Requirements

### Common
- Python 3.8+
- `tkinter` — file dialogs (usually bundled with Python; on Linux install `python3-tk`)

### Per-module dependencies

**BLAST+ install & call**
- No third-party libraries. Uses standard library only: `shutil`, `urllib.request`, `subprocess`, `platform`, `tarfile`, `os`, `tkinter`.

**ESMFold query**
- `torch` — model inference on CPU/GPU.
- `transformers` — load the `facebook/esmfold_v1` tokenizer and model.

**Solubility prediction**
- `openpyxl` — read input Excel and write result Excel.
- `playwright` — automate the Novopro solubility web tool.
- Standard library: `re`, `tkinter`.

**Tm value prediction**
- `openpyxl` — read input Excel.
- `playwright` — automate the DeepStabP web tool.
- `pandas` — merge batch CSV results and export Excel.
- Standard library: `os`, `glob`, `tkinter`.

**Database fetch & call**
- `rich` — pretty terminal table output.
- `pandas` — build and export result table to Excel.
- Standard library: `urllib.request`, `os`, `shutil`, `gzip`, `subprocess`, `tempfile`.

## Installation

```bash
pip install torch transformers openpyxl playwright pandas rich
playwright install chromium
```

> Note: the Tm and solubility scripts launch Microsoft Edge (`channel="msedge"`). Make sure Edge is installed, or change `channel="msedge"` to `channel="chromium"` after running `playwright install chromium`.

## Module Details

### 1. BLAST+ install & call

Interactive installer and runner for NCBI BLAST+ and derivatives.

- Detects existing `blastn` in `PATH`.
- Downloads platform-specific binaries from NCBI FTP.
- Extracts `.tar.gz` on Linux/macOS.
- Runs user-entered commands in the directory of a selected input file.
- Supports BLAST+, IgBLAST, Magic-BLAST, SRPRISM.
- SRPRISM is Linux/macOS only; Windows users must build from source.

```bash
python blast_installer.py
```

### 2. ESMFold query

Predicts a protein 3D structure from sequence using `facebook/esmfold_v1` and writes `output_structure.pdb`.

- Uses Hugging Face mirror (`https://hf-mirror.com`) by default.
- Automatically uses GPU if available.
- First run downloads ~8.4 GB of model weights.

```bash
python esmfold_query.py
```

Edit `test_protein` in the script to change the input sequence.

### 3. Solubility prediction

Batch protein solubility prediction through the Novopro web tool.

- Reads sequences from an Excel file (name + sequence columns).
- Submits in batches of 10.
- Extracts label and solubility probability.
- Writes results and summary statistics to a new Excel file.

```bash
python solubility_prediction.py
```

Requires Playwright and Microsoft Edge.

### 4. Tm value prediction

Batch protein Tm prediction through the DeepStabP web tool.

- Reads sequences from an Excel file.
- Configurable batch size, growth temperature, and condition (`Lysate` / `Cell`).
- Downloads per-batch CSV, merges them, and exports Excel.
- Optionally deletes intermediate CSV files.

```bash
python tm_prediction.py
```

Requires Playwright and Microsoft Edge.

### 5. Database fetch & call

Downloads UniProt databases, builds a local BLAST protein database, runs BLASTP, and exports annotated results.

- Supports `general` (`uniprot_sprot` / `uniprot_trembl`) and `specific` (UniProt accession/query) modes.
- Functions:
  1. Build BLAST database with `makeblastdb`.
  2. Return raw BLASTP alignment.
  3. Return analyzed table (Identity%, E-value, Bitscore, full query/subject sequences) and export to Excel.

```bash
python database_fetch_call.py
```

> ⚠️ Paths in this script are hard-coded to `C:/Users/huawei/Desktop/uniprot` and `C:/Users/huawei/Desktop/other_database`. Change them to your own directories before running.

## Notes & Caveats

- Keep input files (FASTA, Excel, databases) in the same folder; prefer absolute paths without spaces.
- Web-automation modules depend on third-party websites and may break if page structure changes.
- `subprocess` calls in the BLAST and database modules use `shell=True`; run only in trusted local environments.
- Large files (BLAST databases, UniProt downloads, ESMFold weights, `.pdb` outputs) should not be committed to Git.

## Suggested `.gitignore`

```gitignore
__pycache__/
*.pyc
.venv/
*.fasta
*.fa
*.db
*.pdb
*.xlsx
*.csv
uniprot/
other_database/
output_structure.pdb
```

## License

MIT
