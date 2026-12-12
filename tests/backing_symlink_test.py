import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
import backing


def _make_symlink(target, link):
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError, AttributeError):
        return False
    return True


class BackingSymlinkTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = self._tmp.name
        self.lib = os.path.join(self.root, "lib")
        self.outside = os.path.join(self.root, "outside")
        os.makedirs(self.lib)
        os.makedirs(self.outside)
        self.b = backing.Backing(directory=self.lib)

    def _write(self, path, data=b"RIFF\x00\x00\x00\x00WAVEfmt "):
        with open(path, "wb") as f:
            f.write(data)
        return path

    def test_regular_file_resolves(self):
        path = self._write(os.path.join(self.lib, "song.wav"))
        self.assertEqual(self.b._resolve("song.wav"), path)

    def test_symlink_inside_library_resolves(self):
        target = self._write(os.path.join(self.lib, "real.wav"))
        link = os.path.join(self.lib, "link.wav")
        if not _make_symlink(target, link):
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.b._resolve("link.wav"), link)

    def test_symlink_outside_library_rejected(self):
        target = self._write(os.path.join(self.outside, "secret.wav"))
        link = os.path.join(self.lib, "escape.wav")
        if not _make_symlink(target, link):
            self.skipTest("symlinks unavailable")
        self.assertIsNone(self.b._resolve("escape.wav"))

    def test_listing_omits_outside_symlink(self):
        self._write(os.path.join(self.lib, "keep.wav"))
        target = self._write(os.path.join(self.outside, "secret.wav"))
        link = os.path.join(self.lib, "escape.wav")
        if not _make_symlink(target, link):
            self.skipTest("symlinks unavailable")
        names = [i["name"] for i in self.b.listing()]
        self.assertIn("keep.wav", names)
        self.assertNotIn("escape.wav", names)

    def test_listing_includes_inside_symlink(self):
        target = self._write(os.path.join(self.lib, "real.wav"))
        link = os.path.join(self.lib, "link.wav")
        if not _make_symlink(target, link):
            self.skipTest("symlinks unavailable")
        names = [i["name"] for i in self.b.listing()]
        self.assertIn("link.wav", names)


if __name__ == "__main__":
    unittest.main()
