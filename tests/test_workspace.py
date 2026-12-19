import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_environment
import install
import setup_workspace
import trans


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="논문 test ")
        self.addCleanup(tmp.cleanup)
        self.vault = Path(tmp.name)
        self.paths = trans.ensure_workspace(self.vault)
        self.pdf = self.paths["pdf"] / "study.pdf"
        self.pdf.write_bytes(b"test input")
        self.source = self.paths["trn"] / "study__source.md"
        self.source.write_text("source")

    def test_setup_and_check_use_same_folders(self):
        setup_workspace.ensure_workspace(self.vault)
        folders = check_environment.workspace_status(self.vault)["folders"]
        self.assertEqual(set(folders), {"pdf", "trn"})
        self.assertTrue(all(v["exists"] for v in folders.values()))

    def test_never_clear_an_unrelated_venv_directory(self):
        with self.assertRaises(SystemExit):
            install.create_venv(self.vault, sys.executable)
        self.assertTrue(self.pdf.is_file())

    def test_missing_empty_or_source_output_preserves_originals(self):
        empty = self.paths["trn"] / "empty.md"
        empty.write_text(" ")
        for note in (None, empty, self.source, self.pdf):
            with self.subTest(note=note), self.assertRaises(trans.PaperTranslateError):
                trans.finish_one(self.paths, self.pdf, note, str(self.source))
            self.assertTrue(self.pdf.exists() and self.source.exists())

    def test_finish_preserves_translation(self):
        final = self.paths["trn"] / "result.md"
        final.write_text("translation")
        trans.finish_one(self.paths, self.pdf, final, str(self.source))
        self.assertFalse(self.pdf.exists() or self.source.exists())
        self.assertEqual(final.read_text(), "translation")
