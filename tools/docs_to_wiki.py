"""Usage: tools/docs_to_wiki.py wiki [path-to-lib_pico_usb_ip_staging]

Turn lib_pico_usb docs into wiki pages: page names without .md, links
between converted pages kept as wiki links, every other relative link
pointed at the file on GitHub. The H1 is dropped: the wiki shows the page
name as the title."""
import os, re, sys

SRC = sys.argv[2] if len(sys.argv) > 2 else "../lib_pico_usb_ip_staging"
BLOB = "https://github.com/Serialcomms/lib_pico_usb_ip_staging/blob/main/"
PAGES = {"docs/USING.md": "Using", "docs/HOST_WINDOWS.md": "Host-Windows", "docs/DESIGN.md": "Design",
         "docs/TIMING.md": "Timing"}
OUT = sys.argv[1]
FENCE = re.compile(r"^\s*(```|~~~)")

def relink(match, here):
    text, target = match.group(1), match.group(2)
    if re.match(r"^(https?:|mailto:|#)", target):
        return match.group(0)
    path, _, frag = target.partition("#")
    dest = os.path.normpath(os.path.join(os.path.dirname(here), path))
    if dest in PAGES:
        new = PAGES[dest]
    else:
        new = BLOB + dest
    return f"[{text}]({new}{'#' + frag if frag else ''})"

def convert(here):
    out, in_fence, dropped_h1 = [], False, False
    for line in open(os.path.join(SRC, here)).read().split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
        if not in_fence:
            if not dropped_h1 and line.startswith("# "):
                dropped_h1 = True
                continue
            line = re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", lambda m: relink(m, here), line)
        out.append(line)
    return "\n".join(out).lstrip("\n")

def sections(here):
    """(title, anchor) for each ## heading, as GitHub makes anchors"""
    found, in_fence = [], False
    for line in open(os.path.join(SRC, here)):
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence and line.startswith("## "):
            title = line[3:].strip()
            anchor = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
            found.append((title, anchor))
    return found

def contents(here):
    """A numbered list of the page's ## sections, for pages without one"""
    items = [f"{n}. [{t}](#{a})" for n, (t, a) in enumerate(sections(here), 1)]
    return "Contents:\n\n" + "\n".join(items) + "\n\n"

for here, page in PAGES.items():
    text = convert(here)
    if "\nContents:\n" not in "\n" + text:
        text = contents(here) + text
    open(f"{OUT}/{page}.md", "w").write(text)

open(f"{OUT}/_Footer.md", "w").write(" · ".join(
    ["[Home](Home)"] + [f"[{p.replace('-', ' ')}]({p})" for p in PAGES.values()]) + "\n")

side = ["**[Home](Home)**", ""]
for here, page in PAGES.items():
    side.append(f"**[{page.replace('-', ' ')}]({page})**")
    side += [f"* [{t}]({page}#{a})" for t, a in sections(here)]
    side.append("")
open(f"{OUT}/_Sidebar.md", "w").write("\n".join(side))

open(f"{OUT}/Home.md", "w").write("""A trial of lib_pico_usb's documents as a wiki, to see how it reads on a
tablet. The pages are generated from `docs/` in lib_pico_usb_ip_staging;
the sidebar lists them and their sections.

* [Using](Using): adding the library to a project, the class APIs, configuration
* [Host Windows](Host-Windows): Windows hosts, and recovering from cached driver failures
* [Design](Design): how the stack is built
* [Timing](Timing): packets in a frame, and the hand-over to the async workers
""")
