"""Unit tests for tools/ialint.py.

The linter encodes rules that were established by live testing in iA Presenter,
and it is what CI uses to gate the corpus. That makes it load-bearing, so it
gets tests of its own. Standard library only: `python3 -m unittest discover tests`
"""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("ialint", os.path.join(_ROOT, "tools", "ialint.py"))
ialint = importlib.util.module_from_spec(_spec)
sys.modules["ialint"] = ialint
_spec.loader.exec_module(ialint)

TAB = "\t"


def codes(md, bundled=None):
    return [f.code for f in ialint.lint_text(md, bundled=bundled)]


class TestRenderBreakingRules(unittest.TestCase):
    """Errors: the deck renders wrong in iA Presenter."""

    def test_tab_indented_table_is_an_error(self):
        md = f"## T\n\n{TAB}| a | b |\n{TAB}|---|---|\n{TAB}| 1 | 2 |\n"
        self.assertEqual(codes(md).count("E001"), 3)

    def test_flush_left_table_is_clean(self):
        md = "## T\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
        self.assertNotIn("E001", codes(md))

    def test_tab_indented_code_fence_is_an_error(self):
        md = f"## C\n\n{TAB}```python\n{TAB}x = 1\n{TAB}```\n"
        self.assertIn("E002", codes(md))

    def test_flush_left_code_fence_is_clean(self):
        md = "## C\n\n```python\nx = 1\n```\n"
        self.assertNotIn("E002", codes(md))

    def test_image_without_leading_slash_is_an_error(self):
        self.assertIn("E003", codes("![Alt](photo.png)\n"))
        self.assertIn("E003", codes("![Alt](assets/photo.png)\n"))

    def test_markdown_wrapped_content_block_fails_even_when_bundled(self):
        found = ialint.lint_text("# Title\n\n![Alt](/assets/photo.png)\n", {"/assets/photo.png"})
        self.assertEqual([(f.line, f.code) for f in found], [(3, "E006")])
        self.assertIn("/assets/photo.png", found[0].msg)

    def test_content_block_with_metadata_and_caption(self):
        md = "/assets/photo.png\nalt: The team\nsize: contain\n#### Our team\n"
        self.assertEqual(codes(md, {"/assets/photo.png"}), [])

    def test_native_filenames_and_other_media(self):
        for path in ("/assets/Próba 1 (final).PNG", "/assets/demo.mov", "/assets/plot.tiff",
                     "/assets/diagram.pdf", "/assets/icon.apng"):
            with self.subTest(path=path):
                self.assertEqual(codes(path, set()), ["E005"])
                self.assertEqual(codes(path, {path}), [])
        self.assertEqual(codes("/Theme/photo.png", set()), [])
        self.assertEqual(codes("Look at the file photo.png", set()), [])

    def test_remote_image_url_is_an_error(self):
        self.assertIn("E004", codes("![Alt](https://example.com/p.jpg)\n"))
        self.assertIn("E004", codes("![Alt](http://example.com/p.jpg)\n"))
        self.assertEqual(codes("https://example.com/a.jpg?version=2"), ["E004"])
        self.assertEqual(codes("https://example.com/guide"), [])

    def test_unbundled_image_is_an_error_when_package_contents_known(self):
        md = "/assets/missing.png\n"
        self.assertIn("E005", codes(md, bundled={"/assets/other.png"}))
        self.assertNotIn("E005", codes(md, bundled={"/assets/missing.png"}))

    def test_bundled_check_skipped_for_bare_markdown_files(self):
        self.assertEqual(codes("/assets/anything.png\n", bundled=None), [])

    def test_content_block_bare_path_is_checked_too(self):
        self.assertIn("E003", codes('photo.png "A caption"\n'))
        self.assertNotIn("E003", codes('/assets/photo.png "A caption"\n'))
        self.assertEqual(codes("assets/team photo.png"), ["E003"])
        self.assertEqual(codes("./assets/Próba 1 (final).PNG"), ["E003"])
        self.assertEqual(codes("Please review assets/team photo.png"), [])


