#!/usr/bin/env python3
"""Install copies of the Pony LLM skills into your coding harness."""

import argparse
import os
import sqlite3
import subprocess
import sys
from pathlib import Path, PurePosixPath

# A preview must leave a fresh checkout untouched, including its bytecode cache.
sys.dont_write_bytecode = True
import install_state  # pylint: disable=wrong-import-position

HARNESSES = {
    "claude": ("Claude Code", (".claude",), Path(".claude/skills")),
    "codex": ("Codex", (".codex", ".agents"), Path(".agents/skills")),
}


def arguments():
    """Parse the installer's command line."""
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog="Without harness flags, select Claude Code if ~/.claude is a directory "
               "and Codex if ~/.codex or ~/.agents is a directory.",
    )
    for name, (label, _, _) in HARNESSES.items():
        parser.add_argument(f"--{name}", action="store_true", help=f"select {label}")
    parser.add_argument("--dry-run", action="store_true", help="preview changes")
    parser.add_argument("--uninstall", action="store_true", help="remove installed skills")
    return parser.parse_args()


def selected_harnesses(args, home):
    """Use explicit targets when supplied, otherwise detect installed harnesses."""
    forced = [name for name in HARNESSES if getattr(args, name)]
    return forced or [name for name, (_, markers, _) in HARNESSES.items()
                      if any((home / marker).is_dir() for marker in markers)]


def skill_files(repo):
    """Map each tracked skill path to its entry type, file or directory."""
    output = subprocess.check_output(["git", "-C", repo, "ls-files", "-z", "--", "."])
    paths = [PurePosixPath(os.fsdecode(name)) for name in output.split(b"\0") if name]
    skills = {p.parts[0] for p in paths if len(p.parts) == 2 and p.name == "SKILL.md"
              and (repo / p).is_file()}
    desired = {}
    for path in paths:
        if len(path.parts) < 2 or path.parts[0] not in skills:
            continue
        source = repo / path
        for component in (path, *path.parents):
            if install_state.kind(repo / component) in ("link", "redirect"):
                raise ValueError(f"Unexpected redirect in skill source: {repo / component}")
        if install_state.kind(source) == "file":
            for parent in reversed(list(path.parents)[:-1]):
                desired[parent] = "dir"
            desired[path] = "file"
    return desired


def migrate_links(repo, root, view):
    """Remove same-name directory links directly into this checkout, including broken links."""
    if view.kind(root) != "dir":
        return
    for name in view.children(root):
        dest = root / name
        if view.kind(dest) != "link":
            continue
        target = Path(os.readlink(dest))
        if not target.is_absolute() or target.name != name:
            continue
        parent = target.parent
        if str(parent) != os.path.realpath(parent) or not parent.is_dir():
            continue
        if parent.samefile(repo) and (not target.exists() or target.is_dir()):
            print(f"  remove legacy link: {dest}")
            view.remove(dest)


def remove_obsolete(ownership, desired):
    """Remove retired files and empty directories created by the installer."""
    view = ownership.view
    for path, old in sorted(ownership.entries().items(), key=lambda pair: -len(pair[0].parts)):
        dest = ownership.root / path
        actual = None if view.blocked(dest) else view.kind(dest)
        if actual != old:
            ownership.forget(path)
        elif desired.get(path) != old:
            if old == "dir" and view.children(dest):
                ownership.forget(path)
            else:
                print(f"  remove: {dest}")
                ownership.retire(path, old)


def install_files(repo, ownership, desired):
    """Refresh owned paths and skip files already present at unowned paths."""
    view = ownership.view
    owned = ownership.entries()
    for path, wanted in desired.items():
        dest = ownership.root / path
        blocker = view.blocked(dest)
        if blocker:
            print(f"  skip (blocked by {blocker}): {dest}")
            continue
        actual = view.kind(dest)
        if wanted == "dir" and actual == "dir":
            continue
        if actual and (actual != wanted or path not in owned):
            print(f"  skip (existing path): {dest}")
        elif wanted == "dir":
            print(f"  mkdir: {dest}")
            if view.preview:
                view.record(dest, "dir")
            else:
                try:
                    dest.mkdir(parents=True)
                except FileExistsError:
                    print(f"  skip (existing path): {dest}")
                    continue
            ownership.remember(path, "dir")
        elif actual and view.matches(dest, repo / path):
            print(f"  up to date: {dest}")
        else:
            action = "copy" if actual else "copy if available"
            print(f"  {action}: {repo / path} -> {dest}")
            ownership.publish(path, repo / path, replace=actual == "file")


def contains_directory(directory, path):
    """Check directory ancestry by identity on the host filesystem."""
    return directory.is_dir() and any(
        parent.is_dir() and directory.samefile(parent) for parent in (path, *path.parents)
    )


def run():
    """Install or uninstall skills in the selected harnesses."""
    args = arguments()
    home = Path.home().resolve()
    repo = Path(__file__).resolve().parent
    names = selected_harnesses(args, home)
    if not names:
        print("No supported harness detected. Pass --claude and/or --codex to select one.")
        return
    if args.dry_run:
        print("DRY RUN (no changes will be made)")
    view = install_state.Destination(home, args.dry_run)
    targets = {}
    for name in names:
        label, _, relative = HARNESSES[name]
        root = home / relative
        if view.blocked(root) or view.kind(root) not in (None, "dir"):
            print(f"{label}: skip (blocked skills directory): {root}")
            continue
        if contains_directory(repo, root) or contains_directory(root, repo):
            raise ValueError(f"Checkout and skills directory overlap: {repo}, {root}")
        targets[name] = root
    if not targets:
        return
    desired = {} if args.uninstall else skill_files(repo)
    with install_state.database(home, args.dry_run) as db:
        for name, root in targets.items():
            print(f"{HARNESSES[name][0]} ({root}):")
            ownership = install_state.Ownership(db, name, root, view)
            ownership.recover()
            migrate_links(repo, root, view)
            remove_obsolete(ownership, desired)
            if not args.uninstall:
                install_files(repo, ownership, desired)
    for first, second in sorted(view.uncertain):
        print(f"Preview treats {first} and {second} as distinct. "
              "The paths may collide if your filesystem treats those spellings as the same name.")


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, sqlite3.Error, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
