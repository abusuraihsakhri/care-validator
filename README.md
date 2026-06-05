# 📋 care-validator

> Validate case report drafts against the CARE 2013 checklist — powered by Claude AI.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Manual cross-checking of case reports against CARE guidelines is time-consuming and error-prone. **care-validator** pastes your draft into Claude and returns a structured compliance report — scored, colour-coded, with specific suggestions for each missing or weak section.

---

## Features

- ✅ **All 13 CARE 2013 checklist items** assessed
- 📊 **Completion score** (0–100%) with grade
- 💬 **Per-item comments** — what's present, what's weak, what's missing
- 🎯 **Actionable suggestions** for each gap
- 📄 **Markdown export** — `--export report.md`
- 🔒 **Secure** — API key via env var only; key redacted from all error messages
- 📖 `--list-items` to print all 13 CARE items for reference

---

## Installation

```bash
pip install care-validator
```

From source:
```bash
git clone https://github.com/your-username/care-validator
cd care-validator
pip install -e .
```

**Requirements:** Python 3.10+ | `click` | `rich` | Anthropic API key

---

## Setup

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

The key is **never** written to disk, logged, or embedded in output files.

---

## Usage

### Validate a file

```bash
care-validator manuscript.txt
```

### Export report to Markdown

```bash
care-validator manuscript.txt --export report.md
```

### Read from stdin

```bash
cat draft.txt | care-validator -
```

### List all 13 CARE checklist items

```bash
care-validator --list-items
```

---

## Example Output

```
╔══════════════════════════════════════════════╗
║  CARE Checklist Validator  — CARE 2013 Compliance Report  ║
╚══════════════════════════════════════════════╝

┌─ Overall Assessment ─────────────────────────────────────────────┐
│  Score: 22 / 26  (84.6%) — Good                                  │
│                                                                    │
│  This is a well-structured case report with clear clinical        │
│  findings and diagnostic workup. The main gaps are the timeline   │
│  section (which lacks specific dates) and the absence of a formal │
│  patient perspective statement.                                    │
└───────────────────────────────────────────────────────────────────┘

─────────────────── Item-by-Item Results ────────────────────

  #   Section                 Status   Comments                          Suggestion
 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  1   Title                   ✓        Includes 'case report' and ...    —
  2   Keywords                ✓        5 relevant MeSH terms present.    —
  ...
  7   Timeline                ◑        Events are described but no ...   Add explicit dates or timeframes.
  12  Patient Perspective     ✗        No patient perspective...         Add a brief paragraph about...
```

---

## CARE 2013 Checklist Items

| # | Section | Required |
|---|---------|----------|
| 1 | Title | ✓ |
| 2 | Keywords | ✓ |
| 3 | Abstract | ✓ |
| 4 | Introduction | ✓ |
| 5 | Patient Information | ✓ |
| 6 | Clinical Findings | ✓ |
| 7 | Timeline | ✓ |
| 8 | Diagnostic Assessment | ✓ |
| 9 | Therapeutic Intervention | ✓ |
| 10 | Follow-up and Outcomes | ✓ |
| 11 | Discussion | ✓ |
| 12 | Patient Perspective | Optional |
| 13 | Informed Consent | ✓ |

---

## Reference

> Gagnier JJ, Kienle G, Altman DG, et al. The CARE Guidelines: Consensus-based Clinical Case Report Guideline Development. *J Clin Epidemiol.* 2014;67(1):46-51. doi:10.1016/j.jclinepi.2013.08.003

---

## Project Structure

```
care-validator/
├── care_validator/
│   ├── __init__.py
│   ├── checklist.py    # CARE 2013 item definitions
│   ├── validator.py    # Claude API call + response parsing
│   ├── display.py      # Rich terminal rendering
│   └── cli.py          # Click CLI entry point
├── tests/
│   └── test_care_validator.py
├── pyproject.toml
├── LICENSE
└── README.md
```

---

## Running Tests

```bash
pip install pytest
pytest tests/
```

Tests use mocked API responses — no real API calls or charges.

---

## Security Notes

- API key is read from `ANTHROPIC_API_KEY` env var only — never from CLI args or files
- Key is redacted from all error messages and logs
- Manuscripts are truncated at 50,000 characters before sending
- Files over 2 MB are rejected
- No manuscript text is stored or logged

---

## License

MIT — see [LICENSE](LICENSE)

---

*Developed by Dr. Abu Suraih Sakhri*
*Part of the MedStats open-source toolkit*
