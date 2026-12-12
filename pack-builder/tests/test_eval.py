"""#170: grade the recorded pack-builder run with core's `evals.py check`, as a person grading a new
run would. Nothing here calls a model: the recording was written by hand from the skill's steps,
and only that output is graded."""
import contextlib
import io
import subprocess
import sys
import unittest
from pathlib import Path

import brainrc

PACK = Path(__file__).resolve().parent.parent
RUN = PACK / "evals" / "runs" / "pack-builder-001"
CASE = PACK / "evals" / "cases" / "pack-builder-001.toml"
EVALS = Path(brainrc.__file__).resolve().parent.parent / "scripts" / "evals.py"


class RecordedRunTest(unittest.TestCase):
    def test_the_recorded_run_passes_its_case(self):
        if not EVALS.is_file() or '"run_dir"' not in EVALS.read_text(encoding="utf-8"):
            self.skipTest("needs a brainrc checkout whose scripts/evals.py grades run_dir cases (brainrc#170)")
        # The case validates with `fetch_defaults = true`, beside Gatework at the ref core pins. Offline,
        # with no clone of it yet, that can't run, so skip rather than fail; any other error fails.
        from brainrc import config, packs
        try:
            with contextlib.redirect_stdout(io.StringIO()):  # its FETCH line
                packs.pinned_defaults()
        except config.ConfigError as e:
            if not str(e).startswith(("git fetch failed", "git fetch timed out")):
                raise
            self.skipTest(f"the default packs can't be fetched, so the case can't validate beside them: {e}")
        done = subprocess.run([sys.executable, str(EVALS), "check", str(RUN), str(CASE)],
                              capture_output=True, text=True, timeout=900)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("PASS pack acme-web validates as of 2026-12-01: 1 domain rows, 2 tripwires, facts", done.stdout)

    def test_the_input_is_the_sample_and_its_answers(self):
        self.assertTrue((RUN / "input" / "CLAUDE.sample.md").is_file())
        self.assertTrue((RUN / "input" / "answers.toml").is_file())
        self.assertTrue((RUN / "acme-web" / "pack.toml").is_file())
