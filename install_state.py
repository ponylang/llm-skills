"""Record which installed paths belong to Pony LLM Skills."""

import errno
import filecmp
import os
import shutil
import sqlite3
import stat
import unicodedata
import urllib.parse
import uuid
from collections import Counter
from contextlib import closing, contextmanager
from pathlib import Path, PurePosixPath

STATE_NAME = ".pony-llm-skills-install.sqlite3"


def kind(path):
    """Classify a directory entry without following a redirect."""
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    if stat.S_ISLNK(info.st_mode):
        return "link"
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return "redirect"
    if stat.S_ISDIR(info.st_mode):
        return "dir"
    if stat.S_ISREG(info.st_mode):
        return "file"
    return "other"


@contextmanager
def database(home, preview):
    """Open the ownership journal, using an in-memory snapshot for previews."""
    path = home / STATE_NAME
    existing = kind(path)
    if existing and (existing != "file" or path.stat().st_nlink != 1):
        raise ValueError(f"Cannot use installer database at {path}")
    with closing(sqlite3.connect(":memory:" if preview else path,
                                 isolation_level=None, timeout=30)) as db:
        if preview and existing:
            uri = path.as_uri()
            if urllib.parse.urlsplit(uri).netloc:
                uri = uri.replace("file://", "file:////", 1)
            with closing(sqlite3.connect(uri + "?mode=ro", uri=True, timeout=30)) as source:
                # Acquire the read lock with a timeout before backup starts retrying.
                source.execute("BEGIN")
                source.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()
                source.backup(db)
        if not preview:
            # Exclusive locking mode retains the writer lock across commits.
            db.execute("PRAGMA locking_mode=EXCLUSIVE")
            db.execute("BEGIN EXCLUSIVE")
            db.commit()
        db.execute("CREATE TABLE IF NOT EXISTS owned "
                   "(scope TEXT, path BLOB, kind TEXT, PRIMARY KEY (scope, path))")
        db.execute("CREATE TABLE IF NOT EXISTS pending "
                   "(scope TEXT, path BLOB, token TEXT, operation TEXT, PRIMARY KEY (scope, path))")
        yield db


def relative_path(name):
    """Read a path relative to a harness's skills directory."""
    name = os.fsdecode(name)
    path = Path(name)
    if not path.parts or path.anchor or ".." in path.parts or path.as_posix() != name:
        raise ValueError(f"Invalid installed path in {STATE_NAME}: {name!r}")
    return PurePosixPath(name)


def spelling_key(path):
    """Group spellings that may alias on case- or normalization-insensitive volumes."""
    return unicodedata.normalize("NFD", str(path).casefold())


def same_spelling(left, right):
    """Return True for aliases, False for distinct paths, or None when lookup is inconclusive."""
    if spelling_key(left) != spelling_key(right):
        return False
    uncertain = False
    for first, second in zip((left, *left.parents), (right, *right.parents)):
        if first.name == second.name:
            continue
        if kind(first) is None and kind(second) is None:
            uncertain = True
        else:
            try:
                if not os.path.samestat(first.lstat(), second.lstat()):
                    return False
            except (FileNotFoundError, NotADirectoryError):
                return False
            names = os.listdir(first.parent)
            if first.name in names and second.name in names:
                return False
    return None if uncertain else True


class Destination:
    """The destination tree, including changes made in a dry run."""

    def __init__(self, home, preview):
        self.home = home
        self.preview = preview
        self.changes = {}
        self.unlinked = Counter()
        self.spellings = {}
        self.uncertain = set()

    def changed_path(self, path):
        """Find the previewed spelling of a path on the destination filesystem."""
        if str(path) in self.changes:
            return str(path)
        for candidate in self.spellings.get(spelling_key(path), ()):
            same = same_spelling(path, candidate)
            if same:
                return str(candidate)
            if same is None:
                self.uncertain.add((str(candidate), str(path)))
        return None

    def backing(self, path):
        """Locate a preview entry's on-disk contents, if any."""
        for parent in (path, *path.parents):
            key = self.changed_path(parent)
            if key is not None:
                _, backing = self.changes[key]
                return backing / path.relative_to(parent) if backing else None
        return path

    def kind(self, path):
        """Read the type of a destination entry after preceding operations."""
        key = self.changed_path(path)
        if key is not None:
            return self.changes[key][0]
        backing = self.backing(path)
        return kind(backing) if backing else None

    def blocked(self, path):
        """Identify an ancestor below home that cannot contain installed files."""
        for parent in reversed(path.relative_to(self.home).parents):
            candidate = self.home / parent
            if self.kind(candidate) not in (None, "dir"):
                return candidate
        return None

    def record(self, path, entry_kind, backing=None):
        """Apply a previewed change, including its effect on other hard links."""
        key = self.changed_path(path)
        if self.kind(path) == "file" and key is None:
            info = self.backing(path).stat()
            if info.st_nlink > 1:
                self.unlinked[info.st_dev, info.st_ino] += 1
        if key is None:
            key = str(path)
            self.spellings.setdefault(spelling_key(path), []).append(path)
        self.changes[key] = (entry_kind, backing)

    def matches(self, path, source):
        """Compare an independent installed file with the working-tree version."""
        installed = self.backing(path)
        info = installed.stat()
        links = info.st_nlink - self.unlinked[info.st_dev, info.st_ino]
        return (links == 1 and (os.name == "nt" or info.st_mode == source.stat().st_mode)
                and filecmp.cmp(str(source), str(installed), shallow=False))

    def children(self, path):
        """List child names that still exist after previewed changes."""
        backing = self.backing(path)
        names = set()
        if backing and kind(backing) == "dir":
            names.update(child.name for child in backing.iterdir())
        for spelling in self.changes:
            child = Path(spelling)
            if same_spelling(child.parent, path):
                names.add(child.name)
        return sorted(name for name in names if self.kind(path / name))

    def remove(self, path, directory=False):
        """Remove one entry, preserving nonempty directories."""
        if self.preview:
            if directory and self.children(path):
                raise OSError(errno.ENOTEMPTY, "Directory not empty", str(path))
            self.record(path, None)
        elif directory:
            path.rmdir()
        else:
            path.unlink()


