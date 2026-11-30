"""Automated WCAG 2 A/AA scan with axe-core on every page.

axe covers the rules hand-written checks used to approximate: image alt text,
form labels, button and link names, colour contrast, and more.
"""

from axe_playwright_python.sync_playwright import Axe

FAILING_IMPACTS = {"critical", "serious"}


def _describe(violations: list[dict]) -> str:
    lines = []
    for violation in violations:
        targets = ", ".join(" ".join(node["target"]) for node in violation["nodes"][:5])
        lines.append(f"[{violation['impact']}] {violation['id']}: {violation['help']} -> {targets}")
    return "\n".join(lines)


def test_has_no_serious_wcag_violations(any_page, page):
    results = Axe().run(
        page,
        options={
            "runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa"]},
            "resultTypes": ["violations"],
        },
    )
    violations = [v for v in results.response["violations"] if v["impact"] in FAILING_IMPACTS]

    assert not violations, "\n" + _describe(violations)
