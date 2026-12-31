# ai-hub wip — Command Reference

`ai-hub wip --help` lists the verbs and `ai-hub wip <verb> --help` owns their options.
When this page and the installed CLI disagree, the CLI is right: fix this page.

Bead verbs and flags apply only where Beads is selected.
Lane verbs take `--bead ID`; inside a lane checkout it defaults to the lane's Bead.

## Inspect

- `status [--beads ID]` — Git, branch, worktree and hierarchy state
- `doctor` — validate workspace resolution; `--repair` with `--member` fixes one
  submodule pointer
- `diff --name-status` — dirty paths of one checkout; `--base REF` adds the ahead paths
- `read [--ref REF]` — a file, search, history or diff at one ref
- `hunks` — dirty hunks of the Bead's claimed paths, by id
- `branches` — remote heads with their object ids
- `pr-list` — open pull requests with their merge facts
- `reviews [--pr N]` — review threads and comments, resolved and closed included

## Bead and scope

- `open --title TEXT` — create a Bead, claim it and declare its capture scope
- `bead` — read or update one Bead in the canonical tracker
- `claim [--path PATH]` — claim and declare the scope; idempotent; refuses closed,
  foreign, conflicting or escaping scopes. `--extend` adds paths; `--adopt` takes over
  an expired claim
- `release --note TEXT` — unassign, reopen and drop the scope
- `evidence --artifact PATH` — record an authenticated native component report
- `bootstrap` — restore the checkout's Beads store from its Git origin

## Lane

- `start [--claim --path PATH]` — create the Bead's worktree from the remote tip
- `hotfix` — enqueue or resume an emergency fix
- `branch` — create the lane branch in place at the rig's current commit
- `refresh` — update the remote-tracking refs only
- `sync` — merge the integration tip into the lane; `--from REF` merges another ref and
  `--pick SHA` brings one commit
- `pin --member PATH` — advance one member to its integration ref and stage its gitlink
- `next` — **runs** the lane's next step, not a preview; it can run setup and the
  commit hook

## Publish and integrate

- `check` — `make lints` and the pull request's checks
- `save --message TEXT` — commit with the hooks, push and open the draft PR;
  `--resolved` stages the edited conflicts
- `ship` — mark an eligible draft PR ready for review
- `approve` — record an approval bound to the PR head; the author's session is refused
- `resolve-review --thread-id ID` — resolve one review thread
- `land` — merge the PR at its approved head, then update the primary checkout
- `commit`, `push`, `pr-create`, `pr-merge` — one Git or forge step each

`--administrative` on `approve`, `land` and `pr-merge` belongs to the operator.

## Retire

- `close --reason TEXT` — close the lane, its PR, worktree and Bead together
- `clean` — retire the merged lane worktree after publication and ancestry proof
- `cancel --reason TEXT` — close the PR and keep the branch content
- `checkpoint` — publish the state of one repository on origin, retiring nothing
- `sweep` — preserve local work, then retire idle worktrees and superseded branches;
  it writes only with `--apply` and never removes active or `.gc/worktrees`
- `retire-worktree --worktree-path PATH` — retire one clean worktree with proof
- `retire-branch --branch NAME --reason TEXT` — retire one remote branch with evidence

Full lifecycle and placement rules: `docs/guides/wip-session-workflow.md` and
`docs/worktrees.md` in `ai-hub`.
