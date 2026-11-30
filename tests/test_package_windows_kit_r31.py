"""R31 fixed authored checkout kit integrity tests; not a general ZIP auditor.

A's existing Linux package job may set CBDK_R31_VERIFY_BUILT_KIT=1 after
building the kit once. Ordinary matrix tests use only tiny synthetic fixtures.
Do not extract ZIPs or execute their contents. No public validator or installer.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tempfile
import tomllib
import unittest
from unittest.mock import patch
import warnings
from zipfile import ZipFile, ZipInfo

from scripts import package_windows_kit as builder

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "Chappy-Blender-DevKit/"
PROVIDER = "experiments/team_a_staged/providers/"
PROVIDER_ZIP = PROVIDER + "chappy_joint_maker_v042_debug_fix.zip"
REQUIRED = {
    "run_blender_tests_windows.bat", "scripts/windows_run_blender_tests.ps1",
    "cbdk/evidence.py", "docs/TEST_ENVIRONMENT.md", "pyproject.toml",
}


def _check_name(name):
    """Only normalized relative names in this fixed ASCII checkout."""
    if not isinstance(name, str) or not name or not name.isascii():
        raise ValueError("name_invalid")
    parts = name.split("/")
    if any(not part or part in (".", "..") or part.endswith((" ", "."))
           or any(c in part for c in '\\:*?"<>|') for part in parts):
        raise ValueError("name_invalid")
    if any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise ValueError("name_invalid")
    if PurePosixPath(name).as_posix() != name:
        raise ValueError("name_invalid")


def _allowed(tracked):
    """Independent policy for this checkout, never use builder's filter."""
    output = {}
    folded = set()
    for name, body in tracked.items():
        _check_name(name)
        key = name.casefold()
        if key in folded:
            raise ValueError("name_collision")
        folded.add(key)
        if name.startswith(PROVIDER) or name == "reports/README.md":
            continue
        if name.startswith(("input_sources_private/", "reports/", "dist/")):
            raise ValueError("tracked_private_or_generated")
        output[PREFIX + name] = body
    if not {PREFIX + name for name in REQUIRED} <= set(output):
        raise ValueError("required_missing")
    return output


def _verify_fixed_archive(path, expected):
    """Compare only known expected members and bounded known byte lengths."""
    with ZipFile(path) as archive:
        infos = archive.infolist()
        seen = set()
        for info in infos:
            name = info.orig_filename
            _check_name(name)
            if not name.startswith(PREFIX) or name != info.filename:
                raise ValueError("prefix_invalid")
            key = name.casefold()
            if key in seen:
                raise ValueError("duplicate_entry")
            seen.add(key)
            relative = name[len(PREFIX):]
            if relative.startswith((PROVIDER, "input_sources_private/", "reports/", "dist/")):
                raise ValueError("excluded_entry")
            if (info.is_dir() or info.flag_bits & 1
                    or stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG)):
                raise ValueError("entry_type_invalid")
            if name not in expected:
                raise ValueError("unexpected_entry")
            body = expected[name]
            if info.file_size != len(body):
                raise ValueError("content_mismatch")
            # Size checked against actual source before bounded read.
            if archive.read(info) != body:
                raise ValueError("content_mismatch")
        if {info.filename for info in infos} != set(expected):
            raise ValueError("entry_missing")
    return len(infos)


def _fixed_checkout():
    """Independent HEAD tree, not the index listing used by the builder.

    The existing Ubuntu kit job uses a clean checkout. Raw blob SHA verifies
    tracked bytes (including excluded authored provider) without reading
    private sources. Never use this against arbitrary working directories.
    """
    entries = subprocess.check_output(
        ["git", "ls-tree", "-r", "-z", "--full-tree", "HEAD"], cwd=ROOT
    ).split(b"\0")
    tracked = {}
    for entry in entries:
        if not entry:
            continue
        meta, raw_name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        name = raw_name.decode("utf-8")
        _check_name(name)
        if name in tracked or mode not in ("100644", "100755") or kind != "blob":
            raise ValueError("tracked_entry_invalid")
        if name.startswith(("input_sources_private/", "dist/")) or (
                name.startswith("reports/") and name != "reports/README.md"):
            raise ValueError("tracked_private_or_generated")
        path = ROOT / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
            raise ValueError("tracked_entry_invalid")
        body = path.read_bytes()
        actual = hashlib.sha1(b"blob " + str(len(body)).encode("ascii") + b"\0" + body).hexdigest()
        if actual != oid:
            raise ValueError("tracked_source_changed")
        tracked[name] = body
    if PROVIDER_ZIP not in tracked or "reports/README.md" not in tracked:
        raise ValueError("fixed_checkout_missing")
    return tracked


def _synthetic_tracked():
    result = {name: ("fixed " + name).encode("ascii") for name in REQUIRED}
    result.update({"cbdk/__init__.py": b"trusted", "docs/other.md": b"local guide",
                   PROVIDER_ZIP: b"excluded synthetic ZIP",
                   PROVIDER+"README.md": b"excluded readme",
                   "reports/README.md": b"excluded stub"})
    return result


