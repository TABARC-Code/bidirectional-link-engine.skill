"""Tests for scripts/link_audit.py. Run: python3 -I -m unittest discover -s tests"""
from pathlib import Path
import json
import pathlib
import sys
import tempfile
import subprocess
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import link_audit as la  # noqa: E402

OUT = """### > {t}

**Sends:** {s}
**Action for target:** {a}
**Feedback loop:** {f}
"""
IN = """### < {t}

**Receives:** {s}
**Action here:** {a}
**Feedback loop:** {f}
"""
GOOD = dict(s="beat-by-beat severity ratings with repair routing", a="Cross-reference beats against the arc stage map",
            f="none")


def out(t, **kw):
    return OUT.format(t=t, **{**GOOD, **kw})


def inn(t, **kw):
    return IN.format(t=t, **{**GOOD, **kw})


class Tree:
    def __init__(self, files):
        self.root = pathlib.Path(tempfile.mkdtemp())
        for rel, text in files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")


def kinds(report):
    return sorted((f["severity"], f["kind"]) for f in report["findings"])


class Parsing(unittest.TestCase):
    def test_blocks_are_found_with_fields(self):
        blocks = la.parse_blocks(out("b/x"), "a/SKILL.md")
        self.assertEqual(len(blocks), 1)
        b = blocks[0]
        self.assertEqual((b.direction, b.target), (">", "b/x"))
        self.assertEqual(b.fields["sends"], GOOD["s"])
        self.assertEqual(b.line, 1)

    def test_fenced_examples_are_ignored(self):
        text = "Intro\n\n```markdown\n" + out("ghost") + "```\n\n~~~\n" + inn("ghost2") + "~~~\n"
        self.assertEqual(la.parse_blocks(text, "a/SKILL.md"), [])

    def test_block_ends_at_next_heading(self):
        text = out("b") + "\n## Next\n\n**Sends:** leaked\n"
        self.assertEqual(la.parse_blocks(text, "f")[0].fields["sends"], GOOD["s"])

    def test_multiline_field_value_is_joined(self):
        text = "### > b\n\n**Sends:** first line\n  second line\n**Action for target:** x do it now\n**Feedback loop:** none\n"
        self.assertEqual(la.parse_blocks(text, "f")[0].fields["sends"], "first line second line")

    def test_inline_code_in_heading_target_is_stripped(self):
        self.assertEqual(la.parse_blocks("### > `b/x`\n", "f")[0].target, "b/x")


class Matching(unittest.TestCase):
    def test_clean_pair_passes(self):
        t = Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": out("a")})
        r = la.audit(t.root)
        self.assertEqual(r["findings"], [])
        self.assertEqual((r["checked"], r["passed"], r["failed"]), (2, 2, 0))

    def test_forward_without_back_is_critical(self):
        t = Tree({"a/SKILL.md": "# a\n", "b/SKILL.md": out("a")})
        r = la.audit(t.root)
        self.assertEqual(kinds(r), [("critical", "no-backlink")])
        self.assertEqual(r["findings"][0]["file"], "b/SKILL.md")

    def test_back_without_forward_is_critical(self):
        t = Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": "# b\n"})
        self.assertEqual(kinds(la.audit(t.root)), [("critical", "no-forward")])

    def test_dangling_target_is_critical(self):
        t = Tree({"a/SKILL.md": out("ghost")})
        self.assertEqual(kinds(la.audit(t.root)), [("critical", "dangling")])

    def test_subskill_targets_resolve_to_the_subskill_file(self):
        t = Tree({"a/SKILL.md": out("b/mapper"),
                  "b/SKILL.md": "# b\n", "b/subskills/mapper.md": inn("a")})
        self.assertEqual(la.audit(t.root)["findings"], [])

    def test_missing_subskill_is_dangling(self):
        t = Tree({"a/SKILL.md": out("b/nope"), "b/SKILL.md": inn("a")})
        self.assertIn(("critical", "dangling"), kinds(la.audit(t.root)))

    def test_skill_level_target_is_satisfied_by_any_file_in_that_skill(self):
        t = Tree({"a/SKILL.md": out("b"), "b/SKILL.md": "# b\n", "b/subskills/x.md": inn("a")})
        self.assertEqual(la.audit(t.root)["findings"], [])

    def test_a_wrong_direction_does_not_count_as_a_match(self):
        t = Tree({"a/SKILL.md": out("b"), "b/SKILL.md": out("a")})
        self.assertEqual(kinds(la.audit(t.root)), [("critical", "no-backlink"), ("critical", "no-backlink")])

    def test_each_direction_needs_its_own_pair(self):
        t = Tree({"a/SKILL.md": inn("b") + "\n" + out("b"), "b/SKILL.md": inn("a") + "\n" + out("a")})
        self.assertEqual(la.audit(t.root)["findings"], [])


class Fields(unittest.TestCase):
    def pair(self, **kw):
        return Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": out("a", **kw)})

    def test_placeholder_is_high(self):
        for bad in ("TBD", "TODO", "[fill in]", "", "tbd."):
            r = la.audit(self.pair(s=bad).root)
            self.assertIn(("high", "placeholder"), kinds(r), bad)

    def test_vague_is_medium(self):
        r = la.audit(self.pair(s="data").root)
        self.assertEqual(kinds(r), [("medium", "vague")])
        r = la.audit(self.pair(a="use as needed").root)
        self.assertEqual(kinds(r), [("medium", "vague")])

    def test_feedback_none_is_fine_and_missing_is_high(self):
        self.assertEqual(la.audit(self.pair(f="none").root)["findings"], [])
        self.assertIn(("high", "placeholder"), kinds(la.audit(self.pair(f="").root)))

    def test_feedback_loop_must_name_a_trigger(self):
        r = la.audit(self.pair(f="as needed").root)
        self.assertEqual(kinds(r), [("medium", "vague")])

    def test_missing_field_line_is_high(self):
        t = Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": "### > a\n\n**Sends:** beat ratings with routing\n"})
        r = la.audit(t.root)
        self.assertEqual(sum(1 for f in r["findings"] if f["kind"] == "missing-field"), 2)


