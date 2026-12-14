"""Fresh local CLI programs, actual Memory writer/publications, separate archive."""

from contextlib import closing
import hashlib
import json
import os
import shutil
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_mcp_current_evidence as source
from orderguard_memory import briefing_archive as prepared
from orderguard_memory.store import Memory


class BriefingArchiveTest(unittest.TestCase):
    def cmd(self, env, operation, *args, module="briefing_archive"):
        return subprocess.run([sys.executable, "-B", "-m", f"orderguard_memory.{module}", operation, *args],
                              cwd=source.ROOT, env={**env, "PYTHONIOENCODING": "utf-8"},
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=15)

    def collect(self, env):
        return self.cmd(env, "capture", "--claim", source.KEY, "--valid-at", "12")

    def actual_stdout(self, env):
        result = self.cmd(env, "--claim", source.KEY, "--valid-at", "12", module="evidence_briefing")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        return result.stdout

    def enrolled(self, root):
        path = root / "prepared.sqlite"
        memory = Memory(path)
        with closing(memory.db):
            memory.add(prepared.HEADER_ID, source.STAMP, prepared.HEADER_KIND, source.SCOPE,
                       "archive enrollment", prepared.header_body(source.SCOPE))
        return path

    def source_fixture(self, root):
        generations = root / "controlled-generations"
        generations.mkdir()
        return source.Fixture(generations)

    def guarded_result(self, result, reason, code=3):
        self.assertEqual(result.returncode, code)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr, f"Prepared briefing unavailable: {reason}\n".encode())

    def test_exact_terminal_bytes_reopen_after_commit_and_republication(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture = self.source_fixture(root)
            with closing(fixture.writer.db):
                self.assertEqual(fixture.writer.db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
                archive = self.enrolled(root)
                env = fixture.environment() | {prepared.ARCHIVE_ENV: str(archive)}
                head_before = fixture.writer.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
                original = self.actual_stdout(env)
                receipt_cmd = self.collect(env)
                self.assertEqual(receipt_cmd.returncode, 0, receipt_cmd.stderr)
                receipt = json.loads(receipt_cmd.stdout)
                self.assertEqual(receipt["status"], "PREPARED_ONLY")
                self.assertEqual(receipt["prepared_sha256"], hashlib.sha256(original).hexdigest())
                self.assertEqual(receipt["prepared_bytes"], len(original))
                self.assertEqual(receipt["sampled_writer_frontier"], {"sequence": head_before[0], "head_sha256": head_before[1]})
                self.assertEqual(self.collect(env).stdout, receipt_cmd.stdout)
                initialized_archive = archive.read_bytes()
                self.guarded_result(self.cmd(env, "capture", "--claim", "absent", "--valid-at", "12"),
                                    "MISSING_EVIDENCE")
                self.assertEqual(archive.read_bytes(), initialized_archive)
                self.assertEqual(fixture.writer.db.execute(
                    "SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone(), head_before)
                fixture.advance_writer()
                self.assertTrue(fixture.writer_path.with_name("writer.sqlite-wal").exists())
                self.guarded_result(self.collect(env), "PUBLICATION_LAG")
                self.assertEqual(archive.read_bytes(), initialized_archive)

                # Reopening needs no native writer or publication. In particular, do not
                # accidentally reconstruct the old byte string from the latest projector.
                archived_env = {"PYTHONPATH": env["PYTHONPATH"], prepared.ARCHIVE_ENV: str(archive),
                                prepared.ENV + "SCOPE": source.SCOPE}
                while_lagged = self.cmd(archived_env, "reopen", "--report-id", receipt["report_id"])
                self.assertEqual(while_lagged.returncode, 0, while_lagged.stderr)
                self.assertEqual(while_lagged.stdout, original)
                fixture.publish("corrected")
                corrected_cmd = self.collect(env)
                self.assertEqual(corrected_cmd.returncode, 0, corrected_cmd.stderr)
                corrected = json.loads(corrected_cmd.stdout)
                self.assertNotEqual(corrected["report_id"], receipt["report_id"])
                self.assertEqual(corrected["sampled_writer_frontier"]["sequence"], 3)
                before_reopen = archive.read_bytes()
                after = self.cmd(archived_env, "reopen", "--report-id", receipt["report_id"])
                self.assertEqual(after.returncode, 0, after.stderr)
                self.assertEqual(after.stdout, original)
                self.assertIn(source.OLD.encode(), after.stdout)
                self.assertNotIn(source.NEW.encode(), after.stdout)
                self.assertEqual(archive.read_bytes(), before_reopen)
                with closing(sqlite3.connect(archive)) as conn:
                    self.assertEqual(conn.execute("select count(*) from log").fetchone(), (3,))

    def test_missing_wrong_scope_and_non_enrolled_archives_withhold_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = self.enrolled(root)
            absent = root / "absent.sqlite"
            ident = "briefing/" + "0"*64
            env = {"PYTHONPATH": str(source.ROOT / "python"), prepared.ARCHIVE_ENV: str(archive),
                   prepared.ENV + "SCOPE": source.SCOPE}
            self.guarded_result(self.cmd(env, "reopen", "--report-id", ident), "ARCHIVE_REPORT_MISSING", 4)
            self.guarded_result(self.cmd(env | {prepared.ENV+"SCOPE": "fictional/other"}, "reopen",
                                         "--report-id", ident), "ARCHIVE_SCOPE_MISMATCH")
            self.guarded_result(self.cmd(env | {prepared.ARCHIVE_ENV: str(absent)}, "reopen",
                                         "--report-id", ident), "ARCHIVE_UNAVAILABLE")
            self.assertFalse(absent.exists())
            not_enrolled = root / "valid-but-not-enrolled.sqlite"
            with closing(Memory(not_enrolled).db):
                pass
            self.guarded_result(self.cmd(env | {prepared.ARCHIVE_ENV: str(not_enrolled)}, "reopen",
                                         "--report-id", ident), "ARCHIVE_ENROLLMENT_UNAVAILABLE")

    def test_conflicting_same_id_and_corrupt_prepared_payload_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture = self.source_fixture(root)
            with closing(fixture.writer.db):
                archive = self.enrolled(root)
                env = fixture.environment() | {prepared.ARCHIVE_ENV: str(archive)}
                old = self.actual_stdout(env)
                good = prepared.archive_record(old)
                different = source.OLD.replace("8", "9")
                changed = old.replace(source.OLD.encode(), different.encode()).replace(
                    hashlib.sha256(source.OLD.encode()).hexdigest().encode(),
                    hashlib.sha256(different.encode()).hexdigest().encode())
                alternate = prepared.archive_record(changed)
                self.assertEqual(alternate["report_id"], good["report_id"])  # same receipt identity, different bytes
                self.assertNotEqual(alternate["prepared_sha256"], good["prepared_sha256"])
                m = Memory(archive)
                with closing(m.db):
                    m.add(good["report_id"], source.STAMP, prepared.RECORD_KIND, source.SCOPE,
                          "Prepared briefing", prepared.canonical(alternate))
                    self.assertTrue(m.verify())
                    with self.assertRaises(sqlite3.IntegrityError):
                        m.db.execute("UPDATE log SET body='tampered' WHERE id=?", (good["report_id"],))
                unchanged = archive.read_bytes()
                self.guarded_result(self.collect(env), "ARCHIVE_CONFLICT")
                self.assertEqual(archive.read_bytes(), unchanged)
                corrupt_dir = root / "corrupt"
                corrupt_dir.mkdir()
                corrupt = self.enrolled(corrupt_dir)
                alternate["prepared_sha256"] = "0"*64
                second = Memory(corrupt)
                with closing(second.db):
                    second.add(good["report_id"], source.STAMP, prepared.RECORD_KIND, source.SCOPE,
                               "Prepared briefing", prepared.canonical(alternate))
                    self.assertTrue(second.verify())
                bad = env | {prepared.ARCHIVE_ENV: str(corrupt)}
                self.guarded_result(self.cmd(bad, "reopen", "--report-id", good["report_id"]), "ARCHIVE_CORRUPT")
                self.guarded_result(self.collect(bad), "ARCHIVE_CORRUPT")

    def test_archive_cannot_be_source_writer_and_bad_id_is_terminal_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = self.source_fixture(Path(tmp))
            with closing(fixture.writer.db):
                original = fixture.writer.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
                env = fixture.environment() | {prepared.ARCHIVE_ENV: str(fixture.writer_path)}
                self.guarded_result(self.collect(env), "ARCHIVE_MUST_BE_SEPARATE")
                self.assertEqual(fixture.writer.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone(),
                                 original)
                invalid = self.cmd(env, "reopen", "--report-id", "\x1b]0;NO-ECHO\x07")
                self.assertEqual(invalid.returncode, 2)
                self.assertEqual(invalid.stdout, b"")
                self.assertEqual(invalid.stderr, b"Invalid arguments. Use --help for usage.\n")

    def test_aliases_and_generation_directory_never_modify_source_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture = self.source_fixture(root)
            with closing(fixture.writer.db):
                env = fixture.environment()
                initial = fixture.root / fixture.initial["export"]
                fixture.advance_writer()
                current = fixture.publish("current")
                pure_active = fixture.root / current["export"]
                active = fixture.root / "mixed-active.sqlite"
                # Recreate a real published generation with an archive marker at row 1.
                # The proof is still valid, so marker-only archive checks were insufficient.
                with closing(sqlite3.connect(pure_active.as_uri() + "?mode=ro", uri=True)) as src, closing(Memory(active).db) as db:
                    mixed = Memory(db=db)
                    mixed.add(prepared.HEADER_ID, source.STAMP, prepared.HEADER_KIND, source.SCOPE,
                              "wrong archive marker", prepared.header_body(source.SCOPE))
                    for row in src.execute("SELECT id,seen_at,kind,origin,title,body FROM log ORDER BY n"):
                        mixed.add(*row)
                    self.assertTrue(mixed.verify())
                fixture.set_manifest({**current, "export": active.name, "export_sha256": hashlib.sha256(active.read_bytes()).hexdigest()})
                expected = self.actual_stdout(env)
                archive_inside = self.enrolled(fixture.root)
                nested = fixture.root / "archive-via-parent"
                nested.mkdir()
                indirect = self.enrolled(nested)
                parent_link = root / "parent-link"
                parent_link.symlink_to(nested, target_is_directory=True)
                original_objects = (fixture.writer_path, fixture.pointer, initial, pure_active, active, archive_inside, indirect)
                pre = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in original_objects}
                aliases = [fixture.pointer, fixture.writer_path, active, initial, archive_inside, parent_link / indirect.name]
                for i, named in enumerate((fixture.pointer, fixture.writer_path, active, initial)):
                    hard = root / f"hard-{i}.sqlite"
                    os.link(named, hard)
                    aliases.append(hard)
                    sym = root / f"symbolic-{i}.sqlite"
                    sym.symlink_to(named)
                    aliases.append(sym)
                for alias in aliases:
                    with self.subTest(alias=alias):
                        self.guarded_result(self.collect(env | {prepared.ARCHIVE_ENV: str(alias)}), "ARCHIVE_MUST_BE_SEPARATE")
                self.assertEqual({p: hashlib.sha256(p.read_bytes()).hexdigest() for p in original_objects}, pre)
                self.assertEqual(self.actual_stdout(env), expected)

    def test_archive_marker_does_not_make_mixed_source_rows_an_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture = self.source_fixture(root)
            with closing(fixture.writer.db):
                mixed = self.enrolled(root)
                with closing(Memory(mixed).db) as db:
                    memory = Memory(db=db)
                    memory.add("source-copy", source.STAMP, "memory-evidence-source-v1", source.SCOPE,
                               "not an archive record", source.OLD)
                    self.assertTrue(memory.verify())
                before = mixed.read_bytes()
                env = fixture.environment() | {prepared.ARCHIVE_ENV: str(mixed)}
                self.guarded_result(self.collect(env), "ARCHIVE_NOT_DEDICATED")
                self.guarded_result(self.cmd(env, "reopen", "--report-id", "briefing/"+"0"*64), "ARCHIVE_NOT_DEDICATED")
                self.assertEqual(mixed.read_bytes(), before)
                self.assertIn(source.OLD.encode(), self.actual_stdout(env))

    def test_same_bytes_replacement_after_real_briefing_blocks_mutation(self):
        for file_name in ("writer", "manifest", "export", "archive"):
            with self.subTest(file=file_name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                fixture = self.source_fixture(root)
                with closing(fixture.writer.db):
                    archive = self.enrolled(root)
                    env = fixture.environment() | {prepared.ARCHIVE_ENV: str(archive)}
                    exported = fixture.root / fixture.initial["export"]
                    expected = self.actual_stdout(env)
                    archive_before = archive.read_bytes()
                    pair_before = fixture.pointer.read_bytes(), exported.read_bytes()
                    chosen = {"writer": fixture.writer_path, "manifest": fixture.pointer,
                              "export": exported, "archive": archive}[file_name]
                    original = prepared.run_briefing

                    def brief_then_replace(*args):
                        actual = original(*args)
                        replacement = chosen.with_suffix(".next")
                        shutil.copyfile(chosen, replacement)
                        replacement.replace(chosen)
                        return actual

                    with patch.object(prepared, "run_briefing", side_effect=brief_then_replace):
                        with self.assertRaisesRegex(prepared.ArchiveError, "ARCHIVE_ENROLLMENT_CHANGED"):
                            prepared.capture(env, source.KEY, 12)
                    self.assertEqual(archive.read_bytes(), archive_before)
                    self.assertEqual((fixture.pointer.read_bytes(), exported.read_bytes()), pair_before)
                    self.assertEqual(self.actual_stdout(env), expected)


if __name__ == "__main__":
    unittest.main()