class R31KitIntegrityTests(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "existing kit builder runs on Linux")
    def test_existing_builder_against_independent_tiny_fixture(self):
        tracked = _synthetic_tracked()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, body in tracked.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(body)
            # Real builder on controlled fixture only, never a second full kit.
            raw = b"\0".join(name.encode("ascii") for name in tracked) + b"\0"
            target = root / "isolated" / "kit.zip"
            with patch.object(builder, "ROOT", root), patch.object(
                    builder.subprocess, "check_output", return_value=raw):
                self.assertEqual(builder.build(target), len(_allowed(tracked)))
            self.assertEqual(_verify_fixed_archive(target, _allowed(tracked)), len(_allowed(tracked)))
            self.assertEqual({name: (root/name).read_bytes() for name in tracked}, tracked)

    def test_missing_duplicate_unexpected_excluded_and_changed_bytes(self):
        expected = _allowed(_synthetic_tracked())
        entries = list(expected.items())
        first, body = entries[0]
        cases = [
            ("entry_missing", entries[1:]),
            ("duplicate_entry", entries + [(first, body)]),
            ("duplicate_entry", entries + [(PREFIX+first[len(PREFIX):].upper(), body)]),
            ("unexpected_entry", entries + [(PREFIX+"unknown.txt", b"x")]),
            ("excluded_entry", entries + [(PREFIX+PROVIDER_ZIP, b"x")]),
            ("excluded_entry", entries + [(PREFIX+PROVIDER+"README.md", b"x")]),
            ("excluded_entry", entries + [(PREFIX+"input_sources_private/local.py", b"x")]),
            ("excluded_entry", entries + [(PREFIX+"reports/latest/result.json", b"x")]),
            ("excluded_entry", entries + [(PREFIX+"reports/ci/output.glb", b"x")]),
            ("excluded_entry", entries + [(PREFIX+"reports/README.md", b"x")]),
            ("excluded_entry", entries + [(PREFIX+"dist/generated.zip", b"x")]),
            ("name_invalid", entries + [(PREFIX+"../escape", b"x")]),
            ("name_invalid", entries + [(PREFIX+"docs\\bad", b"x")]),
            ("prefix_invalid", entries + [("other/file", b"x")]),
            ("content_mismatch", [(first, b"X"*len(body))]+entries[1:]),
            ("content_mismatch", [(first, body+b"X")]+entries[1:]),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"negative.zip"
            for reason, rows in cases:
                with self.subTest(reason=reason):
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", UserWarning)
                        with ZipFile(path,"w") as archive:
                            for name, data in rows:
                                # ZipInfo(name) normalizes os.sep on Windows.
                                # Preserve the deliberately malformed raw member
                                # name identically across the CI platforms.
                                info = ZipInfo(name)
                                info.filename = name
                                archive.writestr(info, data)
                    with ZipFile(path) as archive:
                        self.assertEqual([info.orig_filename for info in archive.infolist()],
                                         [name for name, _ in rows])
                    with self.assertRaisesRegex(ValueError, reason):
                        _verify_fixed_archive(path,expected)

    def test_expected_inventory_rejects_private_and_missing_required(self):
        for name in ("input_sources_private/user.py","reports/ci/x.json","dist/x.zip"):
            tracked=_synthetic_tracked()
            tracked[name]=b"synthetic"
            with self.assertRaisesRegex(ValueError,"tracked_private_or_generated"):
                _allowed(tracked)
        for name in REQUIRED:
            tracked=_synthetic_tracked()
            del tracked[name]
            with self.assertRaisesRegex(ValueError,"required_missing"):
                _allowed(tracked)
        tracked=_synthetic_tracked()
        tracked["DOCS/other.md"]=b"duplicate windows name"
        with self.assertRaisesRegex(ValueError,"name_collision"):
            _allowed(tracked)

    @unittest.skipUnless(os.environ.get("CBDK_R31_VERIFY_BUILT_KIT") == "1" and os.name == "posix",
                         "A's existing Linux kit job only; no duplicate full build")
    def test_actual_existing_kit_against_exact_checkout(self):
        before = _fixed_checkout()
        expected = _allowed(before)
        metadata = tomllib.loads(before["pyproject.toml"].decode("utf-8"))["project"]
        self.assertEqual(metadata["version"], "0.17.0")
        self.assertEqual(metadata["requires-python"], ">=3.11,<3.14")
        self.assertIn("Proprietary", metadata["license"]["text"])
        path = ROOT / "dist" / "CBDK_v0.17.0_Windows_Blender_DevKit.zip"
        self.assertEqual(builder.default_output(ROOT), path)
        self.assertTrue(path.is_file() and not path.is_symlink())
        count = _verify_fixed_archive(path, expected)
        self.assertEqual(_fixed_checkout(), before)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"CBDK_R31_KIT_INTEGRITY_PASS files={count} sha256={digest} tracked={len(before)} "
              "source_bytes_match_HEAD=true provider_excluded=true distribution_authorized=false", flush=True)


if __name__ == "__main__":
    unittest.main()
