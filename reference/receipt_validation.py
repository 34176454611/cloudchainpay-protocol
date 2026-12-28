"""Portable Payment Receipt evidence-manifest and revision validation.

This module validates local package integrity only. It does not establish the
truth of blockchain observations, Registry state, finality, or issuer authority.
"""
import hashlib
import re
from pathlib import PurePosixPath


HEX_32 = re.compile(r"^[0-9a-f]{64}$")


def _safe_relative_path(value):
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("manifest path must be a non-empty POSIX relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError("manifest path must not be absolute or contain traversal segments")
    if path.as_posix() != value:
        raise ValueError("manifest path must use canonical POSIX separators")
    return value


def validate_evidence_manifest(manifest):
    """Validate manifest structure, identifiers, paths, and hash encodings."""
    if not isinstance(manifest, dict):
        raise ValueError("evidence_manifest must be an object")
    if manifest.get("manifest_version") != "0.1":
        raise ValueError("unsupported evidence manifest version")
    if manifest.get("hash_algorithm") != "SHA-256":
        raise ValueError("evidence manifest must use SHA-256")
    entries = manifest.get("entries")
    if not isinstance(entries, list):
        raise ValueError("evidence manifest entries must be an array")
    item_ids, paths = set(), set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("manifest entry must be an object")
        required = {"item_id", "path", "byte_length", "hash_algorithm", "content_hash"}
        if not required.issubset(entry):
            raise ValueError("manifest entry is missing required fields")
        item_id = entry["item_id"]
        if not isinstance(item_id, str) or not item_id:
            raise ValueError("manifest item_id must be a non-empty string")
        if item_id in item_ids:
            raise ValueError("duplicate manifest item_id")
        item_ids.add(item_id)
        path = _safe_relative_path(entry["path"])
        if path in paths:
            raise ValueError("duplicate manifest path")
        paths.add(path)
        length = entry["byte_length"]
        if isinstance(length, bool) or not isinstance(length, int) or length < 0:
            raise ValueError("manifest byte_length must be a non-negative integer")
        if entry["hash_algorithm"] != "SHA-256":
            raise ValueError("manifest entry must use SHA-256")
        if not isinstance(entry["content_hash"], str) or not HEX_32.fullmatch(entry["content_hash"]):
            raise ValueError("manifest content_hash must be 64 lowercase hexadecimal characters")
        external = entry.get("external_reference", False)
        if not isinstance(external, bool):
            raise ValueError("external_reference must be a boolean")
    return True


def verify_manifest_files(manifest, files):
    """Verify embedded manifest entries against {canonical_path: raw_bytes}."""
    validate_evidence_manifest(manifest)
    if not isinstance(files, dict):
        raise TypeError("files must be a mapping of paths to raw bytes")
    results = []
    for entry in manifest["entries"]:
        path = entry["path"]
        external = entry.get("external_reference", False)
        if external:
            if path in files:
                raise ValueError("external manifest reference must not be represented as an embedded file")
            results.append({"item_id": entry["item_id"], "status": "EXTERNAL_UNAVAILABLE"})
            continue
        if path not in files:
            results.append({"item_id": entry["item_id"], "status": "MISSING"})
            continue
        raw = files[path]
        if not isinstance(raw, bytes):
            raise TypeError("manifest file values must be raw bytes")
        actual_hash = hashlib.sha256(raw).hexdigest()
        if len(raw) != entry["byte_length"] or actual_hash != entry["content_hash"]:
            results.append({"item_id": entry["item_id"], "status": "INTEGRITY_MISMATCH"})
        else:
            results.append({"item_id": entry["item_id"], "status": "VERIFIED"})
    return results


def validate_receipt_revision_chain(revisions):
    """Validate an ordered receipt revision sequence by content-hash links."""
    if not isinstance(revisions, list) or not revisions:
        raise ValueError("revisions must be a non-empty ordered list")
    previous_hash = None
    receipt_id = None
    payment_id = None
    for index, receipt in enumerate(revisions):
        if not isinstance(receipt, dict):
            raise ValueError("each receipt revision must be an object")
        revision_number = receipt.get("receipt_revision")
        if isinstance(revision_number, bool) or not isinstance(revision_number, int) or revision_number != index + 1:
            raise ValueError("receipt revisions must be positive contiguous integers starting at one")
        if index == 0:
            if receipt.get("previous_revision_hash") is not None:
                raise ValueError("first receipt revision must not reference a previous revision")
            receipt_id = receipt.get("receipt_id")
            payment_id = receipt.get("payment_id")
            if not isinstance(receipt_id, str) or not receipt_id:
                raise ValueError("receipt_id must be a non-empty string")
            if not isinstance(payment_id, str) or not re.fullmatch(r"ccp1_[0-9a-f]{64}", payment_id):
                raise ValueError("payment_id must be a canonical Payment ID")
        else:
            if receipt.get("receipt_id") != receipt_id or receipt.get("payment_id") != payment_id:
                raise ValueError("receipt_id and payment_id must remain stable across revisions")
            if receipt.get("previous_revision_hash") != previous_hash:
                raise ValueError("previous_revision_hash does not link to prior content_hash")
        content_hash = receipt.get("content_hash")
        if not isinstance(content_hash, dict) or content_hash.get("algorithm") != "SHA-256":
            raise ValueError("each revision must contain a SHA-256 content_hash")
        value = content_hash.get("value")
        if not isinstance(value, str) or not HEX_32.fullmatch(value):
            raise ValueError("each revision content hash must be 64 lowercase hexadecimal characters")
        previous_hash = value
    return True
