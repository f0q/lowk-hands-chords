#!/usr/bin/env python3
"""Prints the PDFs and builds the two zips. Run after build_amxd.py and make_docs.py.

  docs/tutorial.pdf, docs/songbook.pdf, docs/windows-test.pdf   printed with headless Chrome
  site/HandChords.zip                  the download: a HandChords/ folder with the device, page, vendor/, licence and PDFs
  test/HandChords-Windows-test.zip     the same folder plus the test checklist
"""
import os, subprocess, tempfile, zipfile, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

for pdf, src in (("tutorial.pdf", "tutorial.print.html"), ("songbook.pdf", "songbook.print.html"), ("windows-test.pdf", "windows-test.html")):
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([CHROME, "--headless=new", "--user-data-dir=" + prof, "--no-pdf-header-footer",
                        f"--print-to-pdf={ROOT}/docs/{pdf}", "file://" + urllib.parse.quote(f"{ROOT}/docs/{src}")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("printed docs/" + pdf)

files = [("device/Hand Chords.amxd", "HandChords/Hand Chords.amxd"), ("device/handchords.html", "HandChords/handchords.html"),
         ("LICENSE.md", "HandChords/LICENSE.md"), ("docs/tutorial.pdf", "HandChords/Hand Chords Tutorial.pdf"),
         ("docs/songbook.pdf", "HandChords/Hand Chords Songbook.pdf")]
for d, _, names in os.walk(f"{ROOT}/device/vendor"):
    for n in sorted(names):
        if n == ".DS_Store": continue
        rel = os.path.relpath(os.path.join(d, n), f"{ROOT}/device")
        files.append(("device/" + rel, "HandChords/" + rel))

def build(out, extra=()):
    with zipfile.ZipFile(f"{ROOT}/{out}", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for src, name in list(files) + list(extra):
            z.write(f"{ROOT}/{src}", name)
    print("wrote", out, os.path.getsize(f"{ROOT}/{out}"), "bytes")

build("site/HandChords.zip")
build("test/HandChords-Windows-test.zip", [("docs/windows-test.pdf", "Windows test.pdf")])
