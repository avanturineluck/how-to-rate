# SPDX-License-Identifier: MIT-0
"""Publication checks using the standard library only."""

import base64
import hashlib
import io
import importlib
import re
import unittest
from contextlib import redirect_stderr
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import unquote

# Discovery runs from the checkout. Load the script without requiring a package marker.
pages = importlib.import_module("scripts.build_pages")


class Surface(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_head = False
        self.policies: list[str] = []
        self.assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        fields = dict(attrs)
        if tag == "head":
            self.in_head = True
        if tag == "meta" and (fields.get("http-equiv") or "").lower() == "content-security-policy":
            if not self.in_head or self.assets:
                raise AssertionError("late policy")
            self.policies.append(fields.get("content") or "")
        if tag in ("style", "script"):
            self.assets.append(tag)
        if tag in ("link", "iframe", "img") or "src" in fields or "style" in fields:
            raise AssertionError("unexpected resource or inline style")

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False


class PublicationTests(unittest.TestCase):
    def assert_policy(self, html: str) -> None:
        surface = Surface()
        surface.feed(html)
        self.assertEqual(surface.assets, ["style", "script"])
        rules = [f"{rule} 'none'" for rule in ("default-src", "base-uri", "form-action", "object-src")]
        for tag in ("style", "script"):
            bodies = re.findall(f"<{tag}>(.*?)</{tag}>", html, re.S)
            self.assertEqual(len(bodies), 1)
            raw = hashlib.sha256(bodies[0].encode("utf-8")).digest()
            encoded = base64.b64encode(raw).decode("ascii")
            rules.append(f"{tag}-src 'sha256-{encoded}'")
        self.assertEqual(surface.policies, ["; ".join(rules)])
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
        titles = re.findall(r'<h([1-6]) id="([^"]+)" tabindex="-1">([^<]+)</h\1>', html)
        self.assertEqual(titles[0][2], "How to rate algorithmic progress")
        self.assertEqual([name for level, _, name in titles if level == "2"], [
            "Part I — The Shared Vision and Four Common Goals",
            "Part II — Six Core Concepts the Community Wants to Shine In",
            "Part III — How Narrow Measurement Sticks Drift into Micro-Golf",
            "Part IV — The Rating and Attribution Calculus in Service of the Vision",
        ])
        self.assertEqual([name for level, _, name in titles if level == "4"], [
            "shrincs.golf", "commit.golf", "recursion.fast", "hermite-svp",
            "doubly-efficient-pir", "ecdsafail-challenge", "consensus-fast-public",
        ])
        levels = "12" + "3" * 2 + "2" + "3" * 6 + "2" + "3" * 4 + "2" + "3" * 6 + "4" * 7 + "33"
        self.assertEqual([level for level, _, _ in titles], list(levels))
        self.assertEqual([name for level, _, name in titles if level == "3"], [
            "Machine-Checked Algorithmic Science",
            "Four common goals",
            "Structural and algebraic invention",
            "Model fidelity and security-boundary integrity",
            "Composable proof architecture",
            "Multi-regime trade-off mastery",
            "Asymptotic-to-finite scaling coherence",
            "Systems and hardware realization craft",
            "Contract and counter collapse",
            "Scalar products, fixed weights and ceiling cliffs",
            "Single-point and asymptotic-only collapse",
            "Quantization and summary collapse",
            "From six questions to six instruments",
            "Eligibility and exact frontiers",
            "Consumer budgets",
            "Attribution across a panel",
            "Reading Yukon manifests",
            "Seven case studies",
            "What the kernel checks",
            "Author checklist and reproducibility receipt",
        ])
        nav = html.split('<nav aria-label="Contents">')[1].split("</nav>")[0]
        self.assertEqual(html.count("<nav"), 1)
        self.assertIn('display="block"', html)
        self.assertIn('tabindex="-1"', html)
        self.assertIn('window.addEventListener("hashchange"', html)
        self.assertEqual([unquote(key) for key in re.findall(r'href="#([^"]+)"', nav)],
                         [key for level, key, _ in titles if level != "4"])
        groups = re.findall(r"<li><a [^>]+>Part [^<]+</a><ul>(.*?)</ul></li>", nav, re.S)
        self.assertEqual([group.count("<li>") for group in groups], [2, 6, 4, 8])
        self.assertLess(html.index("</main>"), html.index("<aside>"))
        for token in ("position:sticky", "width > 64rem", ":focus-visible", "overflow:auto", "target.focus()"):
            self.assertIn(token, html)
        for part in ("<math ", "<table>", "<main>", "Python files", "decodeURIComponent", "catch", "hashchange"):
            self.assertIn(part, html)

    def test_contents(self) -> None:
        html = pages.render("### A\n## A\n### A\n#### A\n# A\n### A")
        nav = html.split('<nav aria-label="Contents">')[1].split("</nav>")[0]
        self.assertEqual(nav, '<ul><li><a href="#a">A</a></li><li><a href="#a-2">A</a>'
                         '<ul><li><a href="#a-3">A</a></li></ul></li><li><a href="#a-5">A</a></li>'
                         '<li><a href="#a-6">A</a></li></ul>')

    def test_quotes(self) -> None:
        source = "Lead\n> *one* `two`\n> # <tag> $x$\n\n> > three\nEnd\n```span```\n~~~\n> literal\n~~~"
        html = pages.render(source)
        self.assertEqual(pages.headings(source), [])
        self.assertIn("<p>Lead</p>", html)
        self.assertIn("<p> &gt; empty</p>", pages.render(" > empty"))
        self.assertEqual(html.count("<blockquote>"), 2)
        self.assertIn("<blockquote><p><em>one</em> <code>two</code></p><p># &lt;tag&gt; <math ", html)
        self.assertIn("</math></p></blockquote>", html)
        self.assertIn("<blockquote><p>&gt; three</p></blockquote>", html)
        self.assertIn("<p>End\n<code>span</code></p>", html)
        self.assertIn("<pre><code>&gt; literal</code></pre>", html)
        self.assertIn("<p><code>x</code></p>", pages.render("```x```"))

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
            with patch.object(pages, "BOOK", source):
                self.assertEqual(pages.main([*args[:-2], "--out-dir", temp]), 0)
                self.assertEqual((Path(temp) / "index.html").read_text(encoding="utf-8"), output)
            for content in ("~~~", r"$\unknown$"):
                source.write_text(content, encoding="utf-8")
                with redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(pages.main(args), 2)
                self.assertIn("line 1", errors.getvalue())

    def test_symlinks(self) -> None:
        with TemporaryDirectory() as temp:
            root = Path(temp)
            fixture = root / "fixture"
            fixture.mkdir()
            ordinary = fixture / "test_real.py"
            ordinary.touch()
            (root / "how_to_rate.py").symlink_to(ordinary)
            for folder in ("scripts", "tests"):
                directory = root / folder
                directory.symlink_to(fixture, target_is_directory=True)
                self.assertEqual(pages.repo_metrics(root)["python_files"], 0)
                directory.unlink()
                directory.mkdir()
                (directory / "test_link.py").symlink_to(ordinary)
            self.assertEqual(pages.repo_metrics(root), {"python_files": 0, "lean_files": 0, "test_files": 0})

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
