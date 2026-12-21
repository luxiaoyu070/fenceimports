# fenceimports

检查 Markdown 和 MDX 文档里的 Python 示例有没有漏写常用导入。只需要 Python 3.10 或更新版本，无需安装第三方依赖。工具不会运行示例代码，也不会下载模型。

[English](README.md) · [参与开发](CONTRIBUTING.md)

## 用法

下载 [fenceimports.py](https://raw.githubusercontent.com/luxiaoyu070/fenceimports/main/fenceimports.py)，放到项目目录运行。

```sh
python fenceimports.py README.md docs/
python fenceimports.py --json docs/
python fenceimports.py --ignore torch --ignore np docs/tutorial.md
```

例如 [MiniCPM 的推理示例](https://github.com/OpenBMB/MiniCPM/pull/405)使用了 `torch.bfloat16`。如果读者直接复制推理部分，未导入 `torch` 就会报错。工具会给出文件、行号和建议。

```text
guide.md:3: torch may need `import torch`
```

每个代码块独立检查。若示例有共用的初始化代码，可用 `--ignore` 排除已定义的名字。退出码 `0` 表示无提示，`1` 表示有待检查的导入，`2` 表示参数或文件错误。

支持单层引用中的 Python 示例。开头、正文和结束行都要带 `>`，报告中的行号对应原文件。

只检查内置列表中的常用名字。语法不完整、带星号导入、未闭合或嵌套引用中的代码块会跳过。工具不判断执行顺序或条件分支，也不检查依赖包是否安装。局部和全局混用同一名字时，请结合上下文核对行号。

运行 `python -m unittest -v` 执行测试。初版实现与测试使用 OpenAI Codex 编写。