class TestQualityWarnings(unittest.TestCase):
    """Warnings: it renders, but the deck is weaker."""

    def test_empty_alt_text_warns(self):
        self.assertIn("W101", codes("![](/assets/p.png)\n"))
        self.assertNotIn("W101", codes("![Something](/assets/p.png)\n"))

    def test_tab_indented_image_warns(self):
        self.assertIn("W102", codes(f"{TAB}![Alt](/assets/p.png)\n"))

    def test_space_indentation_warns(self):
        self.assertIn("W103", codes("## T\n\n   slide text indented with spaces\n"))

    def test_thank_you_close_warns(self):
        self.assertIn("W104", codes("## Start\n\n---\n\n## Thank You\n"))
        self.assertNotIn("W104", codes("## Start\n\n---\n\n# Cancel one meeting this week.\n"))
        self.assertIn("W104", codes("## Any questions?\n"))
        self.assertNotIn("W104", codes("## Ask questions before you approve a pilot.\n"))
        self.assertNotIn("W104", codes("## Questions?\n\n---\n\n/assets/final.png\n"))

    def test_generic_title_warns(self):
        self.assertIn("W105", codes("## Overview\n"))
        self.assertIn("W105", codes("## Agenda\n"))
        self.assertNotIn("W105", codes("## The queue is not the problem\n"))

    def test_bullet_overload_warns(self):
        md = "## L\n\n" + "".join(f"{TAB}- item {i}\n" for i in range(10))
        self.assertIn("W106", codes(md))
        few = "## L\n\n" + "".join(f"{TAB}- item {i}\n" for i in range(4))
        self.assertNotIn("W106", codes(few))


class TestFencedContentIsIgnored(unittest.TestCase):
    def test_broken_closer_does_not_silently_hide_the_rest_of_a_deck(self):
        for close in ("", "\t```", "~~~"):
            with self.subTest(close=close):
                md = f"# Title\n\n```python\nx = 1\n{close}\n\n---\n\n/assets/missing.png"
                self.assertIn("E002", codes(md, set()))

    def test_examples_cannot_disable_other_slides(self):
        md = ("````markdown\n<!-- ialint-disable -->\n```\n"
              "![Alt](/assets/inside.png)\n\t```\n~~~\n````\n"
              "![Alt](/assets/outside.png)\n")
        self.assertEqual([(f.line, f.code) for f in ialint.lint_text(md)], [(8, "E006")])

    def test_literal_examples_and_comments(self):
        md = ("Write `![Alt](/assets/example.png)` here.\n"
              "// ![Alt](/assets/example.png)\n"
              "`<!-- ialint-disable -->`\n/assets/real.png\n")
        self.assertEqual(codes(md, set()), ["E005"])

    def test_examples_inside_a_fence_do_not_trigger_rules(self):
        md = f"# Doc\n\n```markdown\n{TAB}| a | b |\n{TAB}|---|---|\n```\n"
        self.assertNotIn("E001", codes(md))


class TestDisableDirectives(unittest.TestCase):
    def test_bare_file_directive_disables_everything(self):
        md = f"<!-- ialint-disable -->\n\n{TAB}| a | b |\n![](x.png)\n"
        self.assertEqual(codes(md), [])

    def test_scoped_file_directive_disables_only_named_codes(self):
        md = f"<!-- ialint-disable E001 -->\n\n{TAB}| a | b |\n\n![Alt](x.png)\n"
        found = codes(md)
        self.assertNotIn("E001", found)
        self.assertIn("E003", found)

    def test_next_line_directive_is_scoped_to_one_line(self):
        md = (
            "<!-- ialint-disable-next-line E003 -->\n"
            "![Alt](first.png)\n"
            "![Alt](second.png)\n"
        )
        self.assertEqual(codes(md).count("E003"), 1)


