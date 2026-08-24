# mdtoc

A CLI utility that generates a Table of Contents for Markdown files with GitHub-style anchors. Handy for READMEs, documentation, and wikis.

## Features

- Parses headings `#` through `######`
- Ignores headings inside code blocks
- Anchors are GitHub-compatible (including duplicates: `#heading`, `#heading-1`)
- Updates the TOC between `<!-- TOC -->` and `<!-- /TOC -->` markers — safe to re-run
- Zero dependencies: Python 3.10+ standard library only

## Installation

Copy `mdtoc.py` into your project or clone the repository:

```bash
git clone https://github.com/bombordirocrocodildok-cmyk/mdtoc.git
```

## Usage

Print the TOC to the terminal:

```bash
python mdtoc.py README.md
```

Insert or update the TOC directly in the file:

```bash
python mdtoc.py README.md --insert
```

Limit heading depth:

```bash
python mdtoc.py README.md -d 2
```

## Example

For a file:

```markdown
# My Project

## Installation

## Usage

### Arguments
```

the result:

```markdown
- [My Project](#my-project)
  - [Installation](#installation)
  - [Usage](#usage)
    - [Arguments](#arguments)
```

## Tests

```bash
python -m unittest test_mdtoc -v
```

## License

MIT
