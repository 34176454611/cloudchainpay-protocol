import io
import stat
import unittest
import zipfile

from reference.receipt_archive import extract_receipt_archive


def make_zip(entries):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in entries:
            if isinstance(name, zipfile.ZipInfo):
                archive.writestr(name, content)
            else:
                archive.writestr(name, content)
    return output.getvalue()


class ReceiptArchiveTests(unittest.TestCase):
    def test_extracts_root_receipt_and_evidence_files(self):
        archive = make_zip([
            ("receipt.json", b'{"receipt_version":"0.1"}'),
            ("evidence/transfer.json", b'{"tx":"fixture"}'),
        ])
        receipt, files, metadata = extract_receipt_archive(archive)
        self.assertEqual(receipt, b'{"receipt_version":"0.1"}')
        self.assertEqual(files, {"evidence/transfer.json": b'{"tx":"fixture"}'})
        self.assertEqual(metadata["file_count"], 2)

    def test_rejects_missing_root_receipt(self):
        archive = make_zip([("evidence/transfer.json", b"fixture")])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive)

    def test_rejects_path_traversal(self):
        archive = make_zip([
            ("receipt.json", b"{}"),
            ("../outside.txt", b"attack"),
        ])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive)

    def test_rejects_windows_separators_and_drive_paths(self):
        for path in ("evidence\\transfer.json", "C:/evidence.bin", "/absolute.bin"):
            with self.subTest(path=path):
                archive = make_zip([("receipt.json", b"{}"), (path, b"x")])
                with self.assertRaises(ValueError):
                    extract_receipt_archive(archive)

    def test_rejects_duplicate_entry_paths(self):
        archive = make_zip([
            ("receipt.json", b"{}"),
            ("evidence/transfer.json", b"first"),
            ("evidence/transfer.json", b"second"),
        ])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive)

    def test_rejects_symlink_entries(self):
        symlink = zipfile.ZipInfo("evidence/link")
        symlink.create_system = 3
        symlink.external_attr = (stat.S_IFLNK | 0o777) << 16
        archive = make_zip([("receipt.json", b"{}"), (symlink, b"target")])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive)

    def test_enforces_archive_and_entry_size_limits(self):
        archive = make_zip([("receipt.json", b"{}"), ("evidence/blob.bin", b"123456")])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive, max_file_bytes=4)
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive, max_archive_bytes=4)

    def test_enforces_entry_count_limit(self):
        archive = make_zip([("receipt.json", b"{}"), ("a", b"a"), ("b", b"b")])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive, max_entries=2)

    def test_rejects_compression_ratio_bomb(self):
        archive = make_zip([("receipt.json", b"{}"), ("evidence/repeated.txt", b"A" * 10000)])
        with self.assertRaises(ValueError):
            extract_receipt_archive(archive, max_compression_ratio=2)


if __name__ == "__main__":
    unittest.main()
