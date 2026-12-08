"""The shared Markdown front matter parser for site sources."""
import re


def parse_front(text, *, unique_keys=()):
    m = re.match(r"^---\n(.*?)\n---[ \t]*(?:\n|$)(.*)$", text, re.S)
    if not m:
        raise ValueError("no front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k, sep, v = line.partition(":")
        if not sep:
            raise ValueError("bad front matter line: %r" % line)
        k, v = k.strip(), v.strip()
        if k in unique_keys and k in meta:
            raise ValueError("duplicate front matter key: %s" % k)
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        meta[k] = v
    return meta, m.group(2).strip("\n")
