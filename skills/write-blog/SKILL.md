---
name: write-blog
description: Create or update a blog post, such as a release post, feature announcement, deprecation, roadmap or technical article, in the voice of the blog's existing posts, based on commits, a release range, source code or facts from the user, then check every claim. Use when the user wants a post written, drafted, extended, corrected or finished, with phrasings like "write the blog post for v2.7", "announce the new cache on the blog", "draft a release post from these commits", "add the npm rename to the v3 post" or "write a post about why we rewrote the pipeline". Not for documentation pages (use write-docs), changelogs, GitHub release notes, commit messages or social media posts.
---

# Write a blog post

Create or update a post on a project's blog, following the user's instructions and based on facts that can be checked.

Read [references/doc-writing.md](references/doc-writing.md) before anything else. Its rules on audience, facts, code and links apply here too. A post differs from a docs page in these ways:

- **It tells people why they should care.** Docs explain how something works. A post says what was hard before, what changed, and what readers can do now. It gives enough to get started, then links to the docs for the rest.
- **It has a voice.** Write as the team ("we"), to the reader ("you"), with the personality that the blog's other posts have.
- **It belongs to its date.** Comparing with how things used to work is welcome. Once published, a post is a record, and isn't kept up to date like docs are.

Only change the post and what belongs to it, such as its images. Don't change source code, docs or the site's own code. If something is wrong there, report it. Commit only if asked, and never publish.

If plan mode or another read-only mode is active, ask the user to leave it before writing, since nothing can be edited until they do.

## Subagents

Use the column for the agent you're running in. In any other, such as OpenCode, pick the closest match from the models it offers: its strongest where the table says `opus`, and a cheaper but capable one where it says `sonnet`. If you can't choose a model or effort level, use the session's own rather than stopping. If there are no subagents at all, do the roles yourself, and tell the user that nothing was checked independently.

| Role | Claude Code | Codex |
|---|---|---|
| Explorer (section 1) | `opus`, `high` | latest Sol, `high` |
| Fact checker (section 4) | `sonnet`, `xhigh` | latest Terra, `xhigh` |
| Reader (section 4) | `sonnet`, `high` | latest Terra, `high` |

They are all read-only: they report back and change nothing. Write the post yourself, because one written in pieces by several writers doesn't sound like one person. Give everyone the full path of any guideline they need, since subagents don't know where this skill is installed. Put the project rules that apply in every brief too, because some subagents start without the project's `AGENTS.md` or `CLAUDE.md`.

## 1. Gather the facts

**For an existing post, find out first whether it's published**, from its date, its metadata and the default branch, and read "Updating a post" in section 3. Match the effort to the request: a corrected date or a new paragraph needs its own facts, not an outline or a study of the blog.

What a post is based on depends on what it says:

- **Releases, features and anything else about how the software behaves** need the source: a path to the code, or commits, a range, a branch or a pull request. For a GitHub or Linear issue, use the commits and pull requests linked to it. If the user gave none of these, ask before doing anything else. If they named only a version, use the range from the last release that the blog covered to this one. Fixes that patch releases already shipped in between are old news, so mention them only if they matter. Read [references/reading-changes.md](references/reading-changes.md) for how to go through changes.
- **Company news, decisions, plans, dates and opinions** come from the user, because no code can confirm them. Ask for what's missing in one go.

Never make up a reason, a number, a quote, a date or a plan. A post speaks for the people whose names are on it. Look for reasons in commit messages, pull requests, issues and the source project's `docs` folder, and ask if they aren't there. Issues may be in GitHub or Linear: [references/issues.md](references/issues.md) covers how to load them, and what to keep out of a public post. For speed or size claims, use a measurement from one of those, or take one yourself, and say what was measured.

**Look for breaking changes yourself.** Changelogs miss some, and a reader who hits one feels misled by the post. Compare the old and new code wherever others depend on it: names, defaults, output, file formats, lookup order and environment variables.

For a range too large to read yourself, send explorers in parallel, one for each area. Have each report what users will notice, what it was like before, why it changed, how to use it, and the files or commits that show it.

**Read the blog's rules**: the project's style guide, `AGENTS.md`, `CLAUDE.md` or whatever else it uses to instruct agents, and how the site defines a post's metadata.

**For a new post or a large rewrite, read the three newest posts of the same kind in full**, by the same author if there are several. Note how they:

- word the title and description, and open the post
- order the sections, and introduce each one
- show code, and which components they use
- handle breaking changes, smaller changes and the ending
- sound: how formal, how playful, how long

Follow what they share, except where the project's rules say otherwise, and don't reuse their phrases or jokes.

## 2. Agree on the outline

The outline decides whether the post is any good, and it's cheap to change now. Show the user, briefly:

