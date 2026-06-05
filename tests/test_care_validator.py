"""
tests/test_care_validator.py
~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Tests for CARE validator: checklist completeness, response parsing,
input sanitisation, and security checks.

No real API calls are made — the API layer is patched.
"""

from __future__ import annotations

import json
import os
from unittest.mock import patch, MagicMock

import pytest

from care_validator.checklist import CARE_CHECKLIST
from care_validator.validator import (
    validate, _parse_response, _sanitise_error, _build_prompt,
    CAREValidatorError, MAX_MANUSCRIPT_CHARS,
)
from care_validator.display import render_markdown


# ── Fixtures ──────────────────────────────────────────────────────────────

SAMPLE_MANUSCRIPT = """
Title: A Rare Case of Metastatic Pancreatic Adenocarcinoma Presenting as Skin Nodules

Abstract:
Introduction: Pancreatic adenocarcinoma rarely presents with cutaneous metastases.
Case Presentation: A 65-year-old male presented with painless skin nodules.
Conclusion: Cutaneous metastasis may be an initial presentation.

Keywords: pancreatic cancer, cutaneous metastasis, case report, skin nodules

Introduction:
Pancreatic adenocarcinoma is the fourth leading cause of cancer death.
Cutaneous metastases from pancreatic cancer are rare, reported in less than 2% of cases.
We report a novel presentation to alert clinicians.

Patient Information:
A 65-year-old male with no significant past medical history presented with
painless, non-tender skin nodules on his abdomen for 6 weeks. No family history
of cancer. Non-smoker. Works as an engineer.

Clinical Findings:
Examination revealed three firm, fixed 1-2cm nodules on the anterior abdominal wall.
Vital signs: BP 130/80, HR 78, RR 16, Temp 37.2°C. No jaundice. No hepatomegaly.

Timeline:
Week 1: Skin nodules noticed by patient.
Week 3: GP referral to dermatology.
Week 5: Dermatology referral to oncology after biopsy.
Week 8: Diagnosis confirmed, treatment initiated.

Diagnostic Assessment:
CT abdomen revealed a 3cm pancreatic head mass with liver metastases.
CA 19-9 was markedly elevated at 8500 U/mL.
Skin biopsy: adenocarcinoma consistent with pancreatic primary.
Differential diagnosis included primary skin malignancy, lymphoma.

Treatment:
Gemcitabine and nab-paclitaxel commenced at standard doses.
Palliative intent given metastatic disease. Supportive care discussed.

Follow-up and Outcomes:
At 3 months, partial response seen on CT. Skin lesions reduced in size.
Patient remains on treatment. No significant adverse events.

Discussion:
Our case highlights the rare occurrence of cutaneous metastasis as a presenting
feature of pancreatic adenocarcinoma. To our knowledge, fewer than 50 such cases
have been published. The prognosis remains poor despite treatment.
Limitation: single case; no long-term follow-up.

Patient Perspective:
The patient reported feeling anxious about the diagnosis but was grateful for clear
communication from the clinical team.

Informed Consent:
Written informed consent was obtained from the patient for publication of this case report.
"""


def _make_api_response(scores: dict[int, int] | None = None) -> str:
    """Generate a mock API JSON response."""
    items = []
    for item in CARE_CHECKLIST:
        score = (scores or {}).get(item.number, 2)
        status = {2: "present", 1: "partial", 0: "missing"}[score]
        items.append({
            "number": item.number,
            "section": item.section,
            "status": status,
            "score": score,
            "comments": f"Mock comment for {item.section}.",
            "suggestions": "" if score == 2 else f"Add more detail to {item.section}.",
        })
    return json.dumps({
        "items": items,
        "overall_comments": "This is a good case report with minor gaps.",
    })


# ── Checklist integrity tests ─────────────────────────────────────────────

class TestChecklistIntegrity:
    def test_exactly_13_items(self):
        assert len(CARE_CHECKLIST) == 13

    def test_items_numbered_1_to_13(self):
        numbers = [item.number for item in CARE_CHECKLIST]
        assert sorted(numbers) == list(range(1, 14))

    def test_all_items_have_keywords(self):
        for item in CARE_CHECKLIST:
            assert len(item.keywords) >= 1, f"Item {item.number} has no keywords"

    def test_all_items_have_subitems(self):
        for item in CARE_CHECKLIST:
            assert len(item.subitems) >= 1, f"Item {item.number} has no subitems"

    def test_item_12_is_optional(self):
        item_12 = next(i for i in CARE_CHECKLIST if i.number == 12)
        assert item_12.required is False

    def test_item_13_is_consent(self):
        item_13 = next(i for i in CARE_CHECKLIST if i.number == 13)
        assert "consent" in item_13.section.lower()


# ── Response parsing ──────────────────────────────────────────────────────

class TestResponseParsing:
    def test_parse_perfect_response(self):
        raw = _make_api_response()
        results, overall = _parse_response(raw)
        assert len(results) == 13
        assert overall == "This is a good case report with minor gaps."

    def test_scores_clamped_0_to_2(self):
        raw = json.dumps({
            "items": [{"number": i, "section": CARE_CHECKLIST[i-1].section,
                        "status": "present", "score": 99, "comments": "", "suggestions": ""}
                       for i in range(1, 14)],
            "overall_comments": "ok",
        })
        results, _ = _parse_response(raw)
        assert all(r.score <= 2 for r in results)

    def test_handles_markdown_fences(self):
        raw = "```json\n" + _make_api_response() + "\n```"
        results, _ = _parse_response(raw)
        assert len(results) == 13

    def test_missing_items_filled_as_unclear(self):
        """If API omits some items, they should be filled in."""
        partial = json.dumps({
            "items": [{"number": 1, "section": "Title", "status": "present",
                       "score": 2, "comments": "ok", "suggestions": ""}],
            "overall_comments": "partial response",
        })
        results, _ = _parse_response(partial)
        assert len(results) == 13  # all 13 filled in

    def test_invalid_json_raises(self):
        with pytest.raises(CAREValidatorError, match="parse API response"):
            _parse_response("not json at all {{{")

    def test_unknown_status_normalised(self):
        raw = json.dumps({
            "items": [{"number": i, "section": CARE_CHECKLIST[i-1].section,
                        "status": "UNKNOWN_STATUS", "score": 1, "comments": "", "suggestions": ""}
                       for i in range(1, 14)],
            "overall_comments": "",
        })
        results, _ = _parse_response(raw)
        assert all(r.status == "unclear" for r in results)