class Placement(unittest.TestCase):
    def test_outbound_before_inbound_is_low(self):
        t = Tree({"a/SKILL.md": out("b") + "\n" + inn("c"),
                  "b/SKILL.md": inn("a"), "c/SKILL.md": out("a")})
        self.assertIn(("low", "order"), kinds(la.audit(t.root)))

    def test_alphabetical_order_inside_a_group(self):
        t = Tree({"a/SKILL.md": inn("c") + "\n" + inn("b"),
                  "b/SKILL.md": out("a"), "c/SKILL.md": out("a")})
        self.assertIn(("low", "order"), kinds(la.audit(t.root)))

    def test_correct_order_is_quiet(self):
        t = Tree({"a/SKILL.md": inn("b") + "\n" + inn("c") + "\n" + out("d"),
                  "b/SKILL.md": out("a"), "c/SKILL.md": out("a"), "d/SKILL.md": inn("a")})
        self.assertEqual(la.audit(t.root)["findings"], [])

    def test_duplicate_block_is_flagged(self):
        t = Tree({"a/SKILL.md": inn("b") + "\n" + inn("b"), "b/SKILL.md": out("a")})
        self.assertIn(("medium", "duplicate"), kinds(la.audit(t.root)))


class Mentions(unittest.TestCase):
    def test_prose_mention_without_contract_is_low_only_when_asked(self):
        t = Tree({"a/SKILL.md": "See also b for more.\n", "b/SKILL.md": "# b\n"})
        self.assertEqual(la.audit(t.root)["findings"], [])
        r = la.audit(t.root, mentions=True)
        self.assertEqual(kinds(r), [("low", "mention-only")])

    def test_own_name_is_not_a_mention(self):
        t = Tree({"a/SKILL.md": "# a\nThe a skill. a a a.\n", "b/SKILL.md": "# b\n"})
        self.assertEqual(la.audit(t.root, mentions=True)["findings"], [])


class Orphans(unittest.TestCase):
    def test_skill_with_no_links_is_reported(self):
        t = Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": out("a"), "z/SKILL.md": "# z\n"})
        self.assertEqual(la.audit(t.root)["orphans"], ["z"])


class BlastRadius(unittest.TestCase):
    def test_lists_contract_and_prose_references(self):
        t = Tree({"a/SKILL.md": inn("b") + "\nb is lovely.\n", "b/SKILL.md": out("a"),
                  "c/SKILL.md": "Unrelated.\n"})
        r = la.blast_radius(t.root, "b")
        self.assertEqual(sorted(r["contracts"]), ["a/SKILL.md"])
        self.assertEqual(sorted(r["prose"]), ["a/SKILL.md"])
        self.assertEqual(r["own_files"], ["b/SKILL.md"])


class External(unittest.TestCase):
    def test_declared_external_targets_are_not_dangling_but_are_listed(self):
        t = Tree({"a/SKILL.md": out("kaizen")})
        r = la.audit(t.root, external={"kaizen"})
        self.assertEqual(r["findings"], [])
        self.assertEqual(r["external"], ["kaizen"])

    def test_undeclared_stays_dangling(self):
        t = Tree({"a/SKILL.md": out("kaizen")})
        self.assertEqual(kinds(la.audit(t.root, external={"other"})), [("critical", "dangling")])

    def test_cli_flag(self):
        t = Tree({"a/SKILL.md": out("kaizen")})
        self.assertEqual(la.main([str(t.root), "--external", "kaizen,skill-builder"]), 0)


class Cli(unittest.TestCase):
    def test_exit_codes_and_json(self):
        good = Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": out("a")})
        bad = Tree({"a/SKILL.md": "# a\n", "b/SKILL.md": out("a")})
        self.assertEqual(la.main([str(good.root)]), 0)
        self.assertEqual(la.main([str(bad.root)]), 1)
        self.assertEqual(la.main([str(good.root / "nope")]), 2)

    def test_json_output_parses(self):
        import contextlib
        import io
        t = Tree({"a/SKILL.md": inn("b"), "b/SKILL.md": out("a")})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            la.main([str(t.root), "--json"])
        self.assertEqual(json.loads(buf.getvalue())["failed"], 0)


class DotPath(unittest.TestCase):
    def test_single_skill_given_as_dot_still_checks_its_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            skill = Path(d) / "alpha"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                "### > beta\n**Sends:** draft outline and open questions\n"
                "**Action for target:** check the outline against the structure rules\n"
                "**Feedback loop:** send back whatever fails with the reason\n", encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "scripts" / "link_audit.py"
            r = subprocess.run([sys.executable, "-I", str(script), ".", "--external", "beta", "--json"],
                               cwd=skill, capture_output=True, text=True)
            self.assertEqual(json.loads(r.stdout)["checked"], 1, r.stdout)


if __name__ == "__main__":
    unittest.main()
