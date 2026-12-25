"""Guard: the deploy workflow and scripts/check.sh must exclude the exact same paths.

check.sh step 5 runs the kit geocheck over a "repo root minus sources" assembly that is meant to be
byte-for-byte what .github/workflows/deploy.yml uploads to Pages. If the two rsync --exclude lists drift
apart, the gate validates a different set of pages than we actually publish (a file excluded from the
deploy would still be judged, or vice versa). This test fails loudly on any difference.
"""
import re
import unittest

from helpers import REPO

EXCLUDE = re.compile(r"--exclude=(?:'([^']*)'|\"([^\"]*)\")")


def _join_continuations(text):
    return text.replace("\\\n", " ")


def _rsync_commands(text):
    return [ln for ln in _join_continuations(text).splitlines() if "rsync " in ln]


def _publish_assembly_excludes(text):
    """The one rsync command that assembles the published site.

    It is the only rsync that excludes the repo-root sources, so .github is a stable marker
    (the stamp rsync only excludes .git). Deliberately not keyed on any path we are comparing, so
    dropping a path from either side still yields a set difference instead of a "not found".
    """
    found = []
    for cmd in _rsync_commands(text):
        ex = {a or b for a, b in EXCLUDE.findall(cmd)}
        if ".github" in ex:
            found.append(ex)
    if len(found) != 1:
        raise AssertionError("expected exactly one publish-assembly rsync (excluding .github), found %d" % len(found))
    return found[0]


class ExcludeParity(unittest.TestCase):
    def test_deploy_and_check_share_the_same_excludes(self):
        deploy = (REPO / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
        check = (REPO / "scripts" / "check.sh").read_text(encoding="utf-8")
        d = _publish_assembly_excludes(deploy)
        c = _publish_assembly_excludes(check)
        self.assertEqual(d, c, "exclude lists differ: only deploy=%s  only check=%s" % (sorted(d - c), sorted(c - d)))
        self.assertGreater(len(d), 0)


if __name__ == "__main__":
    unittest.main()
