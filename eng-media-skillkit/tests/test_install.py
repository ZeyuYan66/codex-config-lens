import importlib.util
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("skill_installer", ROOT / "install.py")
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.script = self.root / "install.py"
        shutil.copyfile(ROOT / "install.py", self.script)
        self.skills = self.root / "skills"
        self.dest = self.root / "target with spaces" / "skills"
        for name in ("render-demo", "robot-demo"):
            src = self.skills / name
            src.mkdir(parents=True)
            (src / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")
            (src / "references").mkdir()
            (src / "references" / "notes.txt").write_bytes(b"baseline\n")

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, str(self.script), "--dest", str(self.dest), *args],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_redirected_output_preserves_unicode_destination(self):
        dest = self.root / "实验 🎬" / "skills"
        command = [sys.executable, str(self.script), "install", "--dest", str(dest),
                   "--skill", "render-demo"]
        run = subprocess.run(command, capture_output=True,
                             env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(str(dest), run.stdout.decode("utf-8"))
        self.assertTrue((dest / "render-demo" / "SKILL.md").is_file())

    def test_install_status_update_and_uninstall(self):
        self.assertEqual(self.cli("list").splitlines(), ["render-demo", "robot-demo"])
        self.assertFalse(self.dest.exists())
        self.assertIn("robot-demo: missing", self.cli("status"))
        self.assertFalse(self.dest.exists())
        self.assertIn("robot-demo: installed", self.cli())
        self.assertIn("robot-demo: current", self.cli())
        doc = self.skills / "robot-demo" / "references" / "notes.txt"
        doc.write_bytes(b"updated\n")
        self.assertIn("update available", self.cli("status"))
        self.assertIn("run update", self.cli("install", code=1))
        self.assertIn("updated", self.cli("update"))
        self.assertEqual((self.dest / "robot-demo" / "references" / "notes.txt").read_bytes(), b"updated\n")
        self.assertIn("current", self.cli("status"))
        self.assertIn("removed", self.cli("uninstall", "--skill", "render-demo"))
        self.assertTrue((self.dest / "robot-demo").is_dir())
        shutil.rmtree(self.skills / "robot-demo")
        self.assertIn("removed from bundle", self.cli("status"))
        self.cli("uninstall")
        self.assertFalse((self.dest / "robot-demo").exists())
        self.assertFalse((self.dest / installer.TRANSACTION).exists())

    def test_existing_and_modified_content_survive(self):
        occupied = self.dest / "render-demo"
        occupied.mkdir(parents=True)
        (occupied / "SKILL.md").write_bytes(b"my existing skill\n")
        output = self.cli(code=1)
        self.assertIn("unmanaged", output)
        self.assertIn("robot-demo: installed", output)
        edited = self.dest / "robot-demo" / "user-notes"
        edited.write_bytes(b"personal")
        self.assertIn("modified", self.cli("status"))
        self.cli("update", code=1)
        self.cli("uninstall", code=1)
        self.assertEqual(edited.read_bytes(), b"personal")
        self.assertEqual((occupied / "SKILL.md").read_bytes(), b"my existing skill\n")

    def test_update_preserves_selected_subset_and_skips_empty_destination(self):
        report = self.cli("update")
        self.assertIn("No installed skills from this bundle", report)
        self.assertIn("--dest", report)
        self.assertIn("install", report)
        self.assertFalse(self.dest.exists())
        self.assertIn("not installed", self.cli("update", "--skill", "robot-demo", code=1))
        self.assertFalse(self.dest.exists())
        self.cli("install", "--skill", "robot-demo")
        (self.skills / "robot-demo" / "SKILL.md").write_bytes(b"v2\n")
        self.assertIn("robot-demo: updated", self.cli("update"))
        self.assertFalse((self.dest / "render-demo").exists())
        self.assertEqual((self.dest / "robot-demo" / "SKILL.md").read_bytes(), b"v2\n")

    @unittest.skipIf(os.name == "nt", "POSIX executable modes")
    def test_shell_script_is_executable_and_permission_edits_are_preserved(self):
        script = self.skills / "robot-demo" / "run.sh"
        script.write_bytes(b"#!/bin/sh\nprintf 'ready\\n'\n")
        script.chmod(0o644)
        self.cli("install", "--skill", "robot-demo")
        installed = self.dest / "robot-demo" / script.name
        self.assertEqual(stat.S_IMODE(installed.stat().st_mode), 0o744)
        self.assertEqual(stat.S_IMODE(script.stat().st_mode), 0o644)
        self.assertEqual(subprocess.check_output([str(installed)], text=True), "ready\n")
        self.assertIn("robot-demo: current", self.cli("update"))

        installed.chmod(0o644)
        self.assertIn("robot-demo: modified", self.cli("status"))
        self.assertIn("modified", self.cli("update", code=1))
        self.assertIn("modified", self.cli("uninstall", code=1))
        self.assertEqual(stat.S_IMODE(installed.stat().st_mode), 0o644)

    @unittest.skipIf(os.name == "nt", "POSIX executable modes")
    def test_legacy_receipt_upgrades_script_mode(self):
        source = self.skills / "robot-demo"
        script = source / "run.sh"
        script.write_bytes(b"#!/bin/sh\nexit 0\n")
        script.chmod(0o644)
        target = self.dest / "robot-demo"
        shutil.copytree(source, target)
        # v1.1.0 stored the exact extracted modes, including a 0644 shell script.
        installer.write_json(target / installer.RECEIPT,
                             dict(name="robot-demo", sha256=installer.digest_tree(target)))
        self.assertIn("robot-demo: update available", self.cli("status"))
        self.assertIn("robot-demo: updated", self.cli("update"))
        self.assertEqual(stat.S_IMODE((target / script.name).stat().st_mode), 0o744)
        self.assertIn("robot-demo: current", self.cli("status"))

    def test_list_does_not_depend_on_destination(self):
        self.dest.parent.mkdir()
        self.dest.write_bytes(b"existing file")
        self.assertEqual(self.cli("list").splitlines(), ["render-demo", "robot-demo"])
        self.assertEqual(self.dest.read_bytes(), b"existing file")

    def test_unknown_install_does_not_create_destination(self):
        self.assertIn("unknown skill", self.cli("install", "--skill", "absent", code=2))
        self.assertFalse(self.dest.exists())

    def test_source_bytecode_does_not_trigger_an_update_or_get_installed(self):
        self.cli("--skill", "robot-demo")
        refs = self.skills / "robot-demo" / "references"
        (refs / "__pycache__").mkdir()
        (refs / "__pycache__" / "helper.cpython-310.pyc").write_bytes(b"generated")
        (refs / "other.pyc").write_bytes(b"generated")
        (refs / ".DS_Store").write_bytes(b"generated")
        (refs / "node_modules").mkdir()
        self.assertIn("robot-demo: current", self.cli("status"))
        (refs / "notes.txt").write_bytes(b"revised")
        self.assertIn("robot-demo: updated", self.cli("update"))
        target = self.dest / "robot-demo" / "references"
        self.assertEqual([p.name for p in target.iterdir()], ["notes.txt"])
        # Preserve any extra files in the user's installation, even under a cache path.
        extra = target / "__pycache__" / "notes.txt"
        extra.parent.mkdir()
        extra.write_bytes(b"mine")
        self.assertIn("modified", self.cli("uninstall", code=1))
        self.assertEqual(extra.read_bytes(), b"mine")

    def test_nested_installer_cannot_remove_its_own_source(self):
        embedded = self.skills / "robot-demo" / "embedded-package"
        shutil.copytree(self.skills / "render-demo", embedded / "skills" / "render-demo")
        shutil.copyfile(self.script, embedded / "install.py")
        self.cli("install", "--skill", "robot-demo")
        outer_script = self.script
        self.script = self.dest / "robot-demo" / "embedded-package" / "install.py"
        self.assertIn("would modify the bundled source", self.cli("uninstall", code=1))
        self.assertTrue(self.script.is_file())
        self.script = outer_script
        self.assertIn("robot-demo: current", self.cli("status"))

    def test_damaged_receipt_and_invalid_name(self):
        self.cli("--skill", "render-demo")
        receipt = self.dest / "render-demo" / installer.RECEIPT
        receipt.write_text("{}", encoding="utf-8")
        self.assertIn("unrecognized", self.cli("uninstall", code=1))
        self.assertTrue(receipt.is_file())
        self.cli("update", "--skill", "../render-demo", code=2)
        self.cli("list", "--skill", "absent", code=2)

    def test_source_symlink_rejected(self):
        ref = self.skills / "render-demo" / "linked"
        try:
            ref.symlink_to(self.script)
        except OSError:
            if os.name != "nt":
                self.skipTest("symlinks unavailable to this runner")
            # Directory junctions require no developer-mode privileges.
            import _winapi
            try:
                _winapi.CreateJunction(str(self.skills / "robot-demo"), str(ref))
            except OSError:
                self.skipTest("runner disallows creating links and junctions")
        self.assertIn("unsupported link", self.cli(code=1))
        self.assertFalse((self.dest / "render-demo").exists())
        self.assertTrue((self.dest / "robot-demo" / "SKILL.md").is_file())

    def test_copy_failure_cleans_staging_and_preserves_existing_skill(self):
        self.cli("--skill", "robot-demo")
        target = self.dest / "robot-demo"
        _, before = installer.installed_state(target, "robot-demo")
        (self.skills / "robot-demo" / "SKILL.md").write_bytes(b"v2\n")
        after = installer.digest_tree(self.skills / "robot-demo")
        with mock.patch.object(installer, "SOURCE", self.skills), \
                mock.patch.object(shutil, "copytree", side_effect=OSError("copy failed")):
            with self.assertRaisesRegex(OSError, "copy failed"):
                installer.replace(self.dest, "robot-demo", before, after)
        self.assertFalse((self.dest / installer.TRANSACTION).exists())
        self.assertEqual(installer.installed_state(target, "robot-demo"), ("managed", before))

    def test_partial_plan_write_leaves_existing_skill_and_allows_retry(self):
        self.cli("install", "--skill", "robot-demo")
        target = self.dest / "robot-demo"
        _, before = installer.installed_state(target, "robot-demo")

        def fail_after_opening(path, values):
            path.write_bytes(b'{"format":')
            raise OSError("disk full")

        with mock.patch.object(installer, "write_json", side_effect=fail_after_opening):
            with self.assertRaisesRegex(OSError, "disk full"):
                installer.replace(self.dest, "robot-demo", before, None)
        self.assertFalse((self.dest / installer.TRANSACTION).exists())
        self.assertEqual(installer.installed_state(target, "robot-demo"), ("managed", before))
        self.assertIn("robot-demo: removed", self.cli("uninstall"))

    def test_retry_recovers_lone_partial_plan_but_preserves_unresolved_data(self):
        self.cli("install", "--skill", "robot-demo")
        txn = self.dest / installer.TRANSACTION
        for name in ("plan.tmp", "plan.json"):
            with self.subTest(name=name):
                txn.mkdir()
                (txn / name).write_bytes(b'{"format":')
                self.assertIn("robot-demo: current", self.cli("update"))
                self.assertFalse(txn.exists())

        txn.mkdir()
        (txn / "plan.json").write_bytes(b'{"format":')
        old = txn / "old"
        old.mkdir()
        (old / "my-notes").write_bytes(b"preserve")
        self.cli("update", code=1)
        self.assertEqual((old / "my-notes").read_bytes(), b"preserve")
        self.assertTrue((self.dest / "robot-demo" / "SKILL.md").is_file())

    def test_transient_windows_rename_error_is_retried(self):
        self.dest.mkdir(parents=True)
        target = self.dest / "robot-demo"
        available = installer.digest_tree(self.skills / "robot-demo")
        original = Path.rename
        rename_attempts = []

        def temporarily_locked(source, destination):
            if destination == target:
                rename_attempts.append(destination)
                if len(rename_attempts) == 1:
                    error = PermissionError("transient Windows rename failure")
                    error.winerror = 5
                    raise error
            return original(source, destination)

        with mock.patch.object(installer, "SOURCE", self.skills), \
                mock.patch.object(Path, "rename", autospec=True, side_effect=temporarily_locked):
            installer.replace(self.dest, "robot-demo", None, available)
        self.assertEqual(rename_attempts, [target, target])
        self.assertEqual(installer.installed_state(target, "robot-demo"), ("managed", available))
        self.assertFalse((self.dest / installer.TRANSACTION).exists())

    def test_windows_rename_error_with_occupied_destination_is_not_retried(self):
        self.dest.mkdir(parents=True)
        target = self.dest / "robot-demo"
        available = installer.digest_tree(self.skills / "robot-demo")

        def occupied(source, destination):
            destination.mkdir()
            (destination / "SKILL.md").write_bytes(b"external content\n")
            error = PermissionError("destination occupied")
            error.winerror = 5
            raise error

        with mock.patch.object(installer, "SOURCE", self.skills), \
                mock.patch.object(Path, "rename", autospec=True, side_effect=occupied) as rename:
            with self.assertRaisesRegex(PermissionError, "destination occupied"):
                installer.replace(self.dest, "robot-demo", None, available)
        self.assertEqual(rename.call_count, 1)
        self.assertEqual((target / "SKILL.md").read_bytes(), b"external content\n")
        self.assertFalse((self.dest / installer.TRANSACTION).exists())

    def test_update_recovery(self):
        self.cli("--skill", "robot-demo")
        skill = self.dest / "robot-demo"
        _, before = installer.installed_state(skill, "robot-demo")
        (self.skills / "robot-demo" / "SKILL.md").write_bytes(b"v2\n")
        after = installer.digest_tree(self.skills / "robot-demo")
        txn = self.dest / installer.TRANSACTION
        txn.mkdir()
        installer.write_json(txn / "plan.json", dict(name="robot-demo", before=before, after=after))
        skill.rename(txn / "old")
        (txn / "new").mkdir()
        self.assertIn("interrupted", self.cli("status", code=1))
        self.assertIn("updated", self.cli("update", "--skill", "robot-demo"))
        self.assertEqual((skill / "SKILL.md").read_bytes(), b"v2\n")
        self.assertFalse(txn.exists())

    def test_competing_install_cannot_acquire_lock(self):
        with installer.locked(self.dest):
            self.assertIn("cannot lock", self.cli(code=1))
        self.cli()

    def test_default_destination(self):
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(self.root / "codex")}):
            self.assertEqual(installer.default_dest(), self.root / "codex" / "skills")
        with mock.patch.dict(os.environ):
            os.environ.pop("CODEX_HOME", None)
            with mock.patch.object(Path, "home", return_value=self.root):
                self.assertEqual(installer.default_dest(), self.root / ".agents" / "skills")


