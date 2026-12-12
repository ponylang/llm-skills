"""Exercise the installer CLI against a checkout and home in a temporary directory."""

import errno
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = {"claude": ".claude/skills", "codex": ".agents/skills",
          "antigravity": ".agents/skills"}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def link(path, target, directory=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(target, target_is_directory=directory)


def snapshot(root):
    entries = {}
    for parent, directories, files in os.walk(root):
        for name in directories + files:
            path = Path(parent) / name
            if path.is_symlink():
                entry = ("link", os.readlink(path))
            elif path.is_dir():
                entry = ("directory",)
            else:
                entry = ("file", path.read_bytes(), stat.S_IMODE(path.stat().st_mode))
            entries[path.relative_to(root).as_posix()] = entry
    return entries


class InstallerTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        for name in ("install.py", "install_state.py"):
            shutil.copy2(ROOT / name, self.repo / name)
        write(self.repo / "one/SKILL.md", b"one")
        write(self.repo / "one/assets/sample.bin", bytes(range(256)))
        write(self.repo / "two/SKILL.md", b"two")
        write(self.repo / "two/tool.py", b"#!/usr/bin/env python3\n")
        (self.repo / "two/tool.py").chmod(0o755)
        self.git("init", "--quiet")
        self.git("add", "--", "one", "two")

    def run_command(self, args):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                   PYTHONUTF8="1", COLUMNS="1000")
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        return subprocess.run(args, cwd=self.repo, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, encoding="utf-8", errors="surrogateescape",
                              timeout=30)

    def git(self, *args):
        result = self.run_command(["git", "-c", "core.autocrlf=false", *args])
        self.assertEqual(result.returncode, 0, result.stdout)

    def cli(self, *args, success=True):
        result = self.run_command([sys.executable, self.repo / "install.py", *args])
        if success:
            self.assertEqual(result.returncode, 0, result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result.stdout

    def fresh_home(self, name):
        self.home = self.root / name
        self.home.mkdir()

    def preview_then_run(self, *args):
        before = snapshot(self.home)
        preview = self.cli(*args, "--dry-run")
        self.assertEqual(snapshot(self.home), before)
        actual = self.cli(*args)
        self.assertCountEqual([line for line in preview.splitlines() if line.startswith("  ")],
                              [line for line in actual.splitlines() if line.startswith("  ")])
        return preview

    def test_harness_selection(self):
        cases = (((), (), ()),
                 ((".claude",), (), ("claude",)),
                 ((".codex",), (), ("codex",)),
                 ((".agents",), (), ("codex",)),
                 ((".gemini/antigravity-cli",), (), ("antigravity",)),
                 ((".gemini",), (), ()),
                 ((".claude", ".codex"), (), ("claude", "codex")),
                 ((".codex",), ("--claude",), ("claude",)),
                 ((".claude",), ("--codex",), ("codex",)),
                 ((".claude",), ("--antigravity",), ("antigravity",)),
                 ((), ("--claude", "--codex"), ("claude", "codex")))
        for index, (markers, flags, selected) in enumerate(cases):
            with self.subTest(markers=markers, flags=flags):
                self.fresh_home(f"selection-{index}")
                for marker in markers:
                    (self.home / marker).mkdir(parents=True)
                before = snapshot(self.home)
                self.cli(*flags)
                if not selected:
                    self.assertEqual(snapshot(self.home), before)
                expected = {SKILLS[name] for name in selected}
                for destination in set(SKILLS.values()):
                    manifest = self.home / destination / "one/SKILL.md"
                    self.assertEqual(manifest.is_file(), destination in expected)
                self.assertFalse(os.path.lexists(self.home / ".codex/skills"))
                self.assertFalse(os.path.lexists(self.home / ".gemini/antigravity-cli/skills"))

        self.fresh_home("file-markers")
        for marker in (".claude", ".codex", ".agents", ".gemini/antigravity-cli"):
            write(self.home / marker, b"regular file")
        before = snapshot(self.home)
        self.assertIn("Pass --claude, --codex, or --antigravity to select one.", self.cli())
        self.cli("--claude", "--unknown-option", success=False)
        usage = self.cli("--help")
        self.assertIn("--uninstall", usage)
        self.assertIn("shared by Codex and Antigravity", usage)
        self.assertIn("select Claude Code (~/.claude/skills)\n", usage)
        self.assertIn("Antigravity if ~/.gemini/antigravity-cli is a directory", usage)
        self.assertEqual(snapshot(self.home), before)

    def test_detected_codex_and_antigravity_share_one_pass(self):
        for marker in (".agents", ".gemini/antigravity-cli"):
            (self.home / marker).mkdir(parents=True)
        root = self.home / SKILLS["codex"]
        preview = self.preview_then_run()
        self.assertEqual(preview.count(f"Codex and Antigravity ({root}):"), 1)
        self.assertEqual((root / "one/SKILL.md").read_bytes(), b"one")

    def test_blocked_shared_skills_directory_is_reported_once(self):
        redirected = self.home / SKILLS["codex"]
        link(redirected, self.repo, True)
        before = snapshot(self.repo)
        preview = self.preview_then_run("--codex", "--antigravity")
        self.assertEqual(preview.count(
            f"Codex and Antigravity: skip (blocked skills directory): {redirected}"), 1)
        self.assertEqual(snapshot(self.repo), before)

    def test_codex_and_antigravity_share_one_set_of_copies(self):
        root = self.home / SKILLS["codex"]
        heading = f"Codex and Antigravity ({root}):"
        installed = root / "one/SKILL.md"
        preview = self.preview_then_run("--codex", "--antigravity")
        self.assertEqual(preview.count(heading), 1)
        self.assertEqual(preview.count(f"-> {installed}"), 1)
        self.assertEqual(installed.read_bytes(), b"one")
        # Existing install records use scope "codex" for ~/.agents/skills.
        state = sqlite3.connect(self.home / ".pony-llm-skills-install.sqlite3")
        try:
            scopes = {scope for (scope,) in state.execute("SELECT DISTINCT scope FROM owned")}
        finally:
            state.close()
        self.assertEqual(scopes, {"codex"})
        write(self.repo / "one/SKILL.md", b"one updated")
        preview = self.preview_then_run("--antigravity")
        self.assertEqual(preview.count(heading), 1)
        self.assertIn(f"copy: {self.repo / 'one/SKILL.md'} -> {installed}", preview)
        self.assertEqual(installed.read_bytes(), b"one updated")
        preview = self.preview_then_run("--uninstall", "--codex", "--antigravity")
        self.assertEqual(preview.count(heading), 1)
        self.assertEqual(preview.count(f"remove: {installed}"), 1)
        self.assertFalse(os.path.lexists(root / "one"))
        self.cli("--codex")
        preview = self.preview_then_run("--uninstall", "--antigravity")
        self.assertIn(heading, preview)
        self.assertIn(f"remove: {installed}", preview)
        self.assertFalse(os.path.lexists(root / "one"))

    def test_only_tracked_working_tree_files_in_top_level_skills_are_copied(self):
        write(self.repo / "one/SKILL.md", b"unstaged edit")
        write(self.repo / "one/local.txt", b"private")
        write(self.repo / "scratch/SKILL.md", b"untracked marker")
        write(self.repo / "scratch/data", b"tracked")
        write(self.repo / "examples/demo/SKILL.md", b"nested marker")
        self.git("add", "--", "scratch/data", "examples")
        self.cli("--claude", "--codex")
        for destination in set(SKILLS.values()):
            root = self.home / destination
            entries = snapshot(root)
            files = {path for path, entry in entries.items() if entry[0] == "file"}
            self.assertEqual(files, {"one/SKILL.md", "one/assets/sample.bin",
                                     "two/SKILL.md", "two/tool.py"})
            self.assertFalse(any(entry[0] == "link" for entry in entries.values()))
            for rel in files:
                self.assertEqual((root / rel).read_bytes(), (self.repo / rel).read_bytes(), rel)
            if os.name != "nt":
                self.assertEqual((root / "two/tool.py").stat().st_mode & 0o111, 0o111)
        claude = self.home / SKILLS["claude"] / "one/SKILL.md"
        codex = self.home / SKILLS["codex"] / "one/SKILL.md"
        claude.write_bytes(b"local edit")
        self.assertEqual((self.repo / "one/SKILL.md").read_bytes(), b"unstaged edit")
        self.assertEqual(codex.read_bytes(), b"unstaged edit")
        write(self.repo / "one/SKILL.md", b"source update")
        if os.name != "nt":
            (self.repo / "two/tool.py").chmod(0o640)
        self.assertEqual(codex.read_bytes(), b"unstaged edit")
        self.cli("--claude")
        self.assertEqual(claude.read_bytes(), b"source update")
        if os.name != "nt":
            script = self.home / SKILLS["claude"] / "two/tool.py"
            self.assertEqual(stat.S_IMODE(script.stat().st_mode), 0o640)
        self.assertEqual(codex.read_bytes(), b"unstaged edit")

    def test_refresh_detaches_an_installed_file_hard_linked_to_the_clone(self):
        self.cli("--claude")
        source = self.repo / "one/SKILL.md"
        installed = self.home / SKILLS["claude"] / "one/SKILL.md"
        installed.unlink()
        os.link(source, installed)
        self.preview_then_run("--claude")
        self.assertEqual(installed.read_bytes(), b"one")
        installed.write_bytes(b"local edit")
        self.assertEqual(source.read_bytes(), b"one")

    @unittest.skipUnless(os.name == "posix", "POSIX byte filenames")
    def test_tracked_filename_with_non_utf8_bytes(self):
        rel = Path("one") / os.fsdecode(b"asset-\xff")
        source = self.repo / rel
        try:
            source.write_bytes(b"original")
        except OSError as error:
            if error.errno in (errno.EILSEQ, errno.EINVAL):
                self.skipTest(f"test filesystem rejects non-UTF-8 filenames: {error}")
            raise
        self.git("add", "--", rel)
        installed = self.home / SKILLS["codex"] / rel
        self.assertIn(str(installed), self.preview_then_run("--codex"))
        self.assertEqual(installed.read_bytes(), b"original")
        source.write_bytes(b"updated")
        self.preview_then_run("--codex")
        self.assertEqual(installed.read_bytes(), b"updated")
        self.preview_then_run("--codex", "--uninstall")
        self.assertFalse(os.path.lexists(installed))

    def test_first_preview_leaves_the_checkout_and_home_unchanged(self):
        before = snapshot(self.repo)
        preview = self.cli("--codex", "--dry-run")
        self.assertIn(str(self.home / SKILLS["codex"] / "one/SKILL.md"), preview)
        self.assertEqual(snapshot(self.repo), before)
        self.assertEqual(snapshot(self.home), {})

    def test_case_only_rename_of_a_tracked_asset(self):
        self.cli("--codex")
        directory = self.home / SKILLS["codex"] / "one/assets"
        self.assertEqual([path.name for path in directory.iterdir()], ["sample.bin"])
        old = Path("one/assets/sample.bin")
        intermediate = old.with_name("temporary.bin")
        renamed = old.with_name("SAMPLE.bin")
        self.git("mv", "--", old, intermediate)
        self.git("mv", "--", intermediate, renamed)
        self.preview_then_run("--codex")
        self.assertEqual([path.name for path in directory.iterdir()], ["SAMPLE.bin"])
        self.assertEqual((directory / renamed.name).read_bytes(), bytes(range(256)))
        self.cli("--codex", "--uninstall")
        self.assertFalse(os.path.lexists(directory))

    def test_tracked_asset_changes_between_file_and_directory(self):
        rel = Path("one/assets/sample.bin")
        source = self.repo / rel
        installed = self.home / SKILLS["codex"] / rel
        self.preview_then_run("--codex")
        self.assertEqual(installed.read_bytes(), bytes(range(256)))
        source.unlink()
        write(source / "child", b"nested content")
        self.git("add", "-A", "--", rel)
        self.preview_then_run("--codex")
        self.assertEqual((installed / "child").read_bytes(), b"nested content")
        (source / "child").unlink()
        source.rmdir()
        write(source, b"regular file again")
        self.git("add", "-A", "--", rel)
        self.preview_then_run("--codex")
        self.assertEqual(installed.read_bytes(), b"regular file again")
        self.preview_then_run("--codex", "--uninstall")
        self.assertFalse(os.path.lexists(installed))

    def test_simultaneous_case_variants_of_tracked_assets(self):
        self.check_case_variants("Guide", "guide")

    def test_unicode_case_variants_of_tracked_assets(self):
        self.check_case_variants("STRASSE", "straße")

    def check_case_variants(self, first, second):
        source = self.repo / "one/guides"
        write(source / first, b"first")
        if (source / second).exists():
            self.skipTest(f"checkout cannot store separate {first} and {second} files")
        write(source / second, b"second")
        self.git("-c", "core.ignorecase=false", "add", "--", "one/guides")
        installed = self.home / SKILLS["codex"] / "one/guides"
        (self.home / first).touch()
        aliases = (self.home / second).exists()
        (self.home / first).unlink()

        before = snapshot(self.home)
        preview = self.cli("--codex", "--dry-run")
        self.assertEqual(snapshot(self.home), before)
        for name in (first, second):
            self.assertIn(f"copy if available: {source / name} -> {installed / name}", preview)
        self.assertTrue(any("if your filesystem" in line and first in line and second in line
                            for line in preview.splitlines()), preview)

        actual = self.cli("--codex")
        expected = {first} if aliases else {first, second}
        self.assertEqual({path.name for path in installed.iterdir()}, expected)
        self.assertEqual((installed / first).read_bytes(), b"first")
        if aliases:
            self.assertIn(f"skip (existing path): {installed / second}", actual)
        else:
            self.assertEqual((installed / second).read_bytes(), b"second")

        write(source / first, b"UPPER")
        write(source / second, b"LOWER")
        preview = self.preview_then_run("--codex")
        self.assertNotIn("if your filesystem", preview)
        self.assertEqual((installed / first).read_bytes(), b"UPPER")
        if aliases:
            self.assertIn(f"skip (existing path): {installed / second}", preview)
        else:
            self.assertEqual((installed / second).read_bytes(), b"LOWER")
            write(source / second, b"FINAL")
            timestamp = int((source / first).stat().st_mtime)
            for directory in (source, installed):
                for name in (first, second):
                    os.utime(directory / name, (timestamp, timestamp))
            self.preview_then_run("--codex")
            self.assertEqual((installed / first).read_bytes(), b"UPPER")
            self.assertEqual((installed / second).read_bytes(), b"FINAL")
        self.preview_then_run("--codex", "--uninstall")
        self.assertFalse(os.path.lexists(installed))

    def test_owned_files_and_directories_are_scoped_to_the_selected_harness(self):
        root = self.home / SKILLS["codex"]
        peer = self.home / SKILLS["claude"]
        collision = root / "one/SKILL.md"
        private = root / "one/private"
        preexisting = root / "one/assets"
        unrelated_state = self.home / ".agent-config-install.sqlite3"
        write(collision, b"one")
        write(private, b"personal")
        preexisting.mkdir()
        write(unrelated_state, b"separate installer state")
        preview = self.preview_then_run("--claude", "--codex")
        self.assertIn(str(root / "one/assets/sample.bin"), preview)
        self.assertEqual((root / "one/assets/sample.bin").read_bytes(), bytes(range(256)))
        write(self.repo / "one/SKILL.md", b"source changed")
        write(self.repo / "two/SKILL.md", b"two updated")
        self.git("rm", "-f", "--", "one/assets/sample.bin")
        preview = self.preview_then_run("--codex")
        self.assertIn(str(root / "one/assets/sample.bin"), preview)
        self.assertIn(str(root / "two/SKILL.md"), preview)
        self.assertFalse(os.path.lexists(root / "one/assets/sample.bin"))
        self.assertEqual(collision.read_bytes(), b"one")
        self.assertEqual(private.read_bytes(), b"personal")
        self.assertEqual((root / "two/SKILL.md").read_bytes(), b"two updated")
        self.assertEqual((peer / "two/SKILL.md").read_bytes(), b"two")
        self.assertEqual((peer / "one/assets/sample.bin").read_bytes(), bytes(range(256)))
        preview = self.preview_then_run("--uninstall", "--codex")
        self.assertIn(str(root / "two/SKILL.md"), preview)
        self.assertFalse(os.path.lexists(root / "two"))
        self.assertEqual(list(preexisting.iterdir()), [])
        self.assertEqual(collision.read_bytes(), b"one")
        self.assertEqual(private.read_bytes(), b"personal")
        self.assertEqual((peer / "two/SKILL.md").read_bytes(), b"two")
        self.assertEqual(unrelated_state.read_bytes(), b"separate installer state")

    def test_only_same_name_legacy_links_into_this_checkout_are_removed(self):
        other_checkout = self.root / "other"
        write(other_checkout / "two/SKILL.md", b"foreign")
        personal = self.repo / "retired-with-notes/personal.txt"
        write(personal, b"keep")
        intermediate = self.root / "intermediate"
        link(intermediate, self.repo / "chain", True)
        checkout_alias = self.root / "checkout-alias"
        link(checkout_alias, self.repo, True)
        write(self.repo / "indirect/SKILL.md", b"indirect")
        self.git("add", "--", "indirect")
        for uninstall in (False, True):
            with self.subTest(uninstall=uninstall):
                self.fresh_home(f"legacy-{uninstall}")
                root = self.home / SKILLS["claude"]
                link(root / "one", self.repo / "one", True)
                link(root / "retired", self.repo / "retired", True)
                link(root / "retired-with-notes", personal.parent, True)
                unrelated = {"alias": self.repo / "one", "chain": intermediate,
                             "indirect": checkout_alias / "indirect",
                             "two": other_checkout / "two",
                             "missing": other_checkout / "missing", "old": self.repo / "removed"}
                for name, target in unrelated.items():
                    link(root / name, target, True)
                original = {name: os.readlink(root / name) for name in unrelated}
                flags = ("--uninstall", "--claude") if uninstall else ("--claude",)
                preview = self.preview_then_run(*flags)
                self.assertIn(str(root / "one"), preview)
                self.assertIn(str(root / "retired"), preview)
                self.assertFalse(os.path.lexists(root / "retired"))
                self.assertFalse(os.path.lexists(root / "retired-with-notes"))
                self.assertEqual(personal.read_bytes(), b"keep")
                if uninstall:
                    self.assertFalse(os.path.lexists(root / "one"))
                else:
                    self.assertFalse((root / "one").is_symlink())
                    self.assertEqual((root / "one/SKILL.md").read_bytes(), b"one")
                self.assertEqual((self.repo / "one/SKILL.md").read_bytes(), b"one")
                for name, target in original.items():
                    self.assertEqual(os.readlink(root / name), target)
                self.assertEqual((other_checkout / "two/SKILL.md").read_bytes(), b"foreign")

    def test_redirects_preserve_external_files(self):
        rel = Path("one/assets/sample.bin")
        cases = [("link", path) for path in (Path("."), rel.parent, rel)]
        if os.name == "nt":
            cases.append(("junction", rel.parent))
        for kind, redirected in cases:
            for action in ("refresh", "stale", "uninstall"):
                with self.subTest(kind=kind, redirected=redirected, action=action):
                    case = f"{kind}-{redirected.name}-{action}"
                    self.fresh_home(f"redirect-{case}")
                    write(self.repo / rel, b"initial")
                    self.git("add", "--", rel)
                    self.cli("--codex")
                    root = self.home / SKILLS["codex"]
                    dest = root / redirected
                    external = self.root / f"outside-{case}"
                    external.mkdir()
                    relocated = external / "relocated"
                    dest.rename(relocated)
                    if kind == "junction":
                        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J",
                                        str(dest.relative_to(self.root)),
                                        str(relocated.relative_to(self.root))],
                                       cwd=self.root, check=True, capture_output=True, timeout=30)
                        self.assertEqual(dest.lstat().st_reparse_tag,
                                         stat.IO_REPARSE_TAG_MOUNT_POINT)
                    else:
                        link(dest, relocated, relocated.is_dir())
                    original = os.readlink(dest)
                    write(root / rel, b"personal edit")
                    before = snapshot(external)
                    if action == "stale":
                        self.git("rm", "-f", "--", rel)
                    else:
                        write(self.repo / rel, b"new source")
                    flags = ("--uninstall", "--codex") if action == "uninstall" else ("--codex",)
                    self.cli(*flags)
                    self.assertEqual(os.readlink(dest), original)
                    self.assertEqual(snapshot(external), before)

    def test_redirected_skills_directory_skips_only_its_harness(self):
        redirected = self.home / SKILLS["claude"]
        link(redirected, self.repo, True)
        original = os.readlink(redirected)
        before = snapshot(self.repo)
        preview = self.preview_then_run("--claude", "--codex")
        self.assertIn(f"skip (blocked skills directory): {redirected}", preview)
        self.assertEqual(os.readlink(redirected), original)
        self.assertEqual(snapshot(self.repo), before)
        installed = self.home / SKILLS["codex"] / "one/SKILL.md"
        self.assertEqual(installed.read_bytes(), b"one")

    def test_overlap_is_rejected_before_writing(self):
        for layout in ("checkout-in-destination", "destination-in-checkout"):
            with self.subTest(layout=layout):
                if layout == "checkout-in-destination":
                    root = self.home / SKILLS["codex"]
                    root.mkdir(parents=True)
                    relocated = root / "checkout"
                    self.repo.rename(relocated)
                    self.repo = relocated
                else:
                    relocated = self.root / "repo"
                    self.repo.rename(relocated)
                    self.repo = relocated
                    self.home = self.repo / "home"
                    self.home.mkdir()
                before = snapshot(self.home)
                self.cli("--codex", success=False)
                self.assertEqual(snapshot(self.home), before)

    def test_redirect_in_tracked_source_fails_before_install(self):
        path = self.repo / "one/assets/linked"
        target = self.root / "foreign"
        write(target, b"outside checkout")
        link(path, target)
        self.git("add", "--", path.relative_to(self.repo))
        before = snapshot(self.home)
        self.cli("--codex", success=False)
        self.assertEqual(snapshot(self.home), before)

    def test_overlap_with_different_directory_spelling(self):
        alternate = self.home / ".AGENTS/SKILLS"
        alternate.mkdir(parents=True)
        relocated = alternate / "checkout"
        self.repo.rename(relocated)
        self.repo = relocated
        destination = self.home / SKILLS["codex"]
        if destination.is_dir() and destination.samefile(alternate):
            before = snapshot(self.home)
            self.cli("--codex", success=False)
            self.assertEqual(snapshot(self.home), before)
        else:
            self.cli("--codex")
            self.assertEqual((destination / "one/SKILL.md").read_bytes(), b"one")

    def interrupt(self, operation, phase, watched, *args):
        intercept = """
import os
import runpy
import sys
from pathlib import Path

name, phase, watched, *flags = sys.argv[1:]
owner = os if name == "link" else Path
original = getattr(owner, name)

def interrupt(source, destination, *args, **kwargs):
    path = Path(destination if name == "link" else source)
    if path == Path(watched) and phase == "before":
        os._exit(73)
    if path == Path(watched) and phase == "add-child":
        (path / "private").write_bytes(b"local")
    result = original(source, destination, *args, **kwargs)
    if path == Path(watched):
        os._exit(73)
    return result

setattr(owner, name, interrupt)
sys.argv = ["install.py", *flags]
runpy.run_path("install.py", run_name="__main__")
"""
        result = self.run_command([sys.executable, "-c", intercept, operation, phase,
                                   watched, *args])
        self.assertEqual(result.returncode, 73, result.stdout)

    def test_retry_after_interrupted_first_publication(self):
        for phase in ("before", "after"):
            for replace in (False, True):
                with self.subTest(phase=phase, replace=replace):
                    self.fresh_home(f"interrupted-{phase}-{replace}")
                    root = self.home / SKILLS["codex"]
                    watched = root / "one/SKILL.md"
                    write(self.repo / "one/SKILL.md", b"one")
                    self.interrupt("link", phase, watched, "--codex")
                    if phase == "after":
                        self.assertEqual(watched.read_bytes(), b"one")
                        if replace:
                            watched.unlink()
                    else:
                        self.assertFalse(os.path.lexists(watched))
                    if replace:
                        write(watched, b"one")
                    expected = b"one" if phase == "after" and not replace else b"updated"
                    write(self.repo / "one/SKILL.md", expected)
                    preview = self.preview_then_run("--codex")
                    self.assertIn(str(watched), preview)
                    self.assertEqual(watched.read_bytes(), b"one" if replace else expected)
                    self.assertEqual((root / "two/SKILL.md").read_bytes(), b"two")
                    self.cli("--codex", "--uninstall")
                    if replace:
                        self.assertEqual(watched.read_bytes(), b"one")
                        self.assertEqual(list(watched.parent.iterdir()), [watched])
                    else:
                        self.assertFalse(os.path.lexists(watched.parent))

    def test_retry_after_interrupted_removal(self):
        rel = Path("one/assets/sample.bin")
        for action in ("uninstall", "stale"):
            for phase in ("before", "after"):
                with self.subTest(action=action, phase=phase):
                    self.fresh_home(f"remove-{action}-{phase}")
                    write(self.repo / rel, b"installed")
                    self.git("add", "--", rel)
                    self.cli("--codex")
                    watched = self.home / SKILLS["codex"] / rel
                    private = watched.with_name("private")
                    write(private, b"local")
                    flags = ("--codex", "--uninstall") if action == "uninstall" else ("--codex",)
                    if action == "stale":
                        self.git("rm", "-f", "--", rel)
                    self.interrupt("rename", phase, watched, *flags)
                    if phase == "before":
                        self.assertEqual(watched.read_bytes(), b"installed")
                    else:
                        self.assertFalse(os.path.lexists(watched))
                        write(watched, b"replacement")
                    self.preview_then_run(*flags)
                    expected = {"private"} if phase == "before" else {"sample.bin", "private"}
                    self.assertEqual({p.name for p in watched.parent.iterdir()}, expected)
                    self.cli("--codex", "--uninstall")
                    self.assertEqual(private.read_bytes(), b"local")
                    if phase == "after":
                        self.assertEqual(watched.read_bytes(), b"replacement")

    def test_recover_local_file_added_during_directory_removal(self):
        self.cli("--codex")
        directory = self.home / SKILLS["codex"] / "one/assets"
        self.interrupt("rename", "add-child", directory, "--codex", "--uninstall")
        self.assertFalse(os.path.lexists(directory))
        self.preview_then_run("--codex", "--uninstall")
        self.assertEqual((directory / "private").read_bytes(), b"local")
        self.assertEqual({p.name for p in directory.parent.iterdir()}, {"assets"})
