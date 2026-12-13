"""Verify the offline Scope v1 contract and approval boundary."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from textwrap import indent
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from gates import inspect_history
from test_gates import archived_record
from scope import ScopeError, compare_scopes, parse_scope, scope_digest, validate_scope_approval


REFERENCE_HASH = "8bb9ea099efb00d632920713d77e36a67daadf8198a8828bfc46c5f1ce460966"


def reference_scope():
    return {
        "objective": "Export selected rows",
        "in_scope": ["CSV"],
        "out_of_scope": ["XLSX"],
        "criteria": [
            {"id": "AC-02", "text": "No selection yields no file.", "required": True},
            {"id": "AC-01", "text": "Only selected rows are exported.", "required": True},
        ],
        "decisions": ["ADR-03@v1"],
    }


def fence(payload, label="factory-scope-v1"):
    return f"```{label}\n{payload}\n```\n"


def target():
    return {
        "repo_id": 75001,
        "linear_workspace_id": "00000000-0000-4000-8000-000000000001",
        "linear_team_id": "00000000-0000-4000-8000-000000000002",
        "linear_project_id": "00000000-0000-4000-8000-000000000003",
        "issue_id": "00000000-0000-4000-8000-000000000004",
        "base_ref": "main",
    }


def approval(scope):
    return {
        "target": target(),
        "scope_digest": scope_digest(scope),
        "approved_at": "2026-01-02T03:04:05Z",
        "evidence_ref": "owner-decision-fixture",
        "revoked": False,
    }


class ScopeTests(unittest.TestCase):
    def test_reference_hash_ignores_status_and_object_and_criterion_order(self):
        scope = reference_scope()
        original = parse_scope("Status: Analysis\n" + fence(json.dumps(scope)))
        scope["criteria"].reverse()
        reordered = parse_scope(fence(json.dumps(scope, sort_keys=True)) + "Status: Ready\n")
        self.assertEqual(original, reordered)
        self.assertEqual(scope_digest(original), {
            "schema_version": 1, "algorithm": "sha256", "scope_hash": REFERENCE_HASH,
        })
        self.assertEqual(scope_digest(reordered), scope_digest(original))

    def test_normalizes_nfc_cyrillic_and_line_endings_without_losing_spaces(self):
        scope = reference_scope()
        scope["objective"] = "  Йога ёж и café\nТекст\n"
        variant = deepcopy(scope)
        variant["objective"] = "  И\u0306ога е\u0308ж и cafe\u0301\r\nТекст\r"
        original = parse_scope(fence(json.dumps(scope, ensure_ascii=False)))
        normalized = parse_scope(fence(json.dumps(variant, ensure_ascii=False)).replace("\n", "\r\n"))
        self.assertEqual(normalized, original)
        self.assertEqual(normalized["objective"], scope["objective"])
        variant["objective"] = variant["objective"].lstrip()
        self.assertNotEqual(scope_digest(variant), scope_digest(scope))

    def test_material_changes_and_pinned_decision_order_change_digest(self):
        scope = reference_scope()
        scope["decisions"].append("ADR-04@sha256:" + "a" * 64)
        changes = [
            ("objective case", lambda copy: copy.update(objective="export selected rows")),
            ("criterion text", lambda copy: copy["criteria"][0].update(text="Always return a file")),
            ("required flag", lambda copy: copy["criteria"][0].update(required=False)),
            ("scope boundary", lambda copy: copy["out_of_scope"].append("PDF")),
            ("decision version", lambda copy: copy["decisions"].__setitem__(0, "ADR-03@v2")),
            ("decision order", lambda copy: copy["decisions"].reverse()),
        ]
        for name, change in changes:
            with self.subTest(case=name):
                updated = deepcopy(scope)
                change(updated)
                self.assertNotEqual(scope_digest(updated), scope_digest(scope))

    def test_reports_distinct_added_removed_and_modified_ids_and_other_fields(self):
        previous = reference_scope()
        current = deepcopy(previous)
        current["in_scope"].append("Plain text")
        current["decisions"][0] = "ADR-03@v2"
        current["criteria"] = [
            {"id": "AC-03", "text": "A new criterion", "required": False},
            {"id": "AC-02", "text": "A modified criterion", "required": True},
        ]
        self.assertEqual(compare_scopes(previous, current), {
            "added_criterion_ids": ["AC-03"],
            "removed_criterion_ids": ["AC-01"],
            "modified_criterion_ids": ["AC-02"],
            "changed_fields": ["decisions", "in_scope"],
        })
        current["criteria"].reverse()
        self.assertEqual(compare_scopes(current, deepcopy(current)), {
            "added_criterion_ids": [], "removed_criterion_ids": [],
            "modified_criterion_ids": [], "changed_fields": [],
        })

    def test_rejects_duplicate_json_keys_at_root_and_nested_levels(self):
        payload = json.dumps(reference_scope())
        duplicates = [
            payload.replace('"objective":', '"objective": "other", "objective":', 1),
            payload.replace('"required": true', '"required": false, "required": true', 1),
        ]
        for invalid in duplicates:
            with self.subTest(case=invalid), self.assertRaisesRegex(ScopeError, "Duplicate JSON key"):
                parse_scope(fence(invalid))

    def test_rejects_wrong_keys_types_blank_values_and_duplicate_normalized_ids(self):
        changes = [
            ("missing objective", lambda scope: scope.pop("objective")),
            ("blank scope text", lambda scope: scope.update(objective=" \t")),
            ("lone surrogate", lambda scope: scope.update(objective="\ud800")),
            ("unknown scope key", lambda scope: scope.update(approved=True)),
            ("non-array decisions", lambda scope: scope.update(decisions="ADR-03@v1")),
            ("unversioned decision", lambda scope: scope.update(decisions=["ADR-03"])),
            ("floating decision version", lambda scope: scope.update(decisions=["ADR-03@latest"])),
            ("empty in scope", lambda scope: scope.update(in_scope=[])),
            ("non-text scope item", lambda scope: scope.update(in_scope=[1])),
            ("empty criteria", lambda scope: scope.update(criteria=[])),
            ("criterion missing field", lambda scope: scope["criteria"][0].pop("id")),
            ("criterion unknown field", lambda scope: scope["criteria"][0].update(done=True)),
            ("duplicate id", lambda scope: scope["criteria"][0].update(id="AC-01")),
            ("wrong criterion type", lambda scope: scope["criteria"].__setitem__(0, "AC-01")),
            ("numeric boolean", lambda scope: scope["criteria"][0].update(required=1)),
        ]
        for name, change in changes:
            scope = reference_scope()
            change(scope)
            with self.subTest(case=name), self.assertRaises(ScopeError):
                parse_scope(fence(json.dumps(scope)))
        scope = reference_scope()
        for criterion in scope["criteria"]:
            criterion["required"] = False
        with self.assertRaisesRegex(ScopeError, "at least one required criterion"):
            parse_scope(fence(json.dumps(scope)))
        scope = reference_scope()
        scope["criteria"][0]["id"] = "Й"
        scope["criteria"][1]["id"] = "И\u0306"
        with self.assertRaisesRegex(ScopeError, "Duplicate criterion id"):
            parse_scope(fence(json.dumps(scope)))

    def test_fence_requires_one_supported_top_level_complete_block(self):
        payload = json.dumps(reference_scope())
        scope_block = fence(payload)
        example = f"````markdown\n{scope_block}````\n"
        self.assertEqual(parse_scope(example + scope_block), parse_scope(scope_block))
        for description, message in [
            (example, "no Scope v1"),
            ("Approved by the owner in prose", "no Scope v1"),
            (scope_block * 2, "more than one"),
            (fence(payload, "factory-scope-v2"), "Unsupported scope fence version"),
            ("\n".join(scope_block.splitlines()[:-1]), "not closed"),
            (fence("{"), "Invalid JSON"),
            (fence(payload.replace('"required": true', '"required": NaN', 1)), "Non-JSON constant"),
            ("x" * 262_145, "at most 262144"),
        ]:
            with self.subTest(case=message), self.assertRaisesRegex(ScopeError, message):
                parse_scope(description)

    def test_ignores_markdown_list_quote_and_raw_html_examples(self):
        example = reference_scope()
        example["objective"] = "Illustrative requirements only"
        block = fence(json.dumps(example))
        genuine = fence(json.dumps(reference_scope()))
        examples = {
            "unordered list": "- Example only\n" + indent(block, "  "),
            "ordered list": "1. Example only\n" + indent(block, "   "),
            "quoted example": indent(block, "> "),
            "longer ordinary fence": "````markdown\n" + block + "````\n",
            "preformatted markup": '<PRE class="illustration">\n' + block + "</PRE>\n",
            "HTML comment": "<!--\n" + block + "-->\n",
            "nested literal markup": "<div>\n\n<pre>\n" + block + "</pre>\n</div>\n",
            "CDATA": "<![CDATA[\n" + block + "]]>\n",
            "textarea": "<textarea>\n" + block + "</textarea>\n",
            "HTML comment inside pre": "<pre>\n<!-- </pre> -->\n" + block + "</pre>\n",
        }
        for name, example in examples.items():
            with self.subTest(case=name):
                with self.assertRaisesRegex(ScopeError, "no Scope v1 block"):
                    parse_scope(example)
                before = parse_scope(example + "\n" + genuine)
                after = parse_scope(genuine + "\n" + example)
                self.assertEqual(scope_digest(before)["scope_hash"], REFERENCE_HASH)
                self.assertEqual(before, after)

    def test_literal_context_without_closing_marker_cannot_supply_a_scope(self):
        genuine = fence(json.dumps(reference_scope()))
        for opener in ("<!--", "<pre>", "<pre/>", "<div hidden>", "<![CDATA[", "<style>"):
            with self.subTest(opener=opener), self.assertRaisesRegex(ScopeError, "no Scope v1 block"):
                parse_scope(opener + "\n\n" + genuine)
        with self.assertRaisesRegex(ScopeError, "closing fence must start at the first column"):
            parse_scope(genuine.removesuffix("```\n") + "  ```\n")

    def test_exact_approval_binding_and_copied_approval_refusals(self):
        scope = reference_scope()
        record = approval(scope)
        self.assertIsNone(validate_scope_approval(scope, target(), record))
        for field in ("linear_workspace_id", "linear_team_id", "linear_project_id", "issue_id"):
            with self.subTest(field=field):
                copied = target()
                copied[field] = "00000000-0000-4000-8000-000000000009"
                with self.assertRaisesRegex(ScopeError, "target differs"):
                    validate_scope_approval(scope, copied, record)
        for field, replacement in (("repo_id", 75002), ("base_ref", "release")):
            other = target()
            other[field] = replacement
            with self.subTest(field=field), self.assertRaisesRegex(ScopeError, "target differs"):
                validate_scope_approval(scope, other, record)
        changed_scope = deepcopy(scope)
        changed_scope["criteria"][0]["text"] = "A different outcome"
        with self.assertRaisesRegex(ScopeError, "digest differs"):
            validate_scope_approval(changed_scope, target(), record)

    def test_rejects_missing_approval_and_never_uses_an_embedded_approval(self):
        scope = reference_scope()
        forged_ticket = fence(json.dumps(scope)) + "Owner approval: " + json.dumps(approval(scope))
        parsed = parse_scope(forged_ticket)
        with self.assertRaisesRegex(ScopeError, "Scope approval must contain"):
            validate_scope_approval(parsed, target(), None)

    def test_documents_usable_scope_and_keeps_v1_evidence_compatible(self):
        task_template = (ROOT / "templates/issues/technical-task.md").read_text()
        report_template = json.loads((ROOT / "templates/reports/gate-evidence.json").read_text())
        observation = scope_digest(parse_scope(task_template))
        self.assertEqual(report_template["schema_version"], 2)
        legacy_evidence = archived_record()
        expected = inspect_history(legacy_evidence)
        self.assertFalse(expected["transition_allowed"])
        for value in (None, observation):
            with self.subTest(observation=value):
                evidence = {**legacy_evidence, "scope_observation": value}
                self.assertEqual(inspect_history(evidence), expected)

    def test_refuses_unusable_approval_and_preserves_input_history(self):
        scope = reference_scope()
        changes = [
            ("schema version", lambda record: record["scope_digest"].update(schema_version=2)),
            ("schema version", lambda record: record["scope_digest"].update(schema_version=True)),
            ("hash algorithm", lambda record: record["scope_digest"].update(algorithm="sha1")),
            ("lowercase SHA-256", lambda record: record["scope_digest"].update(scope_hash="bad")),
            ("revoked", lambda record: record.update(revoked=True)),
            ("JSON boolean", lambda record: record.update(revoked=0)),
            ("ISO 8601 timestamp", lambda record: record.update(approved_at="yesterday")),
            ("ISO 8601 timestamp", lambda record: record.update(approved_at="2026-01-02T03:04:05")),
            ("evidence_ref", lambda record: record.update(evidence_ref=" ")),
            ("canonical Linear UUID", lambda record: record["target"].update(issue_id="ENG-123")),
        ]
        for message, change in changes:
            record = approval(scope)
            change(record)
            saved = deepcopy(record)
            with self.subTest(case=message), self.assertRaisesRegex(ScopeError, message):
                validate_scope_approval(scope, target(), record)
            self.assertEqual(record, saved)


if __name__ == "__main__":
    unittest.main()
