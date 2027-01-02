# Build the operator's manual

The earlier guide was distributed as a PDF. To preserve its artwork, examples and links, this edition uses the original 97 pages from the [1.6.1.3 release](https://github.com/BH-Studio/boarshead-ai/commit/f097539ff5b6ea3ea76bb4632df8c168812cd5a6) as its base. [build.py](build.py) revises the existing setup instructions, cover, contents, version references and pagination. The [installation guide](../INSTALLATION.md) supplies pages 98-104 and the [Windows client guide](../WINDOWS.md) supplies pages 105-108. Chapter 24 uses [Autonomous milestones](AUTONOMY.md) on pages 109-113. Each second-level heading starts a page. Keep the earlier supervised workflow and its links distinct from the combined approval path. The [quick start](../QUICKSTART.md) and [prompt library](../PROMPTS.md) accompany this edition.

Use a separate documentation environment with Python 3.12+, pypdf 6.21.4 and ReportLab 4.4.10. These dependencies are optional and stay outside the game overlay. Run from the distribution root in a checkout containing the base commit.

~~~powershell
python -B manual/build.py
~~~

For a shallow checkout supply the original PDF via `--base PATH`. The builder validates its digest. Use `--output PATH` to review a separate candidate. Output defaults to [the operator's manual](../BH-Codex-Harness-Manual.pdf). Keep each paragraph on one line, use fenced PowerShell blocks and end each added page with a short blockquote. Review cross-references, overflow checks and page counts when changing the layout.

Before shipping, run `python -B verify_release.py`. Use Poppler to render the manual outside the distribution and inspect the cover, changed instructions, page numbers, code wrapping and every new page. Check that the internal links and bookmarks still resolve.

~~~powershell
$proof = Join-Path $env:TEMP ('bh-manual-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $proof | Out-Null
pdftoppm -png -scale-to 1100 BH-Codex-Harness-Manual.pdf (Join-Path $proof 'page')
~~~
