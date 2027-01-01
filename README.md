# AI

Skills and agents for AI coding tools. They cover triaging, planning, building, reviewing, auditing, debugging and documenting code, and they keep plans, specs and decisions in the repository, where people and agents can find them later.

- [`skills`](skills): workflows that you start by asking for them. They aren't tied to one tool, though not every part works everywhere (see [Supported tools](#supported-tools)).
- [`agents`](agents): subagents with a single role, for Claude Code only.
- [`guidelines`](guidelines): rules that several skills share.

## Skills

| Skill                                                            | What it does                                                                                                                                                    | Example                             |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| [`triage`](skills/triage/SKILL.md)                               | Sorts open issues and pull requests into what is ready, what needs your decision and what can be closed, then applies what you approve                          | "Triage moon"                       |
| [`create-plan`](skills/create-plan/SKILL.md)                     | Researches the code, settles open questions with you, and writes a reviewed implementation plan                                                                 | "Plan out the lockfile parser"      |
| [`implement-plan`](skills/implement-plan/SKILL.md)               | Carries out a plan step by step, with your review before each commit, then reviews the whole result, replaces the plan with a spec, and saves what's left to do | "Implement the lockfile plan"       |
| [`create-or-update-spec`](skills/create-or-update-spec/SKILL.md) | Writes down how a system is meant to work, from a plan or by working it out with you                                                                            | "Write a spec for the cache"        |
| [`create-adr`](skills/create-adr/SKILL.md)                       | Records a decision that binds several systems as an architecture decision record (ADR), and handles accepting or replacing it                                   | "Make this a rule for every plugin" |
| [`audit-rust`](skills/audit-rust/SKILL.md)                       | Finds and proves problems in a diff, branch, package or system, then fixes the ones you pick                                                                    | "Audit `crates/foo`"                |
| [`review-pr`](skills/review-pr/SKILL.md)                         | Reviews a GitHub pull request in a temporary checkout, and offers to post the findings                                                                          | "Look at PR 123"                    |
| [`debug-issue`](skills/debug-issue/SKILL.md)                     | Works out whether a GitHub or Linear issue is correct, then offers to fix it or drafts a reply                                                                  | "Is issue 42 a real bug?"           |
| [`write-docs`](skills/write-docs/SKILL.md)                       | Writes or updates documentation pages from source code or a set of changes, and checks every claim against the code                                             | "Update the docs for this branch"   |
| [`write-blog`](skills/write-blog/SKILL.md)                       | Writes or updates a blog post in the voice of your other posts, from a release, a set of changes or facts you give it                                           | "Write the v2.7 release post"       |
| [`usage-report`](skills/usage-report/SKILL.md)                   | Shows the tokens used by a session or skill, by subagent and model                                                                                              | "Where did the tokens go?"          |

The skills stop for your approval at the points that matter. They don't push or open pull requests unless you ask, and they post to GitHub or Linear only after a clear yes.

### How they fit together

```mermaid
flowchart LR
    idea["Idea"] --> cp["create-plan"]
    triage["triage"] -->|"bugs"| issue["debug-issue"]
    triage -->|"agreed features"| cp
    triage -->|"pull requests"| pr["review-pr"]
    audit["audit-rust"] -->|"large fixes"| cp
    issue -->|"large fixes, features"| cp
    cp -->|"docs/plans"| ip["implement-plan"]
    ip -->|"when it's built"| spec["create-or-update-spec"]
    ip -->|"wider decisions"| adr["create-adr"]
    ip -->|"docs/todo"| todo["What's left to do"]
    todo --> cp
    spec -->|"docs/specs"| rules["Rules for later work"]
    adr -->|"docs/adr"| rules
```

Each skill also works by itself, but `implement-plan` relies on `create-or-update-spec` for its last stage. All of them except `usage-report` finish by running `usage-report` if it's installed.

### Files they write

These go in the project you're working on, not in this repository.

| Path                           | Contents                                            | How long it lasts                            |
| ------------------------------ | --------------------------------------------------- | -------------------------------------------- |
| `docs/plans/draft/<name>.md`   | Plans waiting for approval                          | Until approved                               |
| `docs/plans/<name>.md`         | Approved plans, with finished steps marked `(Done)` | Until built, then a spec replaces it         |
| `docs/specs/<system>.md`       | How a system is meant to work                       | As long as the system does                   |
| `docs/adr/<number>-<title>.md` | Decisions that bind several systems                 | Permanent, though a newer one can replace it |
| `docs/todo/<name>.md`          | Work that a finished plan left undone               | Until it's done                              |
| `docs/audits/<name>.md`        | Audits of a package, system or plan                 | Until nothing in it is open                  |

If a project's rules name another place for its ADRs or audits, the skills follow that. Before they start, the skills and agents read whatever in `docs` covers the task, so anything else you keep there counts too.

## Agents

| Agent                                    | Model             | Edits files | Use it to                                                                    |
| ---------------------------------------- | ----------------- | ----------- | ---------------------------------------------------------------------------- |
| [`explorer`](agents/explorer.md)         | `opus`, `high`    | No          | Explain how one area of the code works                                       |
| [`implementer`](agents/implementer.md)   | `opus`, `high`    | Yes         | Build and test one well-defined task, without committing                     |
| [`reviewer`](agents/reviewer.md)         | `opus`, `xhigh`   | No          | Find real problems in a change, existing code, a plan, a spec or a diagnosis |
| [`fact-checker`](agents/fact-checker.md) | `sonnet`, `xhigh` | No          | Check a document's claims against the code                                   |