class Ownership:
    """Installed paths and unfinished filesystem operations for one skills directory."""

    def __init__(self, db, scope, root, view):
        self.db = db
        self.scope = scope
        self.root = root
        self.view = view

    def entries(self):
        """Read recorded files and directories in this skills directory."""
        rows = self.db.execute("SELECT path, kind FROM owned WHERE scope=?", (self.scope,))
        result = {}
        for name, entry_kind in rows:
            path = relative_path(name)
            if entry_kind not in ("file", "dir") or (entry_kind == "file" and len(path.parts) < 2):
                raise ValueError(f"Invalid ownership record for {name!r}")
            result[path] = entry_kind
        return result

    def remember(self, path, entry_kind):
        """Mark an installed path as owned."""
        self.db.execute("INSERT OR REPLACE INTO owned VALUES (?, ?, ?)",
                        (self.scope, os.fsencode(path.as_posix()), entry_kind))

    def forget(self, path):
        """Release ownership of a destination."""
        self.db.execute("DELETE FROM owned WHERE scope=? AND path=?",
                        (self.scope, os.fsencode(path.as_posix())))

    def stage(self, path, operation):
        """Reserve a temporary name before changing an installed path."""
        token = uuid.uuid4().hex
        self.db.execute("INSERT INTO pending VALUES (?, ?, ?, ?)",
                        (self.scope, os.fsencode(path.as_posix()), token, operation))
        return (self.root / path).with_name(f".pony-install-{token}")

    def recover(self):
        """Finish interrupted operations before reconciling with the checkout."""
        rows = self.db.execute("SELECT path, token, operation FROM pending WHERE scope=?",
                               (self.scope,)).fetchall()
        for name, token, operation in rows:
            path = relative_path(name)
            if uuid.UUID(hex=token).hex != token or operation not in ("copy", "remove"):
                raise ValueError(f"Invalid pending operation for {name!r}")
            temporary = (self.root / path).with_name(f".pony-install-{token}")
            self.finish(path, temporary, operation)

    def finish(self, path, temporary, operation):
        """Resolve ownership using the entry that was moved or published."""
        dest = self.root / path
        entry_kind = None if self.view.blocked(dest) else self.view.kind(temporary)
        if entry_kind and operation == "remove":
            self.forget(path)
        if entry_kind == "file" and operation == "copy" and self.view.kind(dest) == "file":
            if temporary.samefile(dest):
                self.remember(path, "file")
        if entry_kind == "dir" and operation == "remove":
            try:
                self.view.remove(temporary, directory=True)
            except OSError as error:
                if error.errno not in (errno.ENOTEMPTY, errno.EEXIST):
                    raise
                if self.view.kind(dest):
                    raise ValueError(f"Cannot restore {temporary}: {dest} is occupied") from error
                print(f"  restore local files: {temporary} -> {dest}")
                if self.view.preview:
                    self.view.record(dest, "dir", temporary)
                    self.view.record(temporary, None)
                else:
                    temporary.rename(dest)
        elif entry_kind in ("file", "link"):
            self.view.remove(temporary)
        self.db.execute("DELETE FROM pending WHERE scope=? AND path=?",
                        (self.scope, os.fsencode(path.as_posix())))

    def retire(self, path, entry_kind):
        """Remove a managed entry and release its recorded name."""
        dest = self.root / path
        if self.view.preview:
            self.view.remove(dest, directory=entry_kind == "dir")
            self.forget(path)
        else:
            temporary = self.stage(path, "remove")
            dest.rename(temporary)
            self.finish(path, temporary, "remove")

    def publish(self, path, source, replace):
        """Publish a complete copy, reserving new names without overwriting collisions."""
        dest = self.root / path
        if self.view.preview:
            self.view.record(dest, "file", source)
            self.remember(path, "file")
            return
        temporary = self.stage(path, "copy")
        fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "wb") as output, source.open("rb") as original:
            shutil.copyfileobj(original, output)
            if os.name != "nt":
                os.fchmod(output.fileno(), stat.S_IMODE(os.fstat(original.fileno()).st_mode))
        if replace:
            temporary.replace(dest)
        else:
            # Both names survive until the ownership record is durable. On a
            # retry, inode identity distinguishes our copy from a local file.
            try:
                os.link(temporary, dest)
            except FileExistsError:
                print(f"  skip (existing path): {dest}")
        self.finish(path, temporary, "copy")
