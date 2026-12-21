"""Check standalone Python examples in Markdown without executing them."""

import argparse
import ast
import json
import re
import symtable
import sys
from pathlib import Path

IMPORTS = {
    name: "import " + name
    for name in [
        "argparse",
        "asyncio",
        "base64",
        "collections",
        "csv",
        "dataclasses",
        "functools",
        "hashlib",
        "httpx",
        "io",
        "itertools",
        "json",
        "logging",
        "math",
        "os",
        "pathlib",
        "pickle",
        "random",
        "re",
        "requests",
        "shutil",
        "sqlite3",
        "subprocess",
        "sys",
        "tempfile",
        "threading",
        "time",
        "torch",
        "traceback",
        "typing",
        "uuid",
        "warnings",
        "yaml",
    ]
}
IMPORTS.update(
    {
        "np": "import numpy as np",
        "pd": "import pandas as pd",
        "nn": "import torch.nn as nn",
        "plt": "import matplotlib.pyplot as plt",
        "Path": "from pathlib import Path",
        "Image": "from PIL import Image",
        "dataclass": "from dataclasses import dataclass",
        "BytesIO": "from io import BytesIO",
        "StringIO": "from io import StringIO",
    }
)
OPEN = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
QUOTE = re.compile(r"^ {0,3}> ?(.*)$")
SKIP = {".git", ".venv", "venv", "node_modules", "build", "dist", "__pycache__"}


def blocks(text):
    """Yield closed Python fences at top level or in one explicit blockquote."""
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        number = index
        quoted = QUOTE.match(line)
        opening = quoted.group(1) if quoted else line
        match = OPEN.match(opening)
        if not match:
            continue
        indent, fence, info = match.groups()
        if fence[0] == "`" and "`" in info:
            continue
        end = re.compile(r"^ {0,3}" + fence[0] + f"{{{len(fence)},}}" + r"[ \t]*$")
        body = []
        while index < len(lines):
            raw = lines[index]
            if quoted:
                continued = QUOTE.match(raw)
                # Leave the first line outside the quote for the outer loop.
                if not continued:
                    break
                raw = continued.group(1)
            index += 1
            if end.match(raw):
                if info.strip().lower().split()[:1] in (
                    ["python"],
                    ["py"],
                    ["python3"],
                ):
                    yield number + 1, "\n".join(body)
                break
            body.append(raw[min(len(indent), len(raw) - len(raw.lstrip(" "))) :])


def references(table):
    for symbol in table.get_symbols():
        if symbol.is_global() and symbol.is_referenced():
            yield symbol.get_name()
    for child in table.get_children():
        yield from references(child)


def scan(text, path="<text>", ignore=()):
    for start, code in blocks(text):
        try:
            tree = ast.parse(code)
            root = symtable.symtable(code, str(path), "exec")
        except (SyntaxError, ValueError):
            continue
        if any(isinstance(n, ast.alias) and n.name == "*" for n in ast.walk(tree)):
            continue
        defined = {
            s.get_name()
            for s in root.get_symbols()
            if s.is_assigned() or s.is_imported() or s.is_namespace()
        }
        missing = set(references(root)).intersection(IMPORTS) - defined - set(ignore)
        for node in sorted(
            (
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
            ),
            key=lambda n: n.lineno,
        ):
            if node.id in missing:
                missing.remove(node.id)
                yield {
                    "path": str(path),
                    "line": start + node.lineno - 1,
                    "name": node.id,
                    "suggestion": IMPORTS[node.id],
                }


def documents(path):
    if not path.is_dir():
        yield path
        return
    for item in sorted(path.iterdir()):
        if item.name in SKIP or item.is_symlink():
            continue
        if item.is_dir():
            yield from documents(item)
        elif item.suffix.lower() in {".md", ".mdx"}:
            yield item


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--ignore", action="append", default=[], metavar="NAME")
    parser.add_argument("--json", action="store_true", help="emit a JSON array")
    args = parser.parse_args(argv)
    try:
        results = [
            hit
            for path in dict.fromkeys(p for base in args.paths for p in documents(base))
            for hit in scan(path.read_text(encoding="utf-8-sig"), path, args.ignore)
        ]
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for hit in results:
            print("{path}:{line}: {name} may need `{suggestion}`".format(**hit))
    return int(bool(results))


if __name__ == "__main__":
    sys.exit(main())
