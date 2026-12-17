import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.restore_maqam_daw_archive import restore_archive, safe_member_target


class ArchiveRestoreTests(unittest.TestCase):
    def test_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "out"
            root.mkdir()
            member = zipfile.ZipInfo("../outside.txt")
            with self.assertRaises(ValueError):
                safe_member_target(root, member)

    def test_rejects_windows_style_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "out"
            root.mkdir()
            member = zipfile.ZipInfo(r"..\\outside.txt")
            with self.assertRaises(ValueError):
                safe_member_target(root, member)

    def test_rejects_drive_qualified_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "out"
            root.mkdir()
            member = zipfile.ZipInfo(r"C:\\outside.txt")
            with self.assertRaises(ValueError):
                safe_member_target(root, member)

    def test_restores_valid_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive_path = root / "source.zip"
            output = root / "out"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("maqam-daw/readme.txt", "source data")
            count = restore_archive(archive_path, output)
            self.assertEqual(count, 1)
            self.assertEqual(
                (output / "maqam-daw/readme.txt").read_text(encoding="utf-8"),
                "source data",
            )


if __name__ == "__main__":
    unittest.main()
