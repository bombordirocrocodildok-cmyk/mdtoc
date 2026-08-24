import argparse
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
TOC_START = "<!-- TOC -->"
TOC_END = "<!-- /TOC -->"


def slugify(text: str) -> str:
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    return re.sub(r"\s+", "-", slug)


def extract_headings(lines: list[str]) -> list[tuple[int, str]]:
    headings = []
    fence_char = ""
    in_fence = False
    for line in lines:
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = marker
            elif marker == fence_char:
                in_fence = False
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            headings.append((len(match.group(1)), match.group(2).strip()))
    return headings


def build_toc(headings: list[tuple[int, str]], max_depth: int = 6) -> str:
    seen: dict[str, int] = {}
    lines = []
    for level, title in headings:
        if level > max_depth:
            continue
        anchor = slugify(title)
        count = seen.get(anchor, 0)
        seen[anchor] = count + 1
        if count:
            anchor = f"{anchor}-{count}"
        lines.append(f"{'  ' * (level - 1)}- [{title}](#{anchor})")
    return "\n".join(lines)


def render_document(text: str, max_depth: int = 6) -> str:
    lines = text.splitlines()
    toc_body = build_toc(extract_headings(lines), max_depth)
    toc_block = [TOC_START, toc_body, TOC_END]

    start = end = None
    for i, line in enumerate(lines):
        if line.strip() == TOC_START and start is None:
            start = i
        elif line.strip() == TOC_END and start is not None:
            end = i
            break

    if start is not None and end is not None:
        new_lines = lines[:start] + toc_block + lines[end + 1:]
    else:
        idx = next((i for i, l in enumerate(lines) if l.startswith("# ")), 0)
        new_lines = lines[: idx + 1] + [""] + toc_block + [""] + lines[idx + 1:]

    return "\n".join(new_lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mdtoc",
        description="Generate a GitHub-style table of contents for a Markdown file.",
    )
    parser.add_argument("file", type=Path, help="path to a Markdown file")
    parser.add_argument(
        "-i", "--insert",
        action="store_true",
        help="write the TOC back into the file (between <!-- TOC --> markers)",
    )
    parser.add_argument(
        "-d", "--max-depth",
        type=int,
        default=6,
        choices=range(1, 7),
        metavar="1-6",
        help="maximum heading depth to include (default: 6)",
    )
    args = parser.parse_args(argv)

    try:
        text = args.file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.file}: {exc}", file=sys.stderr)
        return 1

    result = render_document(text, args.max_depth)

    if args.insert:
        args.file.write_text(result, encoding="utf-8")
    else:
        print(build_toc(extract_headings(text.splitlines()), args.max_depth))
    return 0


if __name__ == "__main__":
    sys.exit(main())
