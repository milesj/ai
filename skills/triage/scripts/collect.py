#!/usr/bin/env python3
"""Collect the open issues and pull requests of a GitHub repository for triage.

Usage: collect.py [--repo [HOST/]OWNER/REPO] [--only issues|prs] [--queue LABEL,LABEL]
                  [--out DIR] [NUMBER ...]

Writes one Markdown file for each item to a new temporary directory, and prints an index.
Only reads from GitHub. Needs the GitHub CLI (gh), signed in.

--queue names the labels that an earlier triage put on items, which fills the "queue" column:
  new      has none of those labels
  queued   has one, and nobody has added anything since
  changed  has one, but there is a newer comment, review or commit
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

SHARED = """
number title url body createdAt updatedAt authorAssociation author { login __typename }
labels(first: 30) { nodes { name } }
milestone { title }
assignees(first: 5) { nodes { login } }
reactions { totalCount }
comments(last: 100) { totalCount nodes { body createdAt authorAssociation author { login __typename } } }
timelineItems(last: 100, itemTypes: [LABELED_EVENT, CROSS_REFERENCED_EVENT]) { nodes {
  __typename
  ... on LabeledEvent { createdAt label { name } }
  ... on CrossReferencedEvent { source {
    __typename
    ... on PullRequest { number title state url repository { nameWithOwner } }
    ... on Issue { number title state url repository { nameWithOwner } }
  } }
} }
"""
ISSUE = SHARED + """
closedByPullRequestsReferences(first: 10, includeClosedPrs: true) { nodes { number title state url repository { nameWithOwner } } }
"""
PULL = SHARED + """
isDraft mergeable mergeStateStatus reviewDecision additions deletions changedFiles baseRefName headRefName headRefOid isCrossRepository
closingIssuesReferences(first: 10) { nodes { number title state url repository { nameWithOwner } } }
files(first: 60) { nodes { path additions deletions } }
reviews(last: 30) { nodes { state body submittedAt authorAssociation author { login __typename } } }
commits(last: 1) { nodes { commit { committedDate statusCheckRollup { state contexts(first: 100) { nodes {
  __typename
  ... on CheckRun { name conclusion status }
  ... on StatusContext { context state }
} } } } } }
"""
TEAM = {"OWNER", "MEMBER", "COLLABORATOR"}
KEEP = 20  # lines kept at each end of a long code block


def die(message):
    sys.exit(f"error: {message}")


def gh(*args, ok_to_fail=False):
    try:
        result = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        die("the GitHub CLI (gh) is required: https://cli.github.com")
    if result.returncode and not ok_to_fail:
        die(result.stderr.strip() or f"gh {args[0]} failed")
    return None if result.returncode else result.stdout


def graphql(host, query, **variables):
    args = ["api", "graphql", "--hostname", host, "-f", f"query={query}"]
    for name, value in variables.items():
        if value is not None:
            args += ["-F" if isinstance(value, int) else "-f", f"{name}={value}"]
    return json.loads(gh(*args))["data"]["repository"]


def fetch_open(host, owner, repo, field, selection):
    query = (
        "query($owner: String!, $repo: String!, $after: String) { repository(owner: $owner, name: $repo) { items: "
        f"{field}(states: OPEN, first: 20, after: $after, orderBy: {{field: CREATED_AT, direction: DESC}}) "
        f"{{ pageInfo {{ hasNextPage endCursor }} nodes {{ {selection} }} }} }} }}"
    )
    items, after = [], None
    while True:
        page = graphql(host, query, owner=owner, repo=repo, after=after)["items"]
        items += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return items
        after = page["pageInfo"]["endCursor"]


def fetch_one(host, owner, repo, number):
    query = (
        "query($owner: String!, $repo: String!, $number: Int!) { repository(owner: $owner, name: $repo) { "
        "item: issueOrPullRequest(number: $number) { __typename "
        f"... on Issue {{ state {ISSUE} }} ... on PullRequest {{ prState: state {PULL} }} }} }} }}"
    )
    return graphql(host, query, owner=owner, repo=repo, number=number)["item"]


def nodes(item, field):
    return [n for n in (item.get(field) or {}).get("nodes", []) if n]


def login(entry):
    return (entry.get("author") or {}).get("login") or "ghost"


def is_bot(entry):
    return (entry.get("author") or {}).get("__typename") == "Bot"


def role(entry):
    if is_bot(entry):
        return "bot"
    return "team" if entry["authorAssociation"] in TEAM else entry["authorAssociation"].lower().replace("_", " ")


def shorten(text):
    """Cut the middle out of long code blocks, which are mostly pasted logs."""
    lines, block, fence = [], [], None
    for line in text.replace("\r", "").split("\n") + [None]:
        opening = re.match(r"\s*(`{3,}|~{3,})", line or "")
        if fence is None:
            if line is not None:
                lines.append(line)
            if opening:
                fence = opening.group(1)
            continue
        closing = line is None or (opening and opening.group(1).startswith(fence) and line.strip() == opening.group(1))
        if not closing:
            block.append(line)
            continue
        if len(block) > KEEP * 2 + 10:
            block = block[:KEEP] + [f"[{len(block) - KEEP * 2} lines left out]"] + block[-KEEP:]
        lines += [one if len(one) <= 500 else one[:500] + " [line cut]" for one in block]
        if line is not None:
            lines.append(line)
        block, fence = [], None
    return lines


def quote(text):
    # Quoted, so that nothing inside a comment can pass itself off as part of this file,
    # such as a made-up comment from a maintainer.
    return "\n".join(f"> {line}" for line in shorten(text or "(empty)"))


def one_line(text, limit=90):
    text = re.sub(r"\s+", " ", text or "").replace("|", "/").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def checks(item):
    commits = nodes(item, "commits")
    rollup = commits[0]["commit"]["statusCheckRollup"] if commits else None
    if not rollup:
        return "not run", []
    failed, pending, passed = [], 0, 0
    for context in nodes(rollup, "contexts"):
        name = context.get("name") or context.get("context")
        result = context.get("conclusion") or context.get("state") or ""
        if result in ("SUCCESS", "NEUTRAL", "SKIPPED"):
            passed += 1
        elif result in ("", "PENDING", "EXPECTED"):
            pending += 1
        else:
            failed.append(name)
    if failed:
        return f"{len(failed)} failed", failed
    return (f"{pending} running" if pending else "passed"), []


def activity(item):
    """Everything people added, oldest first: comments, reviews, and the last commit."""
    entries = [(c["createdAt"], c) for c in nodes(item, "comments")]
    entries += [(r["submittedAt"], r) for r in nodes(item, "reviews") if r.get("submittedAt")]
    return sorted(((when, entry) for when, entry in entries if not is_bot(entry)), key=lambda e: e[0])


def queue_state(item, queue):
    if not {label["name"].lower() for label in nodes(item, "labels")} & queue:
        return "new"
    labelled = max(
        (e["createdAt"] for e in nodes(item, "timelineItems")
         if e["__typename"] == "LabeledEvent" and e["label"]["name"].lower() in queue),
        default="",
    )
    latest = [when for when, _ in activity(item)]
    latest += [c["commit"]["committedDate"] for c in nodes(item, "commits")]
    return "changed" if latest and max(latest) > labelled else "queued"


def links(item, slug):
    found = {}
    for other in nodes(item, "closedByPullRequestsReferences"):
        found[other["url"]] = ("closed by", other)
    for other in nodes(item, "closingIssuesReferences"):
        found[other["url"]] = ("closes", other)
    for event in nodes(item, "timelineItems"):
        other = event.get("source")
        if other and other.get("url"):
            found.setdefault(other["url"], ("mentioned by", other))
    result = []
    for relation, other in found.values():
        where = other["repository"]["nameWithOwner"]
        kind = "PR" if "/pull/" in other["url"] else "issue"
        result.append((relation, f"{'' if where == slug else where}#{other['number']}", kind, other))
    return result


def write(item, kind, slug, folder, waiting):
    number = item["number"]
    lines = [f"# {kind} #{number}: {one_line(item['title'], 300)}", "", item["url"], ""]
    facts = [
        ("Author", f"{login(item)} ({role(item)})"),
        ("Opened", item["createdAt"][:10]),
        ("Labels", ", ".join(label["name"] for label in nodes(item, "labels")) or "none"),
        ("Milestone", (item.get("milestone") or {}).get("title")),
        ("Assigned", ", ".join(a["login"] for a in nodes(item, "assignees"))),
        ("Reactions", item["reactions"]["totalCount"] or None),
    ]
    if item.get("state") and item["state"] != "OPEN":
        facts.append(("State", item["state"].lower()))
    if kind == "PR":
        state, failed = checks(item)
        committed = nodes(item, "commits")
        facts += [
            ("State", "draft" if item["isDraft"] else (item.get("prState") or "open").lower()),
            ("Branch", f"{item['headRefName']} into {item['baseRefName']}{' (from a fork)' if item['isCrossRepository'] else ''}"),
            ("Size", f"+{item['additions']} -{item['deletions']} in {item['changedFiles']} files"),
            ("Mergeable", f"{item['mergeable'].lower()}, merge state {item['mergeStateStatus'].lower()}"),
            ("Review", (item["reviewDecision"] or "none").lower().replace("_", " ")),
            ("Checks", "waiting for a maintainer to approve the run" if waiting else state + (f": {', '.join(failed[:10])}" if failed else "")),
            ("Last commit", committed[0]["commit"]["committedDate"][:10] if committed else None),
        ]
    lines += [f"- {name}: {value}" for name, value in facts if value]
    related = links(item, slug)
    if related:
        lines += ["", "## Linked", ""]
        lines += [f"- {relation} {kind_} {ref} ({other['state'].lower()}): {one_line(other['title'], 120)}" for relation, ref, kind_, other in related]
    lines += ["", "## Description", "", quote(item["body"])]
    if kind == "PR":
        lines += ["", "## Files", ""] + [f"- {f['path']} +{f['additions']} -{f['deletions']}" for f in nodes(item, "files")]
        if item["changedFiles"] > len(nodes(item, "files")):
            lines.append(f"- and {item['changedFiles'] - len(nodes(item, 'files'))} more")
    entries = [(c["createdAt"], "Comment", c) for c in nodes(item, "comments")]
    entries += [(r["submittedAt"], f"Review ({r['state'].lower().replace('_', ' ')})", r) for r in nodes(item, "reviews") if r.get("submittedAt")]
    missing = item["comments"]["totalCount"] - len(nodes(item, "comments"))
    if missing > 0:
        lines += ["", f"({missing} older comments left out)"]
    for when, what, entry in sorted(entries, key=lambda e: e[0]):
        lines += ["", f"## {what} by {login(entry)} ({role(entry)}), {when[:10]}", "", quote(entry["body"])]
    path = os.path.join(folder, f"{'pr' if kind == 'PR' else 'issue'}-{number}.md")
    with open(path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    return path


def row(item, kind, slug, queue, waiting, now):
    age = (now - datetime.fromisoformat(item["createdAt"].replace("Z", "+00:00"))).days
    people = activity(item)
    when, who = people[-1] if people else (item["createdAt"], item)
    silent = (now - datetime.fromisoformat(when.replace("Z", "+00:00"))).days
    last = f"{login(who)} ({role(who)}) {silent}d ago" + ("" if people or role(item) == "team" else ", no reply yet")
    related = [
        f"{relation + ' ' if relation != 'mentioned by' else ''}{kind_} {ref} {other['state'].lower()}"
        for relation, ref, kind_, other in links(item, slug)
    ]
    cells = [f"#{item['number']}", one_line(item["title"]), f"{login(item)} ({role(item)})", f"{age}d",
             ", ".join(label["name"] for label in nodes(item, "labels")) or "-",
             ", ".join(a["login"] for a in nodes(item, "assignees")) or "-",
             str(item["comments"]["totalCount"]), str(item["reactions"]["totalCount"]), last,
             ", ".join(related[:4]) + (f", +{len(related) - 4}" if len(related) > 4 else "") or "-"]
    if kind == "PR":
        state = [
            "draft" if item["isDraft"] else None,
            f"checks {'need approval' if waiting else checks(item)[0]}",
            {"CONFLICTING": "conflicts", "UNKNOWN": "mergeable unknown"}.get(item["mergeable"])
            or {"BLOCKED": "blocked", "BEHIND": "behind its base"}.get(item["mergeStateStatus"]),
            (item["reviewDecision"] or "").lower().replace("_", " ") or None,
            f"+{item['additions']}-{item['deletions']}",
        ]
        cells.append(", ".join(s for s in state if s))
    if queue:
        cells.append(queue_state(item, queue))
    return "| " + " | ".join(cells) + " |"


def broken_workflows(host, slug, branch):
    """Workflows whose latest finished run on the default branch failed, such as a scheduled job nobody watches."""
    out = gh("api", "--hostname", host,
             f"repos/{slug}/actions/runs?branch={branch}&status=completed&exclude_pull_requests=true&per_page=100",
             "--jq", "[.workflow_runs[] | {name, conclusion, event, run_started_at, html_url, workflow_id}]", ok_to_fail=True)
    seen = {}
    for run in json.loads(out or "[]"):
        if run["event"] not in ("pull_request", "pull_request_target") and run["conclusion"] not in ("cancelled", "skipped"):
            seen.setdefault(run["workflow_id"], []).append(run)
    for runs in seen.values():
        if runs[0]["conclusion"] in ("success", "neutral"):
            continue
        streak = next((i for i, run in enumerate(runs) if run["conclusion"] == "success"), len(runs))
        more = "" if streak < len(runs) else " or more"
        yield f"- {runs[0]['name']}: last {streak}{more} failed, since {runs[streak - 1]['run_started_at'][:10]} ({runs[0]['event']}) {runs[0]['html_url']}"


def main():
    parser = argparse.ArgumentParser(description="Collect open issues and pull requests for triage.")
    parser.add_argument("--repo")
    parser.add_argument("--only", choices=["issues", "prs"])
    parser.add_argument("--queue", default="")
    parser.add_argument("--out")
    parser.add_argument("numbers", nargs="*")
    args = parser.parse_args()

    url = gh("repo", "view", *([args.repo] if args.repo else []), "--json", "url", "--jq", ".url").strip()
    match = re.match(r"^https?://([^/]+)/([^/]+)/([^/]+?)/?$", url)
    if not match:
        die(f"could not read the repository from {url}")
    host, owner, repo = match.groups()
    slug = f"{owner}/{repo}"
    queue = {label.strip().lower() for label in args.queue.split(",") if label.strip()}

    issues, pulls = [], []
    if args.numbers:
        for number in args.numbers:
            if not re.fullmatch(r"#?\d+", number):
                die(f"expected an issue or pull request number, got: {number}")
            item = fetch_one(host, owner, repo, int(number.lstrip("#")))
            (pulls if item["__typename"] == "PullRequest" else issues).append(item)
    else:
        if args.only != "prs":
            issues = fetch_open(host, owner, repo, "issues", ISSUE)
        if args.only != "issues":
            pulls = fetch_open(host, owner, repo, "pullRequests", PULL)

    # Workflows of first-time contributors wait for a maintainer, which looks like "no checks".
    waiting = set()
    if pulls:
        runs = gh("api", "--hostname", host, f"repos/{slug}/actions/runs?status=action_required&per_page=100",
                  "--jq", ".workflow_runs[].head_sha", ok_to_fail=True)
        waiting = set((runs or "").split())

    folder = args.out or tempfile.mkdtemp(prefix="triage.")
    os.makedirs(folder, exist_ok=True)
    now = datetime.now(timezone.utc)
    print(f"repo:   {slug}\ndir:    {folder}\nme:     {(gh('api', '--hostname', host, 'user', '--jq', '.login', ok_to_fail=True) or 'unknown').strip()}")
    can = gh("api", "--hostname", host, f"repos/{slug}", "--jq", ".permissions.triage", ok_to_fail=True)
    print(f"triage: {'yes' if (can or '').strip() == 'true' else 'no'} (may label and close)")
    for kind, items, extra in (("issue", issues, ""), ("PR", pulls, " state |")):
        if not items:
            continue
        size = 0
        rows = []
        for item in items:
            held = kind == "PR" and item["headRefOid"] in waiting
            size += os.path.getsize(write(item, kind, slug, folder, held))
            rows.append(row(item, kind, slug, queue, held, now))
        print(f"\n{'Issues' if kind == 'issue' else 'Pull requests'}: {len(items)}, about {size // 4000}k tokens in full\n")
        head = f"| # | title | author | age | labels | assigned | comments | reactions | last person | linked |{extra}{' queue |' if queue else ''}"
        print(head + "\n" + "|" + "---|" * (head.count("|") - 1) + "\n" + "\n".join(rows))
    if not issues and not pulls:
        print("\nNothing is open.")
    if not args.numbers:
        branch = gh("api", "--hostname", host, f"repos/{slug}", "--jq", ".default_branch").strip()
        broken = list(broken_workflows(host, slug, branch))
        if broken:
            print(f"\nWorkflows failing on {branch}:\n" + "\n".join(broken))


if __name__ == "__main__":
    main()
