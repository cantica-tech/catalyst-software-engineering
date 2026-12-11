#!/usr/bin/env python3
"""Module 5.0.0 migration (kernel 0.134.0): extract each requirement's functional requirements as `FR-` entities.

For every `REQ-` whose `## Functional requirements` section holds functional requirements (as `### ` subsections or
as top-level list items), this creates one `FR-` per functional requirement and at least one `TEST-` per `FR-`, and
rewrites the section as one line per `FR-` (`Rules-of-Rules.md` rr-SE-006):

- An `FR-` takes its title, source rules, description and acceptance criteria from the requirement. Its state follows
  the requirement's: `Draft` while it is `Draft` or `Proposed`, `Specified` while `Vetted` or `Active`, `Verified`
  once `Completed` when tests it names are all `Passing` (else `Specified`, its tests still to write), `Dropped` once
  `Abandoned`.
- A `TEST-` the requirement already named (in its `Tests` field, or by ID in a functional requirement's text) is
  attached to the `FR-` it was named under, or to every `FR-` of the requirement when it was named for the whole
  requirement; its `Requirements` row goes (renamed `Functional requirements` on a test older than 5.0.0, which has
  no such row, before it is linked). Every other `FR-` gets one `Draft` `TEST-` planned from its acceptance
  criteria, grounded like the requirement.
- The requirement's own `Tests` row goes; its `Functional requirements` row is filled by catalyst's back-references.

Everything is written through the deployment's own catalyst (`<criterion>/bin/catalyst.pyz`, run in-process), so IDs,
signatures, indexes, back-references and the journal are catalyst's; the few edits catalyst has no verb for (a row the
type no longer declares, a state set without a move) are journaled with `catalyst journal append`.

Run it from the project's root. Without `--apply` it only says what it would do. It skips a requirement already
migrated (its section lists every `FR-` its `Functional requirements` names) and one whose section is still the
unfilled template, so a second run changes nothing. A requirement a run left half-way is finished by the next one: it
reuses the requirement's `FR-`s already made (by title), and the tests and links they already hold.

    python3 <criterion>/modules/software-engineering/migrations/0.134.0/extract_functional_requirements.py [--apply]
        [--only REQ-...] [--as <you>] [--pyz <catalyst.pyz>]
"""

from __future__ import annotations

import argparse
import contextlib
import io
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

#: The requirement's state -> its functional requirements' state.
FR_STATE = {
    "Draft": "Draft",
    "Proposed": "Draft",
    "Vetted": "Specified",
    "Active": "Specified",
    "Completed": "Verified",
    "Abandoned": "Dropped",
}
#: The section's text in the requirement template, which is not a functional requirement.
TEMPLATE_MARKERS = ("<short title>", "List the requirements in a structured way")
#: The labelled items of a 4.x functional requirement subsection.
LABELS = (
    "Source rule(s)",
    "Application area",
    "Description",
    "Acceptance criteria",
    "Tests",
)
ID = r"(?:[a-z]+-)?[A-Z]+-\d{6}-[A-Za-z0-9]{8}"  # a rule ID has a lowercase prefix: `br-AUTH-000001-…`
COMMAND = "/sync-framework"
INTENT = "software-engineering 5.0.0: each functional requirement becomes an FR- entity with its tests (rr-SE-006)"


@dataclass
class Functional:
    """One functional requirement read from a requirement's section."""

    title: str
    source: list[str] = field(default_factory=list)
    description: str = ""
    criteria: str = ""
    tests: list[str] = field(default_factory=list)  # TEST- IDs named in its text


@dataclass
class Requirement:
    """A requirement to migrate: its file, ID, state, grounding, intro text and functional requirements."""

    path: Path
    id: str
    status: str
    targets: list[str]
    domain: str
    tests: list[str]
    intro: str
    functional: list[Functional]


# --- reading -------------------------------------------------------------------------------------------------------


