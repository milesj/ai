# Read a set of changes

For writing about what commits, a branch or a pull request change.

Work in the repository that has the changes, without switching its branch, since the user may be working there.

| Given | What to read |
|---|---|
| A commit | `git show <commit>` |
| Several commits | Each one, oldest first |
| A range, or two releases | `git log --stat <from>..<to>`, then each commit that matters |
| A branch | The same, from `<default-branch>..<branch>` |
| A pull request | `gh pr diff <number>`, along with its description |

Going by commit keeps a large rename or a version bump from burying the rest. Skip lockfiles and generated files, but look through changed test snapshots, because they show how output changed, even when the cause is an updated dependency. For the combined result, use `git diff <from>...<to>`.

A diff shows what changed, but not how the result works. Read the full code at the end of the changes, with `git show <ref>:<path>` and `git grep <pattern> <ref>` if that isn't what's checked out. Changelogs, commit messages and descriptions say what was intended, so check them against the code too.

Something added early in a range may be changed or removed later in it, so describe only what is there at the end.

If later commits on the default branch changed the same behaviour again, tell the user. Go by the newest version, unless you're writing about a specific release or they say otherwise.
