import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_rules', ROOT / 'scripts/check_rules.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)
PUBLISHED = len(json.loads((ROOT / 'rules-manifest.json').read_text())['rules'])


class RulesTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        shutil.copytree(ROOT / 'rules', self.root / 'rules')
        shutil.copy(ROOT / 'rules-manifest.json', self.root)

    def add_rule(self, name, **entry):
        """Write a playbook-originated rule and list it in the manifest."""
        body = (f'<!-- hotsheet:begin section={name} v=1 -->\n\n## Heading\n\nBody.\n\n'
                f'<!-- hotsheet:end section={name} -->\n')
        (self.root / f'rules/{name}.md').write_text(
            f'---\nroot: true\ntargets: ["*"]\ndescription: "{name}"\n---\n\n{body}')
        path = self.root / 'rules-manifest.json'
        manifest = json.loads(path.read_text())
        manifest['rules'].append({'name': name, 'path': f'rules/{name}.md', 'version': 1,
                                  'sha256': hashlib.sha256(body.encode()).hexdigest(), **entry})
        path.write_text(json.dumps(manifest))

    def write_bundle(self):
        bundle = self.root / 'bundle'
        manifest = json.loads((self.root / 'rules-manifest.json').read_text())
        for rule in manifest['rules']:
            for relative in rule.get('baseline_paths', []):
                path = bundle / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(checker.rule_body((self.root / rule['path']).read_text()))
        return bundle

    def test_published_rules_are_valid(self):
        self.assertEqual(checker.validate(self.root), PUBLISHED)

    def test_unreviewed_body_change_is_rejected(self):
        path = self.root / 'rules/hotsheet-visual-qa.md'
        path.write_text(path.read_text() + '\nChanged behavior.\n')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            checker.validate(self.root)

    def test_unlisted_rule_is_rejected(self):
        shutil.copy(self.root / 'rules/hotsheet-visual-qa.md', self.root / 'rules/extra.md')
        with self.assertRaisesRegex(ValueError, 'every selectable rule'):
            checker.validate(self.root)

    def test_version_mismatch_is_rejected(self):
        path = self.root / 'rules-manifest.json'
        manifest = json.loads(path.read_text())
        manifest['rules'][0]['version'] += 1
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'version mismatch'):
            checker.validate(self.root)

    def test_baseline_comparison_checks_each_destination(self):
        bundle = self.write_bundle()
        self.assertEqual(checker.validate(self.root, bundle), PUBLISHED)
        (bundle / 'plugins/codex/instructions.md').write_text('drift')
        with self.assertRaisesRegex(ValueError, 'baseline differs'):
            checker.validate(self.root, bundle)

    def test_playbook_rule_without_prefix_is_accepted(self):
        self.add_rule('sample-general-rule', tags=['general'])
        self.assertEqual(checker.validate(self.root), PUBLISHED + 1)

    def test_owner_prefixed_rule_is_accepted(self):
        self.add_rule('kerf-ui-sample', owner='kerf-ui', tags=['kerf-ui', 'typescript'])
        self.assertEqual(checker.validate(self.root), PUBLISHED + 1)

    def test_owner_prefix_mismatch_is_rejected(self):
        self.add_rule('ui-usage', owner='kerf-ui')
        with self.assertRaisesRegex(ValueError, 'owner prefix'):
            checker.validate(self.root)

    def test_malformed_names_are_rejected(self):
        for name in ('Sample-Rule', 'typescript-', '-general', 'a--b', 'rust_lint'):
            with self.subTest(name=name):
                shutil.copy(ROOT / 'rules-manifest.json', self.root)
                self.add_rule(name)
                with self.assertRaisesRegex(ValueError, 'invalid rule name'):
                    checker.validate(self.root)

    def test_invalid_tag_is_rejected(self):
        self.add_rule('sample-tagged-rule', tags=['Customer Data'])
        with self.assertRaisesRegex(ValueError, 'invalid tag'):
            checker.validate(self.root)

    def test_baseline_comparison_skips_playbook_rules(self):
        self.add_rule('sample-no-baseline')
        self.assertEqual(checker.validate(self.root, self.write_bundle()), PUBLISHED + 1)

    def test_section_markers_follow_rule_origin(self):
        self.assertEqual(checker.section_marker('hotsheet-visual-qa', 1),
                         '<!-- hotsheet:begin section=visual-qa v=1 -->')
        self.assertEqual(checker.section_marker('hotsheet-workflow', 64),
                         '<!-- hotsheet-instructions-version: 64 -->')
        self.assertEqual(checker.section_marker('kerf-ui-usage', 1),
                         '<!-- hotsheet:begin section=kerf-ui-usage v=1 -->')

    def test_claude_imports_agents(self):
        checker.validate_bootstrap(ROOT)
        (self.root / 'AGENTS.md').write_text('Shared instructions.\n')
        (self.root / 'CLAUDE.md').write_text('@AGENTS.md\n')
        checker.validate_bootstrap(self.root)

    def test_inlined_claude_instructions_are_rejected(self):
        (self.root / 'AGENTS.md').write_text('Shared instructions.\n')
        (self.root / 'CLAUDE.md').write_text('@AGENTS.md\n\nClaude-only drift.\n')
        with self.assertRaisesRegex(ValueError, 'only import AGENTS.md'):
            checker.validate_bootstrap(self.root)

    def test_missing_import_target_is_rejected(self):
        (self.root / 'CLAUDE.md').write_text('@AGENTS.md\n')
        with self.assertRaisesRegex(ValueError, 'missing AGENTS.md'):
            checker.validate_bootstrap(self.root)

    def test_machine_local_hotsheet_files_are_ignored(self):
        """HS2-W3RAMK: .gitignore, not a clone's .git/info/exclude, hides setup output."""
        patterns = [line.strip() for line in (ROOT / '.gitignore').read_text().splitlines()
                    if line.strip() and not line.startswith('#')]
        for pattern in ('/.hotsheet2/*', '!/.hotsheet2/settings.json', '/.hotsheet/',
                        '/.mcp.json', '/.claude/settings.local.json', '/.codex/config.toml',
                        '/.codex/hooks.json', '/.agents/mcp_config.json', '/opencode.json'):
            self.assertIn(pattern, patterns)

    def test_python_bytecode_caches_are_ignored(self):
        """HS2-9NE1WE: the unit-test gate must leave the clone clean."""
        self.assertIn('__pycache__/', (ROOT / '.gitignore').read_text().splitlines())

    def test_aip_bawywp_kerf_grammar_follows_the_installed_package(self):
        grammar = 'node_modules/@kerfjs/ui/docs/interaction-conventions.md'
        for relative_path in ('rules/kerf-ui-interaction-defaults.md', 'README.md'):
            with self.subTest(path=relative_path):
                source = (ROOT / relative_path).read_text()
                self.assertIn(grammar, source)
                self.assertNotIn('@kerfjs/ui@', source)

    def test_hs2_cxn6nn_feedback_requests_are_self_contained(self):
        body = checker.rule_body((ROOT / 'rules/hotsheet-ticket-driven-work.md').read_text())
        feedback = next(line for line in body.splitlines() if '`feedback_needed`' in line)
        for requirement in ('Check open tickets and code before feedback',
                            'Use `feedback_needed` for maintainer `CHOICE`',
                            'Restate every `CHOICE N: <question>` with all options listed',
                            'Never cite note IDs/ULIDs',
                            'Status, release waits and sandbox blockers use regular notes',
                            'captures and `CHOICE` options for visual tradeoffs'):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, feedback)

    def test_each_topic_has_one_owning_rule(self):
        """HS2-8S1KZG: a generated AGENTS.md states each topic once, in its owning rule."""
        bodies = {path.stem: checker.rule_body(path.read_text())
                  for path in (ROOT / 'rules').glob('*.md')}
        headings = [line for body in bodies.values() for line in body.splitlines()
                    if line.startswith('## ')]
        self.assertEqual(len(headings), len(set(headings)), 'duplicate section heading')
        workflow = bodies['hotsheet-workflow']
        self.assertNotIn('\n## Testing\n', workflow)
        self.assertNotIn('\n## Requirements & docs\n', workflow)
        owners = {
            'failure-only reporters': 'hotsheet-testing-philosophy',
            'Rerun only what failed': 'hotsheet-testing-philosophy',
            'Coverage is a floor': None,
            'transition-matrix': None,
            'Final remote CI exception': 'hotsheet-workflow',
            'Local testing when CI is unavailable': 'hotsheet-workflow',
            'Use the full-suite CI run as the shared batch gate': 'hotsheet-workflow',
            'Commit a finished, verified ticket before starting the next one': None,
            # HS2-R7G5KB
            'names every ticket slug it addresses': 'hotsheet-workflow',
            'Name every addressed ticket slug': None,
            'problem or design image': 'hotsheet-visual-qa',
            "never test against the user's running host": 'hotsheet-testing-philosophy',
            "user's running host": 'hotsheet-testing-philosophy',
            # HS2-B39GQ9
            'Create follow-up tickets immediately': None,
            'Before completing, verify the scope': None,
            'cannot proceed without a user decision': None,
            'keep its phase and ETA current': None,
            'claim_count': 'hotsheet-ticket-driven-work',
            'never correctness evidence': 'hotsheet-visual-qa',
            'wide-narrow-wide': None,
            "matches the before's component": None,
        }
        for phrase, owner in owners.items():
            found = sorted(name for name, body in bodies.items() if phrase in body)
            self.assertEqual(found, [owner] if owner else [], phrase)

    def test_hs2_49pc8z_guidance_commit_policy(self):
        workflow = checker.rule_body((ROOT / 'rules/hotsheet-workflow.md').read_text())
        policy = next(line for line in workflow.splitlines() if 'HS2-49PC8Z' in line)
        cases = {
            'refresh and ticket boundaries': ('After setup, refresh or guidance changes',
                                              'at ticket boundaries', 'staged, unstaged and new'),
            'credential refusal': ('Refuse the guidance commit', 'secrets',
                                   'without quoting sensitive values'),
            'machine path refusal': ('machine-local paths',),
            'local-only refusal': ('local-only files', 'settings.local.json'),
            'clean guidance commit': ('Review the full additions before staging',
                                      'Stage only reviewed paths by name',
                                      'check the staged diff again', 'push per project policy'),
            'separate from ticket work': ('dedicated guidance commit',
                                         'Leave unrelated staged work intact'),
        }
        for case, requirements in cases.items():
            with self.subTest(case=case):
                for requirement in requirements:
                    self.assertIn(requirement, policy)

    def test_aip_phfrk2_ci_unavailable_uses_local_platform_only(self):
        workflow = checker.rule_body((ROOT / 'rules/hotsheet-workflow.md').read_text())
        lines = workflow.splitlines()
        policy = next(line for line in lines if 'Local testing when CI is unavailable' in line)
        for requirement in ('CI is unconfigured, disabled, or inaccessible',
                            "automatically run affected checks only on the "
                            "current machine's OS and architecture",
                            'Skip CI and non-local platforms',
                            'Record the reason, tested platform, results and skipped coverage',
                            'Complete after passing local gates and verifying '
                            'integration and the required push',
                            'Pending or failed CI follows normal CI rules'):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, policy)
        for heading in ('Final remote CI exception', 'Use the full-suite CI run as the shared batch gate'):
            with self.subTest(heading=heading):
                guidance = next(line for line in lines if heading in line)
                self.assertIn('when ci is available', guidance.lower())

    def test_hs2_5bnwvn_provisional_dependents_keep_their_gates(self):
        workflow = checker.rule_body((ROOT / 'rules/hotsheet-workflow.md').read_text())
        start = workflow.index('- **Provisional dependents (opt-in) (HS2-5BNWVN).**')
        self.assertLess(workflow.index('Final remote CI exception'), start)
        self.assertLess(start, workflow.index('Use the full-suite CI run as the shared batch gate'))
        policy = workflow[start:].splitlines()[0]
        for requirement in ('committed speculation policy', '`final_testing` prerequisite',
                            '`CI gate commit` reachable from the shipping branch',
                            'pending covering gate', 'Record both',
                            'its own ticket and integration gates', 'Complete only after base confirmation',
                            'mark it at risk and repair the prerequisite first', 'rebasing onto the fix',
                            'next covering run', 'explicitly reopen it', 'Keep the record',
                            'gate events without polling'):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, policy)

    def test_hs2_5bnwvn_keeps_activity_and_shared_staging_guards(self):
        workflow = checker.rule_body((ROOT / 'rules/hotsheet-workflow.md').read_text())
        phases = next(line for line in workflow.splitlines() if 'Record phases immediately' in line)
        self.assertIn('Phases record progress. Only a live claim signals activity.', phases)
        integration = next(line for line in workflow.splitlines() if 'Integrate side-branch' in line)
        self.assertIn('Stage only your own named paths in shared checkouts.', integration)
        self.assertIn('Inspect the staged diff.', integration)

    def test_hs2_js9a83_compressed_rules_preserve_lifecycle_and_retry_contracts(self):
        workflow = checker.rule_body((ROOT / 'rules/hotsheet-workflow.md').read_text())
        for contract in ('Claim before editing', 'Release whenever work stops',
                         'File follow-ups immediately, without asking', '## Preliminary thoughts',
                         '## Confidence', '--note-confidence', 'high/medium/low',
                         'CI gate commit:', 'complete only after green covering CI',
                         'Never backfill phases', 'Never execute notification commands',
                         'Pushing is up to this repository'):
            self.assertIn(contract, workflow)
        # HS2-JS9A83: setup replaces this byte-exact legacy policy anchor.
        self.assertIn(
            '**Pushing is up to this repository.** Follow whatever push/PR/review conventions this project\n'
            'already uses; this default guidance does not require or forbid pushing on its own.', workflow)
        operations = checker.rule_body((ROOT / 'rules/test-operations.md').read_text())
        for contract in ('Retries occur only in full CI, at most two',
                         'ticket for every retried test', 'one-to-one in CI',
                         'without retries under full-suite load',
                         'global setup', 'never fixed delays'):
            self.assertIn(contract, operations)

    def test_hs2_8hcba1_completed_side_branch_work_lives_on_the_remote(self):
        workflow = checker.rule_body((ROOT / 'rules/hotsheet-workflow.md').read_text())
        for contract in ('Completed work is always on the remote',
                         '`merge-pending/<SLUG>[-<label>]`',
                         'a batch uses its integration ticket',
                         'the note names branch, commit and integration ticket',
                         'secrets, customer data and machine-local paths before pushing',
                         'by merge or cherry-pick, never rebase or force-push',
                         'the integration ticket deletes it once its commits are on the shipping branch'):
            self.assertIn(contract, workflow)

    def test_hs2_9jb8ee_compressed_rules_keep_release_and_ui_exceptions(self):
        contracts = {
            'release-scripts': ('tag-only from HEAD: no version bump, changelog or commit',
                                'After a partial release commit, stage nothing and proceed to tag',
                                'never checks out or executes repository code',
                                'Test/build/pack jobs hold no publish credential',
                                'never replace curated history',
                                'Published versions are never unpublished or re-tagged'),
            'deployment-scripts': ('stop with exit 0 until filled',
                                   'running-service changes require confirmation',
                                   'Secret values never enter argv',
                                   'Never auto-approve destruction of stateful resources'),
            'git-commit-and-push': ('never `git add -A` or `git add .`',
                                    'Never bypass hooks', 'never guess',
                                    'push-per-ticket', 'push-per-batch'),
            'ui-composition': ('Bounded one-screen exception',
                               'wait for feedback before building further',
                               'wait before deriving further tickets or screens',
                               'Honor explicit design-system composition exceptions',
                               'name conflict/API and file the gap'),
            'gitgist-release-notes': ('Never repeat repository settings as flags in CI',),
            'kerf-ui-usage': ('Before editing any file importing', '<button type="button">',
                              'failOn: warning',
                              'no suppressions', 'Doctor budgets/profile exceptions only decrease'),
        }
        for name, phrases in contracts.items():
            body = checker.rule_body((ROOT / f'rules/{name}.md').read_text())
            for phrase in phrases:
                with self.subTest(rule=name, contract=phrase):
                    self.assertIn(phrase, body)


if __name__ == '__main__':
    unittest.main()
