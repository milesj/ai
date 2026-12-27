---
name: write-docs
description: Create or update one or many documentation pages (guides, references, tutorials, command pages, READMEs, blog posts) from the user's instructions, based on source code at a given path or on the changes in given commits, branches or pull requests, then check every claim against that code. Use when the user wants docs written, filled in, expanded, corrected or brought up to date, with phrasings like "document the cache engine from ~/Projects/foo", "write a page for each command", "update the docs for what changed on this branch", "fill in the empty sections of cache.mdx" or "which docs does this commit make outdated?". Not for specs, ADRs or implementation plans, or for comments inside code.
---

# Write docs

Create or update documentation pages, following the user's instructions and based on source code that they point to.

The writing rules are in [references/doc-writing.md](references/doc-writing.md). Read it before anything else. It covers audience, tone, code formatting, links, and why the source code decides what is true. This skill covers the work around the writing: what to base it on, which pages to touch, and how to check them.

Only change documentation, not the source code, and not the site's own code or components. If something is wrong in either, report it. Commit only if asked.

If plan mode or another read-only mode is active, ask the user to leave it before writing, since nothing can be edited until they do.

## Subagents

Use the column for the agent you're running in. In any other, such as OpenCode, pick the closest match from the models it offers: its strongest where the table says `opus`, and a cheaper but capable one where it says `sonnet`. If you can't choose a model or effort level, use the session's own rather than stopping. If there are no subagents at all, do the roles yourself, and tell the user that nothing was checked independently.

| Role | Claude Code | Codex |
|---|---|---|
| Writer (section 3) | `opus`, `high` | latest Sol, `high` |
| Fact checker (section 4) | `sonnet`, `xhigh` | latest Terra, `xhigh` |
| Reader (section 4) | `sonnet`, `high` | latest Terra, `high` |

Writers edit only the pages they're given. The other two are read-only: they report back and change nothing. Give everyone the full path of any guideline they need, since subagents don't know where this skill is installed. Put the project rules that apply in every brief too, because some subagents start without the project's `AGENTS.md` or `CLAUDE.md`.

## 1. Settle the source and the instructions

**The source is required**, because docs written from memory or from other docs repeat old mistakes. It's one or both of these:

- **A path** to the code being documented, which may be in another repository than the docs. Document the code as it is there now.
- **Changes**: commits, a range, a branch or a pull request. Document what they change.

If the user gave neither, ask before doing anything else. If the project's rules or the instructions name where the source lives, suggest that, so that they only have to confirm it.

Check that the source exists and holds what the instructions describe. Note its branch and commit for the report, and whether it has uncommitted changes, because the docs would then describe code that nobody else has.

**The instructions** may be in the message or in a file it points to, such as a prompt with a page structure. Follow a structure they give exactly, including what they say about sections that don't apply. If they say nothing about those, leave the section out. If the instructions conflict with the guideline or the project's style guide, the instructions win.

**Read the docs project's rules**: its style guide, `AGENTS.md`, `CLAUDE.md` or whatever else it uses to instruct agents, and `CONTRIBUTING.md`. For a new page, also read two or three finished ones of the same kind, for their structure, components and tone.

### Reading changes

Work in the repository that has the changes, without switching its branch, since the user may be working there.

| Given | What to read |
|---|---|
| A commit | `git show <commit>` |
| Several commits | Each one, oldest first |
| A range | `git log --stat <from>..<to>`, then each commit that matters |
| A branch | The same, from `<default-branch>..<branch>` |
| A pull request | `gh pr diff <number>`, along with its description |

Going by commit keeps a large rename or a version bump from burying the rest. For the combined result, use `git diff <from>...<to>`.

A diff shows what changed, but not how the result works. Read the full code at the end of the changes, with `git show <ref>:<path>` and `git grep <pattern> <ref>` if that isn't what's checked out. Commit messages and descriptions say what was intended, so check them against the code too.

If later commits on the default branch changed the same behaviour again, tell the user, and document the newest version unless they say otherwise.

## 2. Choose the pages

**If the user named the pages**, those are the ones to write, without asking for confirmation. If you notice that others are now wrong or missing, mention them at the end instead of editing them.

**If they didn't**, work out which pages are needed:

1. List what a user of the project could notice: commands, options, settings, defaults, output, errors, public APIs, and behaviour. Leave out refactors and other internal changes.
2. Search all the docs for each item, using old names as well as new ones. A renamed or removed setting may be mentioned on many pages, in examples, tables and navigation. Leave published blog posts and changelogs alone, since they describe their own time, but include drafts.
3. Decide for each item: correct an existing page, add to one, or create a new one. Prefer an existing page, and create one only for a topic that a reader would look for by itself.

Show the user the list, with a line on what each page needs, and what you left out because users won't notice it. Ask them to confirm it before writing, together with anything else that could change what gets written:

