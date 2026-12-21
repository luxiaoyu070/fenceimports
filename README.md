# fenceimports

Catch missing imports in Python examples before readers paste them into a fresh interpreter.

A small, dependency-free checker for Markdown and MDX. Runs locally on Python 3.10+.
It parses each fenced block separately and never runs the example or imports its dependencies.

[简体中文](README.zh-CN.md) · [Contributing](CONTRIBUTING.md)

## Try it

Download [fenceimports.py](https://raw.githubusercontent.com/luxiaoyu070/fenceimports/main/fenceimports.py) into your project and run

```sh
python fenceimports.py README.md docs/
python fenceimports.py --json docs/
python fenceimports.py --ignore torch --ignore np docs/tutorial.md
```

For example, suppose `guide.md` starts with this block.

````markdown
```python
from transformers import AutoModel
model = AutoModel.from_pretrained(model_id, torch_dtype=torch.bfloat16)
```
````

```text
guide.md:3: torch may need `import torch`
```

Adding `import torch` clears the finding. The checker does not need PyTorch, a model download or a GPU.
This example comes from a real [MiniCPM documentation fix](https://github.com/OpenBMB/MiniCPM/pull/405).

## Using it in CI

Commit the script alongside your docs, then run `python fenceimports.py docs`.
Exit status is `0` for no findings, `1` for suggested imports and `2` for usage or input errors.
JSON output is an array of objects with `path`, `line` (one-based), `name` and `suggestion`.

## What gets checked

- Backtick and tilde blocks tagged `python`, `python3` or `py`. Longer outer fences can contain shorter example fences.
- One level of Markdown blockquotes. Prefix every line, including both fences, with `>`. Reports use line numbers from the original file.
- Common standard library names and aliases such as `Path`, `np`, `pd`, `plt` and `nn`. The full mapping is in `IMPORTS`.
- Function arguments, assignments and imports count as bindings. Identifiers outside the mapping are ignored.
- The Python parser and symbol table work on one block at a time. Use `--ignore NAME` for a name supplied by a shared setup cell.

The output is a review aid. It does not validate import order, conditional execution or whether a package is installed. If a name appears both locally and globally, the line may point to the first local use. Invalid Python, wildcard imports, nested blockquotes and unclosed fences are skipped. Files must be UTF-8.

## Development

Run `python -m unittest -v` from this directory. Contributions with a small reproducer are welcome.
The initial implementation and tests were written with OpenAI Codex.

[MIT license](LICENSE)
