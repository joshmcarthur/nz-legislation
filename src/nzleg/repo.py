"""Reads and writes the data repository with git's own bulk commands."""

import subprocess


class Repo:
    def __init__(self, path):
        self.path = str(path)

    def git(self, *args, data=None):
        done = subprocess.run(
            ["git", "-C", self.path, *args], input=data, stdout=subprocess.PIPE, check=True
        )
        return done.stdout

    def tip(self, ref):
        done = subprocess.run(
            ["git", "-C", self.path, "rev-parse", "-q", "--verify", f"{ref}^{{commit}}"],
            stdout=subprocess.PIPE,
        )
        return done.stdout.decode().strip() or None

    def read(self, ref, path):
        """The bytes of one file, or None if the branch or file is not there."""
        done = subprocess.run(
            ["git", "-C", self.path, "cat-file", "blob", f"{ref}:{path}"], capture_output=True
        )
        return done.stdout if done.returncode == 0 else None

    def xml_versions(self):
        """{version id: (blob id, commit id)} for every version on the `xml` branch."""
        if not self.tip("refs/heads/xml"):
            return {}
        log = self.git(
            "log", "--no-renames", "--raw", "--no-abbrev", "--format=%x00%H %s", "refs/heads/xml"
        ).decode()
        found, newest = {}, {}
        for commit in reversed(log.split("\0")[1:]):
            subject, _, changes = commit.partition("\n")
            commit_id, _, version = subject.partition(" ")
            for line in changes.splitlines():
                if line.startswith(":") and line.endswith(".xml"):
                    newest[line.split("\t")[1]] = line.split()[3]
            # A commit changes nothing if its XML is the same as the version before.
            path = version.partition("_en_")[0].replace("_", "/") + ".xml"
            if "_en_" in version and path in newest:
                found[version] = (newest[path], commit_id)
        return found

    def pictures(self):
        """{path: blob id} for every image on the `xml` branch."""
        if not self.tip("refs/heads/xml"):
            return {}
        listing = self.git("ls-tree", "-r", "-z", "refs/heads/xml").decode()
        entries = (entry.split("\t", 1) for entry in listing.split("\0") if entry)
        return {path: facts.split()[2] for facts, path in entries if path.endswith(".jpg")}


class Blobs:
    """Reads many blobs through one `git cat-file` process."""

    def __init__(self, repo):
        self.process = subprocess.Popen(
            ["git", "-C", repo.path, "cat-file", "--batch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )

    def __getitem__(self, blob):
        self.process.stdin.write(blob.encode() + b"\n")
        self.process.stdin.flush()
        header = self.process.stdout.readline().split()
        if len(header) != 3:
            raise KeyError(blob)
        data = self.process.stdout.read(int(header[2]))
        self.process.stdout.read(1)
        return data

    def __del__(self):
        # Popen keeps a process that still runs, and its pipes, so end it here.
        self.process.stdin.close()
        self.process.stdout.close()
        self.process.wait()


class Importer:
    """Writes commits through one `git fast-import` process."""

    def __init__(self, repo, *options):
        self.process = subprocess.Popen(
            ["git", "-C", repo.path, "fast-import", "--quiet", "--done", *options],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        self.mark = 0

    def write(self, *parts):
        for part in parts:
            self.process.stdin.write(part.encode() if isinstance(part, str) else part)

    def next_mark(self):
        self.mark += 1
        return self.mark

    def data(self, content):
        content = content.encode() if isinstance(content, str) else content
        self.write(f"data {len(content)}\n", content, "\n")

    def blob(self, content):
        mark = self.next_mark()
        self.write("blob\n", f"mark :{mark}\n")
        self.data(content)
        return mark

    def commit(self, ref, author, committer, message, parent=None):
        """Starts a commit. Write its file changes next."""
        mark = self.next_mark()
        self.write(f"commit {ref}\nmark :{mark}\nauthor {author}\ncommitter {committer}\n")
        self.data(message)
        if parent:
            self.write(f"from {parent}\n")
        return mark

    def close(self):
        self.write("done\n")
        self.process.stdin.close()
        if self.process.wait():
            raise RuntimeError("git fast-import failed")