def field_value(text: str, name: str) -> str:
    """The value of `| **<name>** | ... |` in an artifact's field table, or ''."""
    m = re.search(rf"^\|\s*\*\*{re.escape(name)}\*\*\s*\|(.*)\|\s*$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def ids_in(value: str, prefix: str | None = None) -> list[str]:
    """The entity IDs a text names, in order, once each (only those of `prefix` when given)."""
    found = re.findall(ID if prefix is None else rf"{prefix}-\d{{6}}-[A-Za-z0-9]{{8}}", value)
    return list(dict.fromkeys(found))


def section(text: str, heading: str) -> tuple[int, int] | None:
    """The span of `## <heading>`'s body (after its heading line, up to the next `## ` or the end)."""
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n", text, re.MULTILINE)
    if not m:
        return None
    nxt = re.search(r"^## ", text[m.end() :], re.MULTILINE)
    return m.end(), m.end() + (nxt.start() if nxt else len(text) - m.end())


def clean_title(raw: str) -> str:
    """A functional requirement's title: its heading or lead, without a numbering prefix, at most 100 characters."""
    t = re.sub(
        r"^(Requirement\s+\d+\s*[—\u2013:-]\s*|FR-?\d+\s*[:.—\u2013-]\s*|\d+[.)]\s*)",
        "",
        " ".join(raw.split()),  # a wrapped heading or lead reads as one line
        flags=re.IGNORECASE,
    )
    t = t.strip().strip("*").strip().rstrip(".:;,").strip()
    if len(t) > 100:
        cut = t[:100].rsplit(" ", 1)[0].rstrip(",;:")
        if cut.count("`") % 2:  # never leave a code span open
            cut = cut[: cut.rfind("`")].rstrip(" ,;:(")
        t = cut + "…"
    if t[:1].islower() and t.split(" ", 1)[0].isalpha():
        t = t[0].upper() + t[1:]
    return t or "Functional requirement"


def labelled(body: str) -> dict[str, str]:
    """A 4.x subsection's `- **<label>**: ...` items, each with its indented continuation lines."""
    out: dict[str, str] = {}
    pattern = re.compile(r"^- \*\*([^*]+)\*\*\s*:?(.*(?:\n(?:[ \t]+.*|[ \t]*(?=\n)))*)", re.MULTILINE)
    for m in pattern.finditer(body):
        label = m.group(1).strip()
        if label in LABELS:
            out[label] = m.group(2).strip("\n").rstrip()
    return out


def from_subsection(heading: str, body: str) -> Functional:
    """A functional requirement written as a `### ` subsection."""
    items = labelled(body)
    f = Functional(title=clean_title(heading))
    for label in ("Source rule(s)", "Application area"):
        if label in items:
            f.source.append(f"- **{label}**: {items[label].strip()}")
    rest = body
    for label in items:  # what is not a labelled item stays the description
        rest = re.sub(
            rf"^- \*\*{re.escape(label)}\*\*\s*:?.*(?:\n(?:[ \t]+.*|[ \t]*(?=\n)))*",
            "",
            rest,
            count=1,
            flags=re.MULTILINE,
        )
    parts = [items.get("Description", "").strip(), rest.strip()]
    f.description = "\n\n".join(p for p in parts if p) or f.title + "."
    if items.get("Acceptance criteria", "").strip():
        f.criteria = dedent(items["Acceptance criteria"])
    f.tests = ids_in(items.get("Tests", "") + "\n" + body, "TEST")
    return f


def from_item(item: str) -> Functional:
    """A functional requirement written as a top-level list item."""
    text = re.sub(r"^(\d+[.)]|[-*])\s+", "", item.strip())
    text = re.sub(r"^(FR-?\d+|Requirement\s+\d+)\s*[:.—\u2013-]\s*", "", text, flags=re.IGNORECASE)
    lead = re.match(r"\*\*(.+?)\*\*\s*(.*)", text, re.DOTALL)
    if lead:
        title, rest = lead.group(1), lead.group(2)
    else:
        sentence = re.split(r"(?<=[.;])\s", " ".join(text.split()), maxsplit=1)[0]
        title, rest = sentence, text
    f = Functional(title=clean_title(title), description=dedent(rest) or text)
    f.tests = ids_in(text, "TEST")
    return f


def dedent(text: str) -> str:
    """Text with its common leading indentation removed."""
    lines = text.strip("\n").split("\n")
    indents = [len(x) - len(x.lstrip()) for x in lines if x.strip()]
    pad = min(indents) if indents else 0
    return "\n".join(x[pad:] for x in lines).strip()


def read_section(body: str) -> tuple[str, list[Functional]]:
    """The section's intro (what comes before its first functional requirement) and its functional requirements."""
    subs = list(re.finditer(r"^### (.+)$", body, re.MULTILINE))
    if subs:
        intro = body[: subs[0].start()]
        found = []
        for i, m in enumerate(subs):
            end = subs[i + 1].start() if i + 1 < len(subs) else len(body)
            found.append(from_subsection(m.group(1), body[m.end() : end]))
        return intro, found
    items = list(re.finditer(r"^(\d+[.)]|[-*])\s+", body, re.MULTILINE))
    if items:
        intro = body[: items[0].start()]
        found = []
        for i, m in enumerate(items):
            end = items[i + 1].start() if i + 1 < len(items) else len(body)
            found.append(from_item(body[m.start() : end]))
        return intro, found
    text = body.strip()
    return "", [from_item(text)] if text else []


def read_requirement(path: Path) -> Requirement | None:
    """The requirement at `path`, or None when it has nothing to migrate."""
    text = path.read_text(encoding="utf-8")
    req_id = (ids_in(field_value(text, "ID"), "REQ") or [None])[0]
    span = section(text, "Functional requirements")
    if not req_id or not span:
        return None
    body = text[span[0] : span[1]]
    named = ids_in(field_value(text, "Functional requirements"), "FR")
    if named and all(f"- `{fr}`" in body for fr in named):
        return None  # already migrated: its section lists every FR it has (a half-way run's FR is not listed yet)
    if any(marker in body for marker in TEMPLATE_MARKERS) or not body.strip():
        return None  # the unfilled template
    if re.fullmatch(r"\s*(- `FR-[^\n]*\n?\s*)+", body):
        return None
    intro, functional = read_section(body)
    if not functional:
        return None
    intro = "\n".join(x for x in intro.strip().split("\n")).strip()
    return Requirement(
        path=path,
        id=req_id,
        status=field_value(text, "Status").strip("` "),
        targets=re.findall(r"`([^`]+)`", field_value(text, "Targets")),
        domain=field_value(text, "Domain").strip("` ").split(",")[0].strip("` "),
        tests=ids_in(field_value(text, "Tests"), "TEST"),
        intro=intro,
        functional=functional,
    )


# --- writing -------------------------------------------------------------------------------------------------------


class Catalyst:
    """The deployment's own catalyst, run in-process."""

    def __init__(self, pyz: Path, as_user: str | None):
        sys.path.insert(0, str(pyz))
        from catalyst.__main__ import main  # type: ignore[import-not-found]

        self._main = main
        self.as_user = as_user

    def run(self, *args: str) -> tuple[int, str, str]:
        """Run `catalyst <args>`; its exit code, stdout and stderr."""
        out, err = io.StringIO(), io.StringIO()
        signed = args[0] in (
            "new",
            "edit",
            "link",
            "journal",
            "status",
        )  # the verbs that take `--as`
        argv = list(args) + (["--as", self.as_user] if self.as_user and signed else [])
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = self._main(argv)
            except SystemExit as exc:  # argparse
                code = exc.code if isinstance(exc.code, int) else 1
        return int(code or 0), out.getvalue(), err.getvalue()

    def must(self, *args: str) -> str:
        """Run it and return its stdout, or raise with its error."""
        code, out, err = self.run(*args)
        if code != 0:
            raise RuntimeError(f"catalyst {' '.join(args[:3])}…: {(err or out).strip().splitlines()[-1:] or code}")
        return out

    def new(self, prefix: str, title: str, fields: dict[str, str], command: str) -> tuple[str, Path]:
        """Create an entity; its ID and file."""
        args = [
            "new",
            prefix,
            "--title",
            title,
            "--command",
            command,
            "--tier",
            "feature",
            "--intent",
            INTENT,
        ]
        for k, v in fields.items():
            args += ["--field", f"{k}={v}"]
        ent, path = self.must(*args).split()[:2]  # its first line: the ID and the file
        return ent, Path(path)

    def sections(self, ent: str, values: dict[str, str]) -> None:
        """Write an entity's sections."""
        args = [
            "edit",
            ent,
            "--intent",
            INTENT,
            "--command",
            COMMAND,
            "--tier",
            "feature",
        ]
        for k, v in values.items():
            args += ["--section", f"{k}={v}"]
        self.must(*args)


def set_status(path: Path, state: str) -> bool:
    """Set the `Status` row of an entity's file without a move (the migration's record, journaled by the caller)."""
    text = path.read_text(encoding="utf-8")
    new = re.sub(
        r"^(\|\s*\*\*Status\*\*\s*\|).*\|\s*$",
        rf"\g<1> {state} |",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


def drop_row(path: Path, name: str) -> bool:
    """Remove the `| **<name>** | ... |` row of an entity's file."""
    text = path.read_text(encoding="utf-8")
    new = re.sub(
        rf"^\|\s*\*\*{re.escape(name)}\*\*\s*\|.*\|\s*\n",
        "",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


def find_entity(criterion: Path, ent: str) -> Path | None:
    """The file of entity `ent` in the criterion."""
    number = ent.rsplit("-", 1)[0]
    for p in criterion.rglob(f"{number}-*.md"):
        if "templates" not in p.parts:
            return p
    return None


def rename_row(path: Path, old: str, new: str) -> bool:
    """Rename the `| **<old>** | ... |` row of an entity's file to an empty `<new>` row, unless it has `<new>`."""
    text = path.read_text(encoding="utf-8")
    if re.search(rf"^\|\s*\*\*{re.escape(new)}\*\*\s*\|", text, flags=re.MULTILINE):
        return False
    changed = re.sub(
        rf"^\|\s*\*\*{re.escape(old)}\*\*\s*\|.*\|\s*$",
        f"| **{new}** | *(none yet)* |",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if changed != text:
        path.write_text(changed, encoding="utf-8")
    return changed != text


def existing_frs(criterion: Path, req_id: str) -> dict[str, tuple[str, Path]]:
    """The `FR-`s of requirement `req_id` already made (by a run that stopped half-way), by title."""
    found: dict[str, tuple[str, Path]] = {}
    for p in sorted((criterion / "functional-requirements").glob("FR-*.md")):
        text = p.read_text(encoding="utf-8")
        if req_id not in field_value(text, "Requirement"):
            continue
        head = re.match(r"#\s*`(FR-\d+-\w+)`\s*—\s*(.*)", text)
        if head:
            found.setdefault(head.group(2).strip(), (head.group(1), p))
    return found


def has_sections(path: Path, values: dict[str, str]) -> bool:
    """Whether the entity at `path` already holds each of these sections with exactly this text."""
    text = path.read_text(encoding="utf-8")
    spans = {k: section(text, k) for k in values}
    return all((s := spans[k]) is not None and text[s[0] : s[1]].strip() == v.strip() for k, v in values.items())


def tests_of(criterion: Path, fr_id: str) -> list[str]:
    """The `TEST-`s whose `Functional requirements` already name `fr_id`."""
    found = []
    for p in sorted((criterion / "tests").glob("TEST-*.md")):
        text = p.read_text(encoding="utf-8")
        if fr_id in field_value(text, "Functional requirements"):
            found += ids_in(field_value(text, "ID"), "TEST")[:1]
    return found


def test_passing(criterion: Path, test: str) -> bool:
    """Whether test `test` is `Passing`, the TEST type's closed state."""
    path = find_entity(criterion, test)
    return path is not None and field_value(path.read_text(encoding="utf-8"), "Status") == "Passing"


def fr_state(criterion: Path, req_status: str, tests: list[str]) -> str:
    """A functional requirement's state: its requirement's (`FR_STATE`), except that a completed requirement's FR is
    `Verified` only when tests already verify it, all `Passing` (its guard); otherwise it is `Specified`, its tests
    still to write."""
    state = FR_STATE.get(req_status, "Draft")
    if state == "Verified" and not (tests and all(test_passing(criterion, x) for x in tests)):
        return "Specified"
    return state


def migrate(cat: Catalyst, criterion: Path, req: Requirement, apply: bool) -> list[str]:
    """Migrate one requirement; what it did (or would do), one line each."""
    lines = [f"{req.id} ({req.status or '?'}): {len(req.functional)} functional requirement(s)"]
    named = {t for f in req.functional for t in f.tests}
    whole = [t for t in req.tests if t not in named]  # tests named for the whole requirement
    touched: list[Path] = []
    made: list[tuple[str, str]] = []
    earlier = existing_frs(criterion, req.id)  # a run that stopped half-way: reuse, never duplicate
    for f in req.functional:
        tests = list(dict.fromkeys(f.tests + whole))
        state = fr_state(criterion, req.status, tests)
        reused = earlier.pop(f.title, None)
        lines.append(
            f"  FR {f.title!r} [{state}]"
            + (f" (reuse {reused[0]})" if reused else "")
            + ": "
            + (f"attach {', '.join(tests)}" if tests else "plan one Draft TEST from its acceptance criteria")
        )
        if not apply:
            continue
        if reused:
            fr_id, fr_path = reused
        else:
            fr_id, fr_path = cat.new("FR", f.title, {"Requirement": req.id}, "/create-fr")
        sections = {
            "Source rules": "\n".join(f.source) or f"- **Source rule(s)**: those of `{req.id}`",
            "Description": f.description,
            "Acceptance criteria": f.criteria or f"- {f.title}, as its description says.",
        }
        if not reused or not has_sections(fr_path, sections):
            cat.sections(fr_id, sections)
        made.append((fr_id, f.title))
        held = tests_of(criterion, fr_id) if reused else []
        for t in tests:
            if t in held:
                continue
            p = find_entity(criterion, t)
            if p and rename_row(p, "Requirements", "Functional requirements"):
                # A test older than 5.0.0: its retired row becomes the one the link fills, journaled first so the
                # link's record chains from it.
                cat.must(
                    "journal",
                    "append",
                    "--command",
                    COMMAND,
                    "--action",
                    "update",
                    "--artifact",
                    t,
                    "--intent",
                    INTENT + ": the retired `Requirements` row becomes `Functional requirements`",
                    "--tier",
                    "feature",
                    "--file",
                    str(p),
                )
            cat.must(
                "link",
                t,
                "Functional requirements",
                fr_id,
                "--intent",
                INTENT,
                "--command",
                COMMAND,
            )
        if not tests and not held:
            fields = {
                "Targets": ",".join(req.targets),
                "Functional requirements": fr_id,
            }
            if req.domain:
                fields["Domain"] = req.domain
            title = clean_title(f"Verify: {f.title}")
            test_id, _ = cat.new("TEST", title, fields, "/create-test")
            cat.sections(
                test_id,
                {
                    "Description": f"Planned for `{fr_id}` ({req.id}) by the software-engineering 5.0.0 migration: "
                    "it checks the functional requirement's acceptance criteria.",
                    "Procedure": f.criteria or f"- Check that {f.title[0].lower() + f.title[1:]}.",
                    "Expected outcome": f"Every acceptance criterion of `{fr_id}` holds.",
                    "Actual outcome": "Not run yet: written and run once the requirement's steps are done.",
                },
            )
        if state != "Draft" and set_status(fr_path, state):
            touched.append(fr_path)
    if not apply:
        return lines
    for t in dict.fromkeys(list(named) + req.tests):
        p = find_entity(criterion, t)
        if p and drop_row(p, "Requirements"):
            touched.append(p)
    text = req.path.read_text(encoding="utf-8")
    span = section(text, "Functional requirements")
    if span:
        listing = "\n".join(f"- `{i}` — {title}" for i, title in made)
        body = (req.intro + "\n\n" if req.intro else "") + listing + "\n\n"
        req.path.write_text(text[: span[0]] + "\n" + body + text[span[1] :], encoding="utf-8")
    drop_row(req.path, "Tests")
    touched.append(req.path)
    args = [
        "journal",
        "append",
        "--command",
        COMMAND,
        "--action",
        "update",
        "--artifact",
        req.id,
    ]
    args += [
        "--intent",
        INTENT + ": the section lists them, states and test links moved",
        "--tier",
        "feature",
    ]
    for p in dict.fromkeys(touched):
        args += ["--file", str(p)]
    cat.must(*args)
    return lines


def main(argv: list[str] | None = None) -> int:
    here = Path(__file__).resolve()
    criterion_guess = here.parents[4] if len(here.parents) > 4 else Path.cwd()
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument(
        "--apply",
        action="store_true",
        help="make the changes (default: only say what it would do)",
    )
    ap.add_argument("--only", action="append", default=[], help="only this requirement (repeatable)")
    ap.add_argument("--as", dest="as_user", help="you, as logged in")
    ap.add_argument(
        "--criterion",
        type=Path,
        default=criterion_guess,
        help="the criterion (default: the one holding this script)",
    )
    ap.add_argument(
        "--pyz",
        type=Path,
        help="the catalyst to run (default: <criterion>/bin/catalyst.pyz)",
    )
    args = ap.parse_args(argv)
    criterion = args.criterion.resolve()
    pyz = (args.pyz or criterion / "bin" / "catalyst.pyz").resolve()
    if not pyz.exists():
        print(f"no catalyst at {pyz}: pass --pyz", file=sys.stderr)
        return 2
    cat = Catalyst(pyz, args.as_user)
    reqs = [r for p in sorted((criterion / "requirements").glob("REQ-*.md")) if (r := read_requirement(p))]
    if args.only:
        reqs = [r for r in reqs if r.id in args.only or r.id.rsplit("-", 1)[0] in args.only]
    failed = 0
    for r in reqs:
        try:
            print("\n".join(migrate(cat, criterion, r, args.apply)))
        # Report and go on: each requirement is journaled on its own.
        except Exception as exc:
            failed += 1
            print(f"{r.id}: FAILED: {exc}", file=sys.stderr)
    if args.apply and reqs:
        cat.must("index", "regen")  # the indexes show the states the migration set, journaled like any write
        indexes = [
            "functional-requirements/functional-requirements.md",
            "tests/tests.md",
            "requirements/requirements.md",
        ]
        files = [x for i in indexes if (criterion / i).exists() for x in ("--file", str(criterion / i))]
        cat.must(
            "journal",
            "append",
            "--command",
            COMMAND,
            "--action",
            "update",
            "--artifact",
            "indexes",
            "--intent",
            INTENT + ": the indexes regenerated",
            "--tier",
            "chore",
            "--allow-unchanged",
            *files,
        )
    fr_count = sum(len(r.functional) for r in reqs)
    verb = "migrated" if args.apply else "would migrate"
    print(f"\n{verb} {len(reqs) - failed} requirement(s), {fr_count} functional requirement(s); {failed} failed")
    if not args.apply:
        print("nothing written: re-run with --apply")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