- behaviour that looks like a bug. Give the evidence and ask whether it's intended, and leave it off the pages until you know.
- changes that aren't released yet, if the docs go live as soon as they're merged
- text outside the docs that is now wrong too, such as a command on the project's home page

If nothing needs documenting, say so and stop.

**Ask before removing or renaming a page**, even one that is clearly obsolete, because links and search results from elsewhere point to it.

If generated pages need changing, such as an API reference built from code, don't edit them by hand. Tell the user what generates them.

## 3. Write

Go by how much there is to write, not by how many pages it's on.

**Small edits and one or two full pages:** write them yourself. A rename across twenty pages is still a small edit, and a writer would first have to read everything you already know.

**Three or more new pages or large rewrites:** send writers in parallel, one for each page, or for each group of small pages that share the same source. If there are more than five of the same kind, have one written first and show it to the user before starting the rest. A wrong structure or tone is cheap to fix in one page and expensive in twenty.

Give each writer:

- its pages, and the user's instructions word for word
- the source: the path, or the repository with the exact commits, and where to start reading
- the full path of `doc-writing.md`, the project's style guide and rules, and one finished page to match
- the other pages being written now, so that it can link to them, and which page explains any topic that several share
- what to report: what it wrote, anything it couldn't confirm, code that looked wrong, and pages that disagree with the code

Edit files that several pages share yourself, such as navigation, sidebars and indexes. Writers working at the same time would overwrite each other.

**If you find a bug along the way** that changes what a page should tell its readers, ask the user what to write before you finish that page. They may fix the bug, or want a warning. Leave other bugs for the report.

### Updating a page

Change what is wrong, missing or asked for, and leave the rest as it is, so that the diff shows what really changed. Match the page's own structure and voice.

- Read the whole page first. The same fact is often repeated in the introduction, a table and an example.
- Fix mistakes that were already there only if they're about what you're updating. List the others in the report.
- Work the change into the text where it belongs, instead of adding a note at the end.
- Keep existing headings where you can, since other pages link to their anchors. If you have to change one, update every link to it.
- If the file has uncommitted edits, they're the user's, so keep them.

If the page is so outdated that little would survive, say so and ask whether to rewrite it.

### Creating a page

Search the docs for links to the page first. If some already exist, they show which headings readers are sent to.

Put it where the project keeps pages of its kind, with the same frontmatter, naming and structure. Add it to the navigation, and link to it from the pages where a reader would need it.

Docs are usually public. Leave out paths on the user's machine, and links or details from private repositories.

## 4. Check

**Read every page yourself**, including the ones writers did, and compare pages that cover related topics. They should use the same terms, agree with each other, and not explain the same thing twice.

**Then send subagents that haven't seen this conversation**, in parallel. Give them the full path of [references/review-findings.md](references/review-findings.md), which says what counts as a finding, and that finding nothing is a good result.

- **Fact checker**: go through each claim, name, type, default, limit, example and link, and check it against the source. Give it the path or the exact commits.
  - For a new page or a large rewrite, it checks the whole page, and looks for options, settings or cases in the source that the page should cover but doesn't.
  - For an update, give it the diff of the docs. It checks the changed text, and whether anything else on those pages is now wrong because of the change. Nothing beyond that, or it ends up auditing the whole page.
- **Reader**, for new pages and large rewrites: read the page as a junior engineer who is new to the project, without looking at the source. Where would you have to guess, or stop? Which terms aren't explained or linked? What did you not need to know?

One fact checker is enough for a set of small edits. Split a set of full pages between several, about five small pages each. For renames and other edits that a search can confirm, check them yourself instead. Check each finding before acting on it. The fact checker looks for what is missing and the reader for what is too much, so when they pull in different directions, decide by what someone using the feature needs.

**Run the project's own checks** on the docs: the formatter, linter, link checker and build that its rules or scripts name, as far as they work here. Compare with how they did before your changes, so that you don't report old problems as yours. If there is no link checker, confirm by hand that each link and anchor you added exists.

**Run the examples** where that's safe, in a temporary directory. The installed tool may be older than the code you're documenting, so check that the code involved hasn't changed between the two. If the docs show an example in several formats, check each of them, since one that is converted automatically can come out wrong. If running them means building a Rust project, read [references/rust-builds.md](references/rust-builds.md) first: it says to respect `$CARGO_TARGET_DIR` instead of making another target folder.

Fix what the checks find. If the fixes add more than a few sentences in total, send those to the same fact checker, which already knows the source.

## 5. Report

Keep it short, with whatever the user has to decide or act on first:

- each page, with a link, and what was added or changed in a few words
- what it was based on: the path or commits, and the commit they were read at
- anything you left out because you couldn't confirm it
- anything in the source that looks like a bug, and other pages that are wrong or missing, in one line each. Say which you confirmed, and offer the details of the rest instead of writing them all out.
- which checks and examples you ran, and which you couldn't

If the `usage-report` skill is available, run it for `write-docs` and show its table.