- **The theme**: what this post is about, in one sentence. For a release, it's what the biggest changes have in common, if they really have something in common.
- **The title**
- **The main sections**, in order, with a line on each: what readers can do now, and why they'd care. Put what matters to the most readers first, not what took the most work.
- **What gets only a line**, and what you left out because readers won't notice it
- **Breaking changes**, and what readers have to do about each
- **Questions**: missing reasons, dates or names, behaviour that looks like a bug, and anything that isn't released yet. Give your own suggestion for each, so that they can answer all of them with one word.

Leave mistakes you found in the changelog or docs for the report, unless they change what the post says.

Wait for their answer before writing. Skip this only if they already gave the outline, or for a small update.

## 3. Write

### A new post

Follow the structure of the blog's other posts of this kind. If there are none, use this one for a release:

1. **An opening paragraph** with the theme and the highlights. Someone who reads only this should know whether the release is for them.
2. **A section for each main change**, as below.
3. **Breaking changes**, each with what to do about it.
4. **Other changes**: a short list of those worth knowing, with a link to the full release notes.
5. **What's next**, only if the user told you.

For each main change:

1. **The problem.** What readers had to do before, in a situation they'll recognize.
2. **What's new**, by name, in a sentence or two, with a link to its docs.
3. **An example** that they could use as it is, or nearly.
4. **What to know before using it**: limits, defaults, and whether it's experimental.

Use fewer of these for a smaller change. One that has no story needs only a sentence and an example, and inventing a problem for it reads as filler.

**Be honest.** Say when something is unstable, when it's slower or stricter for some people, and when you're fixing your own mistake. Readers trust the good news more for it. Let the facts impress them instead of words like "powerful", "seamless" or "blazing fast".

**Fill in the metadata** the way the other posts do. Reuse existing tags where they fit. Ask for the date if you don't know it. Don't point to an image that doesn't exist: leave it out, and tell the user that the post still needs one. If the site can keep a post out of its listing, do that for one that isn't ready to be published.

### Updating a post

- **A draft**: change whatever the request needs, including the title, description and opening if the theme shifts. A new section that the opening doesn't mention looks bolted on.
- **A published post**: change only what was wrong or what the user asked for. Leave the rest as it was, including names and behaviour that have changed since.
  - Fix typos and broken links without saying so.
  - If a fact, plan or date changes that a reader may have acted on, correct it everywhere the post says it, and add a dated note above the opening that says what it was before.
  - If there's more news than a note can hold, suggest a new post instead.

When a fact changes, search the rest of the site for the old one too. Tell the user where else it appears.

If the file has uncommitted edits, they're the user's, so keep them.

### Links to the docs

Link each feature to its docs. If they don't exist yet, don't cover it, or describe another version than the one you're announcing, tell the user, and suggest `write-docs`. Links to a release or a tag that isn't published yet won't work, so list those too.

## 4. Check

**Read it out loud in your head**, from start to end. Does it sound like the other posts? Cut whatever repeats the docs without helping someone decide or get started. Check that the title, description and opening still match what the post says.

**Run the project's own checks** on the post: the formatter, linter, link checker and build that its rules or scripts name, as far as they work here. If there is no link checker, confirm by hand that each link and anchor exists.

**Run the examples** where that's safe, in a temporary directory. Check that the installed tool matches what the post announces: an older one may lack the feature, and a newer one may behave differently. If it doesn't match, compare the examples with the code and test snapshots of that version instead. If running them means building a Rust project, read [references/rust-builds.md](references/rust-builds.md) first: it says to respect `$CARGO_TARGET_DIR` instead of making another target folder.

**Then send two subagents that haven't seen this conversation**, in parallel. Give them the full path of [references/review-findings.md](references/review-findings.md), which says what counts as a finding, and that finding nothing is a good result.

- **Fact checker**: check each claim, name, default, number, example and link against the source, including what the post says about how things worked before, and which version something arrived in. Give it the path or the exact commits. List what came from the user, which it can't check. Also have it look for breaking changes in the range that the post doesn't mention.
- **Reader**, for a new post or a large rewrite: read it as someone who uses the project but hasn't followed its development, without looking at the source. After the opening, do you know what's new? Where did you lose interest, get lost, or doubt a claim? What would you have to do to upgrade? Tell it that the docs may describe another version than the post.

For a small update, only the fact checker is needed, and only for the changed text. Skip it too if the only new facts came from the user. Check each finding before acting on it, and don't let fixes flatten the voice.

Fix what these find, and run the formatter and link checker again. If the fixes add more than a few sentences in total, send those to the same fact checker, which already knows the source, or to a new one if you can't. If they turn up a breaking change, or anything else that changes the outline the user agreed to, add it and say so first in the report.

## 5. Report

Give the user a link to the post, then keep it short:

- what they still have to do before publishing: an image, a date, a release, missing docs
- claims you couldn't confirm, and wording that speaks for them and deserves a look, such as reasons and promises
- anything that looks like a bug in the source, or wrong in the docs or changelog, in one line each and the worst first. If there are more than about five, give those and offer the rest.
- which checks and examples you ran, and which you couldn't

Make the changes they ask for until they're happy with it.

If the `usage-report` skill is available, run it for `write-blog` and show its table.
