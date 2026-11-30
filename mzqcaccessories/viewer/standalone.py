"""Build the mzQC viewer as one self-contained HTML file.

The viewer's source stays as separate files without a build step; this writes a
copy of ``index.html`` with the stylesheet and the scripts inlined, which can be
opened from disk or dropped onto any web host as a single file. The release
workflow attaches it to each GitHub release as ``mzqc-viewer.html``.

Usage: ``python -m mzqcaccessories.viewer.standalone [OUTPUT]`` (default ``mzqc-viewer.html``).
"""
import argparse
import re
from pathlib import Path

from mzqcaccessories.viewer import VIEWER_DIR

_STYLESHEET = re.compile(r'<link rel="stylesheet" href="([\w.-]+\.css)">')
_SCRIPT = re.compile(r'<script src="([\w.-]+\.js)"></script>')


def _read(name):
    text = (VIEWER_DIR / name).read_text(encoding="utf-8")
    # a literal end tag inside an inlined script or style would end it early
    if re.search(r"</(script|style)", text, re.IGNORECASE):
        raise ValueError(f"{name} contains a </script> or </style> sequence and cannot be inlined")
    return text


def build_standalone(version=None):
    """Return the viewer page with its stylesheet and scripts inlined.

    Parameters
    ----------
    version : str, optional
        pymzqc version to record in a ``generator`` meta tag; defaults to the
        installed package version.

    Returns
    -------
    str
        The complete HTML document.
    """
    if version is None:
        from mzqc.MZQCFile import get_version_string
        version = get_version_string()
    html = (VIEWER_DIR / "index.html").read_text(encoding="utf-8")
    html, n_css = _STYLESHEET.subn(lambda m: "<style>\n" + _read(m.group(1)) + "</style>", html)
    html, n_js = _SCRIPT.subn(lambda m: "<script>\n" + _read(m.group(1)) + "</script>", html)
    if (n_css, n_js) != (1, 3):
        raise ValueError(f"expected 1 stylesheet and 3 scripts in index.html, found {n_css} and {n_js}")
    return html.replace("<title>", f'<meta name="generator" content="pymzqc {version}">\n  <title>', 1)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the mzQC viewer as one self-contained HTML file.")
    parser.add_argument("output", nargs="?", default="mzqc-viewer.html", help="file to write (default: %(default)s)")
    parser.add_argument("--version", help="version recorded in the file (default: the installed pymzqc version)")
    args = parser.parse_args(argv)
    Path(args.output).write_text(build_standalone(args.version), encoding="utf-8")


if __name__ == "__main__":
    main()
