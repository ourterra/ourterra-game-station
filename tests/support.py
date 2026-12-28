"""Helpers shared by the tests."""
import os
import shutil
import stat
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tracked_files():
    """Names of all files in the Git repository; empty outside a checkout."""
    output = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True).stdout.decode("utf-8")
    return [name for name in output.split("\0") if name and os.path.isfile(os.path.join(ROOT, name))]


def remove_tree(path):
    """shutil.rmtree that also deletes read-only files, which Git objects are on Windows."""
    def make_writable(function, name, _error):
        os.chmod(name, stat.S_IWRITE)
        function(name)

    handler = "onexc" if sys.version_info >= (3, 12) else "onerror"
    shutil.rmtree(path, **{handler: make_writable})
