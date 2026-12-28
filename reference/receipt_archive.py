"""Safe ZIP reader for portable offline Receipt packages.

Archive convention: one root-level receipt.json plus zero or more evidence
files whose canonical relative paths are referenced by the Receipt manifest.
This helper extracts bytes only; the offline preflight performs validation.
"""
from io import BytesIO
import stat
import zipfile
from pathlib import PurePosixPath


def _canonical_archive_path(name, is_directory=False):
    if not isinstance(name, str) or not name or "\x00" in name or "\\" in name:
        raise ValueError("archive entry path must be a non-empty canonical POSIX path")
    raw = name[:-1] if is_directory and name.endswith("/") else name
    if not raw or raw.startswith("/"):
        raise ValueError("archive entry path must be relative")
    path = PurePosixPath(raw)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError("archive entry path contains an unsafe segment")
    if path.as_posix() != raw:
        raise ValueError("archive entry path is not canonical")
    if path.parts and ":" in path.parts[0]:
        raise ValueError("archive entry path must not contain a drive prefix")
    return raw


def extract_receipt_archive(
    archive_bytes,
    *,
    max_archive_bytes=64 * 1024 * 1024,
    max_entries=1024,
    max_file_bytes=16 * 1024 * 1024,
    max_total_uncompressed_bytes=64 * 1024 * 1024,
    max_compression_ratio=100,
):
    """Return (receipt_json_bytes, evidence_files, archive_metadata)."""
    if not isinstance(archive_bytes, bytes):
        raise TypeError("archive_bytes must be bytes")
    if not 0 < len(archive_bytes) <= max_archive_bytes:
        raise ValueError("Receipt archive size is outside the configured bounds")
    try:
        archive = zipfile.ZipFile(BytesIO(archive_bytes), "r")
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError("Receipt archive is not a valid ZIP file") from exc

    with archive:
        infos = archive.infolist()
        if not infos or len(infos) > max_entries:
            raise ValueError("Receipt archive entry count is outside the configured bounds")

        seen_paths = set()
        receipt_bytes = None
        evidence_files = {}
        total_uncompressed = 0

        for info in infos:
            is_directory = info.is_dir()
            path = _canonical_archive_path(info.filename, is_directory)
            if path in seen_paths:
                raise ValueError("Receipt archive contains duplicate paths")
            seen_paths.add(path)

            mode = (info.external_attr >> 16) & 0xFFFF
            file_type = stat.S_IFMT(mode)
            if is_directory:
                if file_type not in (0, stat.S_IFDIR):
                    raise ValueError("directory entry has an invalid file type")
                continue
            if file_type not in (0, stat.S_IFREG):
                raise ValueError("Receipt archive must not contain symlinks or special files")
            if info.flag_bits & 0x1:
                raise ValueError("encrypted Receipt archive entries are not supported")
            if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError("Receipt archive uses an unsupported compression method")
            if info.file_size < 0 or info.file_size > max_file_bytes:
                raise ValueError("Receipt archive file exceeds the configured size limit")
            if info.compress_size < 0:
                raise ValueError("Receipt archive entry has an invalid compressed size")
            ratio = info.file_size / max(info.compress_size, 1)
            if ratio > max_compression_ratio:
                raise ValueError("Receipt archive entry exceeds the configured compression-ratio limit")
            total_uncompressed += info.file_size
            if total_uncompressed > max_total_uncompressed_bytes:
                raise ValueError("Receipt archive exceeds the total uncompressed size limit")

            chunks = []
            actual_size = 0
            try:
                with archive.open(info, "r") as stream:
                    while True:
                        chunk = stream.read(min(65536, max_file_bytes + 1 - actual_size))
                        if not chunk:
                            break
                        actual_size += len(chunk)
                        if actual_size > max_file_bytes:
                            raise ValueError("Receipt archive file exceeds the configured size limit")
                        chunks.append(chunk)
            except (zipfile.BadZipFile, RuntimeError, OSError) as exc:
                raise ValueError("Receipt archive entry could not be safely decompressed") from exc
            if actual_size != info.file_size:
                raise ValueError("Receipt archive entry size does not match its directory metadata")
            content = b"".join(chunks)

            if path == "receipt.json":
                receipt_bytes = content
            else:
                evidence_files[path] = content

        if receipt_bytes is None:
            raise ValueError("Receipt archive must contain exactly one root-level receipt.json")

        return receipt_bytes, evidence_files, {
            "entry_count": len(infos),
            "file_count": len(evidence_files) + 1,
            "uncompressed_bytes": total_uncompressed,
        }


def preflight_receipt_archive(
    archive_bytes,
    merchant_public_key_raw,
    issuer_public_key_raw,
    chain_profiles,
    asset_profiles,
    revision_history=None,
    **archive_limits,
):
    """Extract a ZIP package and pass its Receipt/evidence bytes to offline preflight."""
    from reference.offline_preflight import preflight_receipt_document

    receipt_bytes, evidence_files, metadata = extract_receipt_archive(
        archive_bytes, **archive_limits
    )
    from reference.intent_crypto import parse_json_document
    receipt_document = parse_json_document(receipt_bytes)
    if not isinstance(receipt_document, dict):
        raise ValueError("Receipt archive root document must be a JSON object")
    manifest = receipt_document.get("evidence_manifest")
    if isinstance(manifest, dict) and isinstance(manifest.get("entries"), list):
        if any(
            isinstance(entry, dict) and entry.get("path") == "receipt.json"
            for entry in manifest["entries"]
        ):
            raise ValueError("root receipt.json MUST NOT be an Evidence Manifest item")
        expected_embedded_paths = {
            entry.get("path")
            for entry in manifest["entries"]
            if isinstance(entry, dict) and entry.get("external_reference", False) is False
            and isinstance(entry.get("path"), str)
        }
        unreferenced_paths = set(evidence_files).difference(expected_embedded_paths)
        if unreferenced_paths:
            raise ValueError("Receipt archive contains files not referenced by the Evidence Manifest")
    result = preflight_receipt_document(
        receipt_bytes,
        evidence_files,
        merchant_public_key_raw,
        issuer_public_key_raw,
        chain_profiles,
        asset_profiles,
        revision_history=revision_history,
    )
    result["archive"] = metadata
    return result
