# Role-Specialized Multi-Agent Scientific Information Extraction

A Google Colab workflow accompanying the manuscript **From Consensus to Specialization: Improving Scientific Information Extraction with Multi-Agent Large Language Models**, by Luke Schneider, Yongtao Liu, and Jiawei Gong.

The workflow extracts structured information from scientific papers by passing an intermediate summary table through three LLMs with distinct responsibilities. The accompanying study evaluates the outputs using an ordered Compliance, Completeness, and Correctness (3C) framework. **This repository contains the extraction workflow only; the AI judge and 3C scoring are separate from this notebook.**

## Workflow

| Stage | API model (study configuration) | Intended role |
| --- | --- | --- |
| 1 | `gemini-2.5-flash` | Initial structured extraction / schema enforcement |
| 2 | `claude-sonnet-4-5-20250929` | Refinement and information coverage, including figures and graphics |
| 3 | `gpt-5.2` | Correctness audit without changing the established structure |

Each agent receives the main paper and supplementary PDFs directly using its provider's API. Stages 2 and 3 also receive the previous agent's Markdown summary table. The script does not perform external OCR, text segmentation, or PDF-to-image conversion. Publications are processed sequentially, not in parallel.

The five requested information categories are features/inputs, target variables/outputs, dataset size, models and performance metrics, and ML problem type. The intended output has five columns and one row per unique target variable. The parser extracts model-generated tables; it does not guarantee compliance with the schema or factual accuracy.

## Repository contents

| File | Purpose |
| --- | --- |
| `IE_pipeline_batch.ipynb` | Original extraction logic, with secure credential entry and cleared outputs |
| `requirements.txt` | Python packages installed by the original notebook |
| `PROMPTS.md` | Exact extraction questions and agent instructions |
| `CITATION.cff` | Citation metadata for the manuscript-associated software |
| `check_notebook.py` | Offline smoke test for prompt assembly, parsing, mocked stage handoff, and checkpoint reuse |
| `.gitignore` | Excludes private input files, credentials, generated outputs, and caches from normal Git staging |
| `CHANGELOG.md` | Record of publication-preparation changes |

## Quick start (Google Colab)

1. Download `IE_pipeline_batch.ipynb` from this repository. Open [Google Colab](https://colab.research.google.com/) and choose **File > Upload notebook**. Alternatively, use Colab's GitHub notebook chooser after this repository is published.
2. Run the setup cell to install the required Python packages. The notebook is designed for Colab, not a standalone local Python command.
3. Obtain your own API credentials and enable the necessary API access/billing from [Google AI Studio](https://aistudio.google.com/apikey), the [Anthropic Console](https://console.anthropic.com/), and the [OpenAI Platform](https://platform.openai.com/api-keys). Chat subscriptions do not automatically include API credits.
4. In Colab's Secrets panel (key icon), add `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, and `OPENAI_API_KEY`, and enable notebook access. The setup cell can also read environment variables or prompt privately for missing credentials. Never paste keys into a source cell, README, or GitHub issue.
5. Prepare a ZIP containing your authorized source PDFs in the layout below. Run the upload and configuration cells, then the utility and model-runner cells.
6. Set `MAX_PAPERS = 1` in the extraction cell for a first smoke run, or `None` to process every uploaded paper. Run the cell. API requests can incur charges.
7. Inspect the final output and batch status. Run **Download results** to retrieve `ie_extraction_results.zip`.

### Input archive layout

```text
papers.zip
├── Paper_01/
│   ├── main_paper.pdf
│   └── supplementary_01.pdf
└── Paper_02/
    ├── main_paper.pdf
    ├── supplementary_01.pdf
    └── supplementary_02.pdf
```

Use unique `Paper_` IDs followed by digits. Each paper needs `main_paper.pdf`; supplementary PDFs are optional. Only PDFs directly inside the paper folders are read. Multiple ZIPs can be selected in the same upload dialog; avoid conflicting files for the same ID. Other file formats are ignored. If necessary, convert authorized supplementary files to PDF before packaging. The example is illustrative; no publisher PDFs are distributed with this repository.

### Outputs

```text
results/
├── Paper_01/
│   ├── step1_gemini.md
│   ├── step1_gemini.csv
│   ├── step1_gemini.json
│   ├── step1_gemini.meta.json
│   ├── step2_claude.*
│   ├── step3_gpt.*
│   └── source_sha256.txt
├── all_final_rows.csv
└── batch_status.csv
```

Each successful stage saves the full Markdown response, parsed CSV/JSON tables, and metadata (model ID, token counts, estimated cost in USD, and elapsed API-call time). `all_final_rows.csv` combines final-stage rows from the selected papers with available saved final-stage results. `batch_status.csv` records execution status and errors. Use this status file to distinguish completed and unsuccessful runs; inspect raw Markdown when parsing fails. These outputs are model-generated extractions, not verified reference annotations or 3C grades.

### Checkpointing and troubleshooting

- Re-run the extraction cell in the same Colab runtime to resume. Saved stages are reused when their Markdown and metadata are present and their tables are parseable. Source file contents, names, model IDs, prompts, and instructions are included in the checkpoint fingerprint.
- Temporary API errors are retried up to three total attempts. Persistent quota/rate-limit errors pause the batch; resolve the quota issue before resuming. Other failures are logged.
- Provider document limits, model availability, authentication, billing, and API behavior may change. The original model IDs and token limits are preserved for reproducibility. If substitutions are necessary, document them as a distinct configuration.
- Colab runtime storage is temporary. Download results before disconnecting or resetting the runtime. Keep a private copy of inputs and outputs. For a fresh independent rerun, use a fresh results directory/runtime.
- The Markdown parser is heuristic. A parseable table does not necessarily satisfy the requested five-column schema; a malformed table can also cause a failed run.

## Cost and reproducibility notes

The original notebook estimates API cost using fixed input/output rates (USD per million tokens): Gemini 0.30/2.50, Claude 3.00/15.00, and GPT 1.75/14.00. These are historical calculation constants, not guaranteed current prices or billed amounts. Cached tokens, reasoning tokens, retries, failed requests, and separate scoring can affect actual costs. Claude and GPT use an 8,192-token generation budget; Gemini uses the provider default. The script does not set a temperature or random seed.

The original notebook did not pin package versions. `requirements.txt` therefore records package names, not an exact historical environment. Model outputs are nondeterministic and hosted APIs can change; exact reproduction of individual responses is not guaranteed. Save the package versions, API model identifiers, source file hashes, and release tag for new experiments.

## Offline smoke test

No API keys or third-party libraries are needed to run the included check with Python 3.10 or later:

```bash
python check_notebook.py
```

This tests selected notebook functions using synthetic text and mocked model responses. It does not validate live provider API compatibility or repeat the 40-paper experiment.

## Citation and availability

See `CITATION.cff` for the suggested software citation. The manuscript DOI and an archival software DOI can be added after they are assigned. The accompanying manuscript and supplementary materials report the 3C evaluation; the scoring records, source corpus, raw benchmark outputs, and credentials are not bundled here.

## Publication and reuse

Before making this repository public, obtain any required coauthor and institutional release approvals and select an authorized software license. No reuse license is granted by this preparation package; a license has intentionally not been selected on behalf of the authors. Only submit or distribute source documents and results you have permission to use. API keys must never be published.
