# SPDX-License-Identifier: MIT-0
"""Publication checks using the standard library only."""

import base64
import hashlib
import io
import importlib
import re
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import unquote

# Discovery runs from the checkout. Load the script without requiring a package marker.
pages = importlib.import_module("scripts.build_pages")


class PublicationTests(unittest.TestCase):
    def assert_policy(self, html: str) -> None:
        match = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html)
        assert match is not None
        policy = match[1]
        for rule in ("default-src", "base-uri", "form-action", "object-src"):
            self.assertIn(f"{rule} 'none'", policy)
        for tag in ("style", "script"):
            self.assertLess(match.start(), html.index(f"<{tag}>"))
            bodies = re.findall(f"<{tag}>(.*?)</{tag}>", html, re.S)
            self.assertEqual(len(bodies), 1)
            raw = hashlib.sha256(bodies[0].encode("utf-8")).digest()
            encoded = base64.b64encode(raw).decode("ascii")
            self.assertIn(f"{tag}-src 'sha256-{encoded}'", policy)
        self.assertEqual(policy.count("sha256-"), 2)
        self.assertNotIn("unsafe-inline", html)
        self.assertNotIn("unsafe-eval", html)

    def test_book(self) -> None:
        with TemporaryDirectory() as temp:
            path = Path(temp) / "index.html"
            self.assertEqual(pages.main(["--output-dir", temp]), 0)
            first = path.read_bytes()
            self.assertEqual(pages.main(["--out-dir", temp]), 0)
            self.assertEqual(first, path.read_bytes())
            html = first.decode()
        self.assert_policy(html)
        ids = re.findall(r' id="([^"]+)"', html)
        self.assertEqual(len(ids), len(set(ids)))
        fragments = re.findall(r'href="#([^"]+)"', html)
        self.assertTrue(fragments)
        for fragment in fragments:
            self.assertEqual(ids.count(unquote(fragment)), 1)
        self.assertEqual(html.count("<h1 "), 1)
        self.assertEqual(html.count("<h2 "), 10)
        for part in ("<math ", "<table>", "<main>", "Python files", "decodeURIComponent", "catch", "hashchange"):
            self.assertIn(part, html)

    def test_fences(self) -> None:
        source = "# A\n  ````md\n## hidden\n```\n~~~~~\n$\\bad$\n````x\n`````  \n~~~\n# hidden\n~~~\n###### B"
        self.assertEqual(pages.headings(source), [(1, "A", "a"), (6, "B", "b")])
        html = pages.render(source)
        self.assertEqual(html.count("<pre>"), 2)
        self.assertEqual(re.findall(r' id="([^"]+)"', html), ["a", "b"])
        for read in (pages.headings, pages.render):
            with self.assertRaisesRegex(ValueError, "line 2"):
                read("A\n~~~\n```")

    def test_unicode(self) -> None:
        source = "# **Café**\n## CAFE\u0301\n### café\n# Café 2\n# !!!\n# Straße\n# STRASSE"
        ids = [key for _, _, key in pages.headings(source)]
        self.assertEqual(ids, ["café", "café-2", "café-3", "café-2-2", "section", "strasse", "strasse-2"])
        self.assertIn('href="#caf%C3%A9"', pages.render(source))

    def test_links_and_markup(self) -> None:
        html = pages.render("<img src=x> `$bad$` [local](docs/a) [web](https://example.org)")
        self.assertIn("&lt;img src=x&gt;", html)
        self.assertIn("<code>$bad$</code>", html)
        self.assertIn('href="docs/a"', html)
        self.assertIn('href="https://example.org"', html)
        for url in ("javascript:alert", "data:text/html,x", "//example.org", "http://host", "\\host", "%0a", "x\tz", "https:///"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                pages.render(f"[bad]({url})")

    def test_math(self) -> None:
        html = pages.render(r"$\text{two words}$" + "\n\n" + r"$$\sum_{i=1}^n \frac{\sqrt{x}}{\alpha}\le y$$")
        self.assertIn("<mtext>two\u00a0words</mtext>", html)
        for tag in ("msubsup", "mfrac", "msqrt"):
            self.assertIn(f"<{tag}>", html)
        self.assertIn('aria-label="\\text{two words}"', html)
        for bad in (r"$\bad{x}$", "$x", "$$x$", "$x^$", "$x}$", r"$\frac{x}$", "$x^{2$", "$x^2^3$"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                pages.render(bad)

    def test_external(self) -> None:
        with TemporaryDirectory() as temp, patch.object(pages, "repo_metrics", side_effect=AssertionError):
            source = Path(temp) / "other.md"
            source.write_text("# Other\n\nBody", encoding="utf-8")
            args = ["--input-md", str(source), "--output-dir", temp]
            self.assertEqual(pages.main(args), 0)
            output = (Path(temp) / "index.html").read_text(encoding="utf-8")
            self.assertEqual(output, pages.render("# Other\n\nBody"))
            self.assertNotIn("<aside>", output)
            self.assertNotIn("github.com", output)
            self.assert_policy(output)
            for content in ("~~~", r"$\unknown$"):
                source.write_text(content, encoding="utf-8")
                with redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(pages.main(args), 2)
                self.assertIn("line 1", errors.getvalue())

    def test_counts(self) -> None:
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("how_to_rate.py", "scripts/a.py", "tests/helper.py", "lean/HowToRate.lean",
                         "lean/HowToRate/Sub/A.lean", "build/tests/test_bad.py", "lean/.lake/build/B.lean"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            self.assertEqual(pages.repo_metrics(root), {"python_files": 3, "lean_files": 2, "test_files": 0})
            (root / "tests/test_more.py").touch()
            self.assertEqual(pages.repo_metrics(root), {"python_files": 4, "lean_files": 2, "test_files": 1})


if __name__ == "__main__":
    unittest.main()