class TestPackageLinting(unittest.TestCase):
    def _pkg(self, tmp, text="# Deck\n", info='{"net.ia.presenter":{"template":"basel"}}'):
        d = os.path.join(tmp, "deck.iapresenter")
        os.makedirs(os.path.join(d, "assets"), exist_ok=True)
        with open(os.path.join(d, "text.md"), "w", encoding="utf-8") as f:
            f.write(text)
        if info is not None:
            with open(os.path.join(d, "info.json"), "w", encoding="utf-8") as f:
                f.write(info)
        return d

    def test_missing_text_md_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "empty.iapresenter")
            os.makedirs(d)
            found, _ = ialint.lint_package(d)
            self.assertIn("E010", [f.code for f in found])

    def test_text_only_directory_needs_assets_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(self._pkg(tmp))
            self.assertEqual(ialint.lint_path(folder)[0], [])
            (folder / "assets").rmdir()
            found, _ = ialint.lint_path(folder)
            self.assertEqual([f.code for f in found], ["E013"])
            (folder / "assets").touch()
            self.assertEqual([f.code for f in ialint.lint_path(folder)[0]], ["E013"])

    def test_invalid_info_json_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._pkg(tmp, info="{not json")
            found, _ = ialint.lint_package(d)
            self.assertIn("E011", [f.code for f in found])

    def test_missing_theme_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._pkg(tmp, info='{"net.ia.presenter":{}}')
            found, _ = ialint.lint_package(d)
            self.assertIn("W110", [f.code for f in found])

    def test_bundled_image_resolves_against_package_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._pkg(tmp, text="# Deck\n\n/assets/bg.png\n")
            Path(d, "assets", "bg.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            found, _ = ialint.lint_package(d)
            self.assertEqual(found, [])

    def test_invalid_metadata_shape_reports_e011(self):
        for info in ("[]", "null", '{"net.ia.presenter":false}', '{"net.ia.presenter":[]}'):
            with self.subTest(info=info), tempfile.TemporaryDirectory() as tmp:
                found, _ = ialint.lint_path(self._pkg(tmp, info=info))
                self.assertEqual([f.code for f in found], ["E011"])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX named pipes")
    def test_package_never_reads_special_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(self._pkg(tmp))
            (folder / "text.md").unlink()
            os.mkfifo(folder / "text.md")
            result = subprocess.run([sys.executable, ialint.__file__, folder], timeout=3,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("[E010]", result.stdout)

    @unittest.skipUnless(os.name == "posix", "requires symbolic links")
    def test_symlinks_are_not_bundled_media(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(self._pkg(tmp, text="/assets/photo.png"))
            (folder / "assets" / "photo.png").symlink_to(Path(tmp, "elsewhere.png"))
            self.assertEqual([f.code for f in ialint.lint_path(folder)[0]], ["E005"])
            (folder / "assets").rename(folder / "original")
            (folder / "assets").symlink_to(folder / "original", target_is_directory=True)
            self.assertIn("E013", [f.code for f in ialint.lint_path(folder)[0]])

    def test_duplicate_archive_entries_are_ambiguous(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "repeated.iapresenter")
            with zipfile.ZipFile(path, "w") as archive, warnings.catch_warnings():
                warnings.filterwarnings("ignore", "Duplicate name:", UserWarning)
                archive.writestr("info.json", '{"net.ia.presenter":{"template":"basel"}}')
                archive.writestr("text.md", "/assets/missing.png")
                archive.writestr("text.md", "# Deck")
            self.assertEqual([f.code for f in ialint.lint_path(path)[0]], ["E012"])

    def test_zip_link_cannot_substitute_for_an_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "link.iapresenter")
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("info.json", '{"net.ia.presenter":{"template":"basel"}}')
                archive.writestr("text.md", "/assets/bg.png")
                link = zipfile.ZipInfo("assets/bg.png")
                link.create_system = 3
                link.external_attr = 0o120777 << 16
                archive.writestr(link, "../bg.png")
            self.assertEqual([f.code for f in ialint.lint_path(path)[0]], ["E012"])

    def test_newlines_match_across_markdown_directory_and_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(self._pkg(tmp))
            text = folder / "text.md"
            packed = Path(tmp, "packed.iapresenter")
            for newline in (b"\r", b"\n", b"\r\n"):
                text.write_bytes(newline.join([b"# A deck", b"", b"\t|a|b|", b""]))
                with zipfile.ZipFile(packed, "w") as archive:
                    archive.write(text, "text.md")
                    archive.write(folder / "info.json", "info.json")
                for path in (text, folder, packed):
                    with self.subTest(path=path, newline=newline):
                        found, _ = ialint.lint_path(path)
                        self.assertEqual([(f.line, f.code) for f in found], [(3, "E001")])

    def test_directory_and_zip_agree_on_asset_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(self._pkg(tmp, text="/assets/ok.png\n\n/assets/not here.png\n"))
            (folder / "assets" / "ok.png").write_bytes(b"png")
            archive = Path(tmp, "packed.iapresenter")
            with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
                for file in folder.rglob("*"):
                    z.write(file, file.relative_to(folder))
            for path in (folder, archive):
                with self.subTest(path=path):
                    found, _ = ialint.lint_path(str(path))
                    self.assertEqual([(f.line, f.code) for f in found], [(3, "E005")])

    def test_zip_requires_package_files_at_its_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "nested.iapresenter")
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("deck/text.md", "# Deck")
            found, _ = ialint.lint_path(str(path))
            self.assertIn("E010", [f.code for f in found])

    def test_bad_inputs_do_not_abort_a_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp, "broken.iapresenter")
            bad.write_bytes(b"PK\x03\x04\xff")
            folder = self._pkg(tmp)
            Path(folder, "text.md").write_bytes(b"\xff")
            last = Path(tmp, "last.md")
            last.write_text("/assets/cover.png\n\n\t| a | b |\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, ialint.__file__, bad, folder, last],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn("[E001]", result.stdout)
            self.assertIn("3 error(s)", result.stdout)


class TestCommandLine(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "requires symbolic links")
    def test_generator_leaves_external_file_untouched(self):
        for kind in ("file", "directory"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp, "deck.iapresenter", "assets")
                target.parent.mkdir()
                original = Path(tmp, "external", "ink.png")
                original.parent.mkdir()
                original.write_bytes(b"original")
                if kind == "file":
                    target.mkdir()
                    (target / "ink.png").symlink_to(original)
                else:
                    target.symlink_to(original.parent, target_is_directory=True)
                result = subprocess.run(
                    [sys.executable, os.path.join(_ROOT, "tools", "genbg.py"), str(target) + "/",
                     "--size", "32x18", "--palette", "ink"], capture_output=True, text=True)
                self.assertEqual(original.read_bytes(), b"original")
                self.assertEqual(result.returncode, 2)

    def test_strict_flag_and_invalid_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "slides.md")
            path.write_text("## Overview\n", encoding="utf-8")
            for args, expected in (([], 0), (["--strict"], 1), (["--strcit"], 2)):
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, ialint.__file__, *args, path],
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, expected)

    def test_bad_background_options_write_nothing(self):
        cases = [
            ["--palette"],
            ["--palette", "ink", "--name", "../outside"],
            ["--palette", "ink", "--size", "0x12"],
            ["--from", "zzz123", "--to", "123456"],
            ["--palette", "ink", "--from", "ffffff"],
        ]
        for args in cases:
            with self.subTest(args=args), tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp, "assets")
                result = subprocess.run(
                    [sys.executable, os.path.join(_ROOT, "tools", "genbg.py"), target,
                     "--size", "32x18", *args], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(list(Path(tmp).rglob("*.png")))

    def test_generated_background_reference_lints_as_printed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "demo.iapresenter")
            folder.mkdir()
            (folder / "info.json").write_text('{"net.ia.presenter":{"template":"basel"}}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, os.path.join(_ROOT, "tools", "genbg.py"), folder / "assets",
                 "--palette", "ink", "--name", "opening scene", "--size", "32x18"],
                check=True, capture_output=True, text=True)
            reference = result.stdout.splitlines()[-1]
            self.assertEqual(reference, "/assets/opening scene.png")
            (folder / "text.md").write_text(reference + "\n", encoding="utf-8")
            self.assertEqual(ialint.lint_path(str(folder))[0], [])


if __name__ == "__main__":
    unittest.main()
