"""Helpers shared by the tests."""
import os
import shutil
import stat
import sys


def remove_tree(path):
    """shutil.rmtree that also deletes read-only files, which Git objects are on Windows."""
    def make_writable(function, name, _error):
        os.chmod(name, stat.S_IWRITE)
        function(name)

    handler = "onexc" if sys.version_info >= (3, 12) else "onerror"
    shutil.rmtree(path, **{handler: make_writable})