class ShippedBundleTests(unittest.TestCase):
    def test_search_matches_bilingual_descriptions_and_keeps_list_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "技能"
            def search(*args, code=0):
                command = [sys.executable, str(ROOT / "install.py"), "--dest", str(dest), *args]
                result = subprocess.run(command, capture_output=True, encoding="utf-8",
                                        env={**os.environ, "PYTHONIOENCODING": "cp1252"})
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertFalse(dest.exists())
                return result.stdout

            captions = search("list", "--search", "字幕")
            self.assertIn("lab-demo-edit", captions)
            self.assertIn("capcut-edit", captions)
            self.assertNotIn("cadquery-llm", captions)
            self.assertIn("academic-plotting", search("list", "--search", "CHART"))
            self.assertIn("cadquery-llm", search("list", "--search", "参数化"))
            models = search("list", "--search", "CAD")
            self.assertIn("cadquery-llm", models)
            self.assertNotIn("academic-plotting", models)
            self.assertIn("engineering-media-studio", search("list", "--search", "课程设计"))
            self.assertNotIn("capcut-edit", search("list", "--search", "字幕", "--skill", "lab-demo-edit"))
            self.assertIn("No matches", search("list", "--search", "nosuchskill"))
            search("list", "--search", "  ", code=2)
            search("--search", "cad", code=2)
            search("uninstall", "--search", "cad", code=2)

    def test_all_shipped_skills_roundtrip_offline(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "skills"
            for args in (["list"], ["install"], ["update"], ["status"], ["uninstall"]):
                command = [sys.executable, str(ROOT / "install.py"), *args, "--dest", str(dest)]
                result = subprocess.run(command, capture_output=True, encoding="utf-8")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                if args == ["status"]:
                    for name in installer.bundle_names():
                        self.assertIn(f"{name}: current", result.stdout)
            self.assertFalse(any(p.is_dir() for p in dest.iterdir()))


if __name__ == "__main__":
    unittest.main()