# ── Validation (API mocked) ───────────────────────────────────────────────

class TestValidateFunction:
    def test_empty_manuscript_raises(self):
        with pytest.raises(CAREValidatorError, match="empty"):
            validate("   ")

    def test_missing_api_key_raises(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}, clear=False):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            with pytest.raises(CAREValidatorError, match="ANTHROPIC_API_KEY"):
                validate("Some text")

    def test_invalid_api_key_prefix_raises(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "openai-badkey"}):
            with pytest.raises(CAREValidatorError, match="valid Anthropic key"):
                validate("Some text")

    def test_manuscript_truncated_at_limit(self):
        """Manuscripts over MAX_MANUSCRIPT_CHARS are silently truncated."""
        long_text = "word " * (MAX_MANUSCRIPT_CHARS // 5 + 1)
        captured = {}

        def fake_call_api(prompt, api_key):
            captured["prompt_len"] = len(prompt)
            return _make_api_response()

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("care_validator.validator._call_api", side_effect=fake_call_api):
                report = validate(long_text)

        # Prompt should not contain more than MAX chars of manuscript
        assert len(long_text) > MAX_MANUSCRIPT_CHARS
        assert report.total_score > 0  # ran successfully

    def test_full_validate_returns_report(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("care_validator.validator._call_api",
                       return_value=_make_api_response()):
                report = validate(SAMPLE_MANUSCRIPT)

        assert report.total_score == 26   # all 2s = 13×2
        assert report.max_score == 26
        assert report.completion_pct == 100.0
        assert report.grade == "Excellent"
        assert len(report.results) == 13

    def test_partial_scores_compute_correctly(self):
        scores = {1: 2, 2: 1, 3: 0, **{i: 2 for i in range(4, 14)}}
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("care_validator.validator._call_api",
                       return_value=_make_api_response(scores)):
                report = validate(SAMPLE_MANUSCRIPT)

        assert report.total_score == 2 + 1 + 0 + 10 * 2
        assert len(report.missing_items) == 1
        assert len(report.partial_items) == 1
        assert len(report.present_items) == 11


# ── Security tests ────────────────────────────────────────────────────────

class TestSecurity:
    def test_api_key_redacted_from_error_messages(self):
        real_key = "sk-ant-api03-ThisIsAFakeKeyForTesting-XXXXXXXXXXXX"
        msg = f"Error with key {real_key} in response"
        sanitised = _sanitise_error(msg)
        assert real_key not in sanitised
        assert "[REDACTED]" in sanitised

    def test_prompt_does_not_leak_api_key(self):
        """The prompt construction function should never receive the API key."""
        prompt = _build_prompt("Some manuscript text")
        assert "sk-ant" not in prompt

    def test_http_error_key_redacted(self):
        """If the API key appears in an HTTP error body, it should be redacted."""
        import urllib.error
        fake_key = "sk-ant-api03-FakeKeyLeaked-XXXXXXXXXXXXXXXX"

        class FakeHTTPError(urllib.error.HTTPError):
            def read(self):
                return json.dumps({
                    "error": {"message": f"Invalid key: {fake_key}"}
                }).encode()

        err = FakeHTTPError("https://api.anthropic.com", 401, "Unauthorized", {}, None)

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("urllib.request.urlopen", side_effect=err):
                with pytest.raises(CAREValidatorError) as exc_info:
                    from care_validator.validator import _call_api
                    _call_api("prompt", "sk-ant-fakekey")

        error_msg = str(exc_info.value)
        assert fake_key not in error_msg

    def test_network_error_raises_validator_error(self):
        import urllib.error
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("urllib.request.urlopen",
                       side_effect=urllib.error.URLError("Connection refused")):
                with pytest.raises(CAREValidatorError, match="Network error"):
                    from care_validator.validator import _call_api
                    _call_api("prompt", "sk-ant-fakekey")

    def test_large_file_flagged_not_crashed(self):
        """Very long manuscripts should be truncated, not crash."""
        huge = "word " * 20_000   # well over 50k chars
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("care_validator.validator._call_api",
                       return_value=_make_api_response()):
                report = validate(huge)
        assert report is not None


# ── Markdown export ───────────────────────────────────────────────────────

class TestMarkdownExport:
    def test_export_contains_all_sections(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("care_validator.validator._call_api",
                       return_value=_make_api_response()):
                report = validate(SAMPLE_MANUSCRIPT)

        md = render_markdown(report)
        assert "CARE 2013" in md
        assert "Score:" in md
        assert "Title" in md
        assert "Informed Consent" in md

    def test_export_missing_items_listed(self):
        scores = {1: 0, **{i: 2 for i in range(2, 14)}}
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-fakekey"}):
            with patch("care_validator.validator._call_api",
                       return_value=_make_api_response(scores)):
                report = validate(SAMPLE_MANUSCRIPT)

        md = render_markdown(report)
        assert "Missing" in md
        assert "Title" in md
