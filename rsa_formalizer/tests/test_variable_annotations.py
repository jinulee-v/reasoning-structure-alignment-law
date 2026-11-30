"""Declaration descriptions are required for new runs, not frozen experiments."""
import json
from pathlib import Path
import tempfile
import unittest

from rsa_formalizer.agents.base import formalization_prompt
from rsa_formalizer.variable_annotations import POLICY, missing_descriptions, split_comment
from rsa_formalizer.stages.utils.workspace_validation import validate_workspace
from rsa_formalizer.stages.utils.common import RunnerError


class VariableAnnotationsTest(unittest.TestCase):
    def test_comment_markers_inside_strings_are_not_descriptions(self):
        self.assertEqual(split_comment('declaration tag content string equals "a#b"'),
                         ('declaration tag content string equals "a#b"', ''))
        self.assertEqual(split_comment('declaration tag content string equals "a\\\"#b" # Tag identity.'),
                         ('declaration tag content string equals "a\\\"#b"', 'Tag identity.'))

    def test_declaration_coverage_and_local_binding_exclusions(self):
        text = '''declaration scope Compute:
 input subject content Person
 output net content money # Net annual income of the claimant.
 internal eligible condition # Annual eligibility of the claimant.
 context gross content money
 child scope Child
declaration structure Person:
 data income content money
declaration rate content decimal
declaration enumeration Choice:
 -- Yes
scope Compute:
 definition net equals 0
 # let and match bindings belong to the enclosing quantity.
 let x equals 1 in x
 -- Present content value: value
'''
        self.assertEqual([name for _, name in missing_descriptions(text)],
                         ['subject', 'gross', 'child', 'income', 'rate'])
        self.assertEqual(missing_descriptions(' internal x content # '), [(1, 'x')])

    def test_new_run_submission_gate_and_legacy_compatibility(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = root / 'input', root / 'workspace'
            before.mkdir(); after.mkdir()
            baseline = '```catala\n```\n'
            candidate = ('```catala\ndeclaration scope Compute:\n'
                         ' output net content money\n'
                         'scope Compute:\n definition net equals $0\n```\n')
            (before / 'Law.catala_en').write_text(baseline)
            path = after / 'Law.catala_en'
            path.write_text(candidate)
            validate_workspace(before, after)
            (root / 'config.json').write_text(json.dumps({'variable_annotations': {'policy': POLICY}}))
            with self.assertRaisesRegex(RunnerError, "variable 'net'.*inline # description"):
                validate_workspace(before, after)
            path.write_text(candidate.replace('content money', 'content money # Annual net income.'))
            validate_workspace(before, after)
            # Protected shared contracts remain byte-identical and need no retrofit.
            (before / 'sara.md').write_text('')
            (after / 'sara.md').write_text('')
            for directory in (before, after):
                (directory / 'Definitions.catala_en').write_text(
                    '```catala\ndeclaration scope Facts:\n input value content integer\n```\n')
            validate_workspace(before, after)

    def test_formalization_prompt_specifies_inline_format_and_intermediates(self):
        prompt = formalization_prompt('sara', False)
        self.assertIn('internal adjusted_income content money # Annual income', prompt)
        self.assertIn('named, annotated scope', prompt)
        self.assertIn('preceding comment alone does not satisfy', prompt)


if __name__ == '__main__':
    unittest.main()
