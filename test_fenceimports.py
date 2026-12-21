import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from fenceimports import main, scan


def check(code):
    return [r["name"] for r in scan("```python\n" + code + "\n```")]


class Examples(unittest.TestCase):
    def test_locations(self):
        (hit,) = scan("Title\n\n~~~py title\n\nPath('a')\nPath('b')\n~~~~")
        self.assertEqual(
            (hit["line"], hit["suggestion"]), (5, "from pathlib import Path")
        )

    def test_nested_access(self):
        self.assertEqual(check("def f():\n    return np.zeros(3)"), ["np"])

    def test_aliases(self):
        self.assertEqual(check("import numpy as np\nnp.zeros(3)"), [])

    def test_local_shadow(self):
        self.assertEqual(check("def f(os):\n    return os.name"), [])

    def test_class(self):
        self.assertEqual(check("class Net(nn.Module): pass"), ["nn"])

    def test_no_execution(self):
        self.assertEqual(check("raise SystemExit()\njson.loads(text)"), ["json"])

    def test_independent(self):
        self.assertEqual(check("import os\n```\n```py\nos.getcwd()"), ["os"])

    def test_outer_fence(self):
        self.assertEqual(list(scan("````md\n```py\nos.getcwd()\n```\n````")), [])

    def test_blockquote_fence(self):
        (hit,) = scan("> Example\n> ```python\n> np.zeros(3)\n> ```")
        self.assertEqual(
            (hit["line"], hit["name"], hit["suggestion"]),
            (3, "np", "import numpy as np"),
        )

    def test_blockquote_without_space(self):
        (hit,) = scan(">```py\n>os.getcwd()\n>```")
        self.assertEqual((hit["line"], hit["name"]), (2, "os"))

    def test_outer_fence_protects_blockquote(self):
        self.assertEqual(list(scan("````md\n> ```py\n> os.getcwd()\n> ```\n````")), [])

    def test_nested_blockquote_is_not_one_level(self):
        self.assertEqual(list(scan(">> ```py\n>> os.getcwd()\n>> ```")), [])

    def test_unclosed_quote_preserves_next_fence(self):
        text = "> ~~~py\n> pd.DataFrame()\n~~~python\nPath('a')\n~~~"
        (hit,) = scan(text)
        self.assertEqual((hit["line"], hit["name"]), (4, "Path"))

    def test_quoted_outer_fence_protects_inner_example(self):
        text = "> ~~~~markdown\n> ~~~py\n> os.getcwd()\n> ~~~\n> ~~~~"
        self.assertEqual(list(scan(text)), [])

    def test_incomplete(self):
        self.assertEqual(check("torch.tensor("), [])
        self.assertEqual(list(scan("~~~python\nos.getcwd()")), [])

    def test_directory(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "demo.mdx"
            path.write_text("```python3\nos.getcwd()\n```", encoding="utf8")
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([d, str(path), "--json"]), 1)
                self.assertEqual(json.loads(out.getvalue())[0]["line"], 2)
                self.assertEqual(main([d, "--ignore", "os"]), 0)


if __name__ == "__main__":
    unittest.main()
