# markdown-link-check

Find broken relative links and images in your Markdown docs, fully offline,
with `file:line` output and a CI-friendly exit code. Zero dependencies,
Python 3.9+.

Renaming a file silently breaks every doc that linked to it. Network link
checkers are slow and flaky in CI; this only checks what your repo controls:
relative targets, resolved from the file that references them.

## Try it in 1 minute

```bash
python3 markdown_link_check.py examples/docs
# examples/docs/README.md:3: broken link -> missing.md
# checked 2 files, 1 broken links   (exit code 1)
```

## Usage

```bash
python3 markdown_link_check.py README.md docs/
```

External URLs, `mailto:`, pure anchors, fenced code blocks, and inline code
are ignored. Link titles and `#anchors` on real files are handled.

In CI:

```yaml
- run: python3 markdown_link_check.py .
```

## Tests

```bash
python3 -m unittest -v
```

MIT licensed.
