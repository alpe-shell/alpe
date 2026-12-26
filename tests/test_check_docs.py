"""Regression tests for the offline documentation checks."""

from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_docs as docs


class LocalLinks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.file = self.root / "docs/guide.md"
        self.file.parent.mkdir()
        self.file.write_text("# Zurück zu 1.0\n\n## A\n## A\n", encoding="utf-8")
        self.pages = {"docs/guide.md": docs.parse(self.file.read_text(encoding="utf-8"))}

    def issue(self, url, kind="link"):
        return docs.check_target(self.root, self.pages, "docs/guide.md", url, kind)

    def test_anchors(self):
        self.assertIsNone(self.issue("#zur%C3%BCck-zu-10"))
        self.assertIsNone(self.issue("#a-1"))
        self.assertIsNone(self.issue("guide.md?plain=1#a"))
        self.assertEqual(self.issue("#a-2"), "unknown heading")

    def test_git_metadata_is_never_a_document_target(self):
        (self.root / ".git").mkdir()
        (self.root / ".git/config").touch()
        self.assertEqual(self.issue("../.git/config"), "link into Git metadata")

    def test_missing_target(self):
        self.assertEqual(self.issue("../missing.md"), "missing local target")

    def test_paths_stay_inside_tree(self):
        for path in ("../../out", "%2e%2e/%2e%2e/out", "file:///tmp", "/etc", "//example.org"):
            with self.subTest(path=path):
                self.assertIsNotNone(self.issue(path))
        (self.file.parent / "out").symlink_to(self.root.parent)
        self.assertEqual(self.issue("out"), "target outside the project")

    def test_links_in_forms(self):
        prefix = "https://github.com/alpe-shell/alpe/blob/main/docs/"
        self.assertIsNone(self.issue(prefix + "guide.md#a"))
        self.assertEqual(self.issue(prefix + "gone.md"), "missing local target")
        self.assertEqual(self.issue(prefix + "guide.md#missing"), "unknown heading")

    def test_examples_and_fences_are_not_links(self):
        page = docs.parse("`[x](bad)`\n~~~sh\n[x](bad)\n~~~\n[`command`](guide.md)\n")
        self.assertEqual(page.targets, [(5, "guide.md", "link")])
        self.assertEqual(page.commands, [["[x](bad)"]])

    def test_picture_variants_and_alt(self):
        html = '<picture><source srcset="dark.webp 1x, large.webp 2x"><img src="light.webp"></picture>'
        page = docs.parse(html + "\n![](empty.webp)")
        self.assertEqual(page.targets, [(1, "dark.webp", "image"), (1, "large.webp", "image"),
                                        (1, "light.webp", "no-alt"), (2, "empty.webp", "no-alt")])
        self.assertEqual(self.issue("empty.webp", "no-alt"), "missing alternative text")

    def test_damaged_image(self):
        image = self.file.with_suffix(".webp")
        image.write_bytes(b"RIFF\xff\x00\x00\x00WEBPVP8L")
        self.assertEqual(self.issue(image.name, "image"), "missing or invalid image")

    def test_sensitive_examples_do_not_appear_in_output(self):
        # Construct synthetic strings at runtime. Do not embed any real credentials.
        examples = ["/" + "home/" + "example/file", "sample" + "@example.invalid",
                    "gh" + "p_" + "X" * 35, "https://" + "@".join(("sample:test", "example.invalid"))]
        for value in examples:
            self.assertRegex(value, docs.PRIVATE)
        self.assertNotRegex("~/.config/alpe/settings.json", docs.PRIVATE)
        self.file.write_text("\n".join(examples), encoding="utf-8")
        for name in ("shell/Common/Brand.qml", "packaging/arch/PKGBUILD"):
            path = self.root / name
            path.parent.mkdir(parents=True)
            path.write_text("", encoding="utf-8")
        errors, _ = docs.check(self.root)
        hidden = [line for line in errors if "content omitted" in line]
        self.assertEqual(len(hidden), len(examples))
        for value in examples:
            self.assertNotIn(value, "\n".join(errors))


class LanguagePairs(unittest.TestCase):
    def test_translated_paths_and_anchors(self):
        de = docs.parse("[Start](guide.md#anfang)\n![Sperre](img/de/a.png)")
        en = docs.parse("[Start](guide.en.md#start)\n![Lock](img/en/a.png)")
        self.assertEqual(list(docs.check_pair(de, en)), [])

    def test_lost_link_or_image(self):
        self.assertTrue(list(docs.check_pair(docs.parse("![A](a.webp)"), docs.parse(""))))

    def test_commands_and_order(self):
        for original, changed in [
            ("`alpe doctor dienst`", "`alpe doctor sport`"),
            ("```sh\none\ntwo\n```", "```sh\ntwo\none\n```"),
        ]:
            self.assertIn("command examples differ", docs.check_pair(docs.parse(original), docs.parse(changed)))


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: docs.parse((ROOT / name).read_text(encoding="utf-8"))
                     for name in docs.documents(ROOT)}
        cls.guide = cls.pages["docs/installation.md"].text

    def changed(self, before, after):
        self.assertIn(before, self.guide)
        page = docs.parse(self.guide.replace(before, after))
        return list(docs.release(ROOT, {**self.pages, "docs/installation.md": page}))

    def test_real_tree(self):
        self.assertEqual(docs.check(ROOT)[0], [])

    def test_package_revision_drift(self):
        package = re.search(r"alpe-shell-[\w.-]+\.pkg\.tar\.zst", self.guide)[0]
        self.assertTrue(self.changed(package, package.replace("x86_64", "aarch64")))

    def test_checksum_and_dependencies(self):
        self.assertTrue(self.changed("sha256sum --check", "sha256sum"))
        self.assertTrue(self.changed("`quickshell`", "Qt"))

    def test_missing_previews(self):
        for command in ("/usr/bin/alpe umzug --check", "/usr/bin/alpe umzug --zurueck --check",
                        "alpe entfernen --check"):
            with self.subTest(command=command):
                self.assertTrue(self.changed(command, ""))

    def test_wrong_order(self):
        preview = "alpe entfernen --check"
        page = docs.parse(self.guide.replace(preview, "") + f"\n```sh\n{preview}\n```\n")
        issues = docs.release(ROOT, {**self.pages, "docs/installation.md": page})
        self.assertTrue(any("before alpe entfernen" in issue for issue in issues))

    def test_source_build_uses_the_documented_tag(self):
        self.assertTrue(self.changed("git clone --branch v", "git clone --branch other-"))

    def test_checksum_after_install_is_too_late(self):
        verify = next(line for line in self.guide.splitlines() if "sha256sum --check" in line)
        page = docs.parse(self.guide.replace(verify, "") + f"\n```sh\n{verify}\n```\n")
        issues = docs.release(ROOT, {**self.pages, "docs/installation.md": page})
        self.assertTrue(any("before installing" in issue for issue in issues))

    def test_historical_version_cannot_be_the_headline(self):
        current = docs.VERSION.search(self.guide)[0]
        self.assertTrue(self.changed(current, "0.0.0"))


if __name__ == "__main__":
    unittest.main()