Ask for one by name, such as "use the reviewer agent on my changes", or let Claude choose one from its description.

The three that don't edit files have no editing tools, but they can still run shell commands. They're told not to change anything that way, though nothing blocks it.

The skills don't depend on these agents. Each skill lists its own subagent roles and models.

## Guidelines

| Guideline                                          | What it covers                                                                                                                                  | Used by                                                                                |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| [`less-code`](guidelines/less-code.md)             | Solving the whole problem with the least new code, and what never gets cut. Inspired by [Ponytail](https://github.com/DietrichGebert/ponytail). | `create-plan`, `implement-plan`, `debug-issue`, `audit-rust`                           |
| [`rust-builds`](guidelines/rust-builds.md)         | Building in `$CARGO_TARGET_DIR` if it's set, to save disk space, without mixing up checkouts                                                    | `implement-plan`, `debug-issue`, `audit-rust`, `review-pr`, `write-docs`, `write-blog` |
| [`review-findings`](guidelines/review-findings.md) | What counts as a real finding, how to prove it, and how severe it is                                                                            | Every skill except `usage-report`                                                      |
| [`doc-writing`](guidelines/doc-writing.md)         | Writing docs that junior engineers can follow, based on the source code, with code formatted and linked                                         | `write-docs`, `write-blog`                                                             |
| [`reading-changes`](guidelines/reading-changes.md) | Going through commits, a branch or a pull request without missing what matters or trusting the commit messages                                  | `write-docs`, `write-blog`                                                             |
| [`issues`](guidelines/issues.md)                   | Recognizing and loading GitHub and Linear issues, what to keep private, and how to refer to, comment on and close them                          | Every skill except `audit-rust` and `usage-report`                                     |

Each skill has a link to the guidelines it uses in its `references` folder, so there's one copy to edit. To use one in another skill:

```bash
ln -s ../../../guidelines/less-code.md skills/<skill>/references/less-code.md
```

Then say in its `SKILL.md` when to read it. An agent is a single file, so it can't use these links. The `implementer` and `reviewer` agents have a short version of `less-code` written in, and `reviewer` has its own version of `review-findings`. Update them too if those rules change.

To apply `less-code` to ordinary sessions as well, point to it from your global `CLAUDE.md` or `AGENTS.md`.

## Install

Clone this repository, then install for yourself or for one project. Installing in both places can list every skill twice. Start a new session afterwards.

### In your user folder

This makes the skills available in every project. Run these from the root of this repository:

Skills for Claude Code, which OpenCode also reads:

```bash
mkdir -p ~/.claude/skills && ln -s "$PWD"/skills/* ~/.claude/skills/
```

Skills for Codex, which OpenCode also reads:

```bash
mkdir -p ~/.agents/skills && ln -s "$PWD"/skills/* ~/.agents/skills/
```

Agents for Claude Code:

```bash
mkdir -p ~/.claude/agents && ln -s "$PWD"/agents/*.md ~/.claude/agents/
```

These are links, so pulling this repository updates what's already installed. Run them again when a skill or agent is added; "File exists" means it's already there.

### In a project

This makes them available in one project only. Run these from the root of that project, with `AI` set to where you cloned this repository:

```bash
AI=~/path/to/ai
```

Skills for Claude Code, which OpenCode also reads:

```bash
mkdir -p .claude/skills && cp -RL "$AI"/skills/* .claude/skills/
```

Skills for Codex, which OpenCode also reads:

```bash
mkdir -p .agents/skills && cp -RL "$AI"/skills/* .agents/skills/
```

Agents for Claude Code:

```bash
mkdir -p .claude/agents && cp "$AI"/agents/*.md .claude/agents/
```

These are copies, so you can commit them and share them with your team. Run them again to update, which overwrites any changes made to the copies. Keep the `-L`, or the skills' links to the guidelines will break.

If it's only for you, link them as above instead, and don't commit the links, since they point to a folder on your machine:

```bash
mkdir -p .claude/skills && ln -s "$AI"/skills/* .claude/skills/
```

To install a single skill, replace `*` with its name, such as `skills/write-docs`. A few work better together: `implement-plan` needs `create-or-update-spec` for its last stage.

### Requirements

- Git
- [GitHub CLI](https://cli.github.com), signed in, for `review-pr` and `debug-issue`, and for the other skills when they work from a GitHub issue or pull request
- [Linear's MCP server](https://linear.app/docs/mcp), connected in your coding tool, or a `LINEAR_API_KEY` environment variable, to work from Linear issues
- Python 3 for `triage` and `usage-report`
- A Rust toolchain for `audit-rust`. It uses [cargo-nextest](https://nexte.st) if it's installed.

## Supported tools

|                 | Claude Code       | Codex               | OpenCode and others |
| --------------- | ----------------- | ------------------- | ------------------- |
| Skills          | Yes               | Yes, not tested yet | Yes, not tested yet |
| Subagent models | Set for each role | Set for each role   | Closest match       |
| `usage-report`  | Yes               | No                  | No                  |
| Agents          | Yes               | No                  | No                  |

If a tool has no subagents, the skill does those roles itself and tells you that nothing was checked independently.
