# Governance

Neo is maintained in the open under the `oscommunity` GitHub organization.

## Principles

- Workload evidence precedes kernel mechanism design.
- Existing Linux mechanisms are evaluated before new UAPI or subsystem work.
- Reproducibility and negative results are valued.
- Public technical decisions are recorded in Issues, Discussions, RFCs, or pull
  requests.
- Generally useful kernel changes target the appropriate upstream subsystem.
- Private machine names, credentials, and non-public datasets never enter the
  repository.

## Roles

### Contributors

Anyone who reports a reproducible issue, improves documentation or tests,
provides a workload adapter, reviews code, or submits a change.

### Reviewers

Contributors with demonstrated knowledge in an area who regularly review work.
Reviewer status is recorded in `MAINTAINERS.md`.

### Maintainers

People responsible for releases, repository settings, security response,
roadmap stewardship, and final merge decisions. Maintainers are listed in
`MAINTAINERS.md`.

## Decisions

Routine changes use lazy consensus through pull-request review.

An RFC is required for:

- new public APIs or workload schemas;
- changes to success predicates or benchmark protocols;
- new privileged BPF or security policies;
- kernel UAPI, subsystem, scheduler, or driver changes;
- repository licensing or governance changes.

An RFC must state the problem, evidence, alternatives, compatibility impact,
evaluation plan, and rollback strategy. Maintainers summarize the decision and
dissent in the public thread.

## Merging

- Pull requests require passing checks and at least one maintainer approval.
- Authors do not merge their own non-trivial changes without another review.
- Commits must carry a `Signed-off-by` line under the Developer Certificate of
  Origin.
- Squash merging is preferred for small repository changes. Kernel patch series
  retain bisectable commit structure.

## Releases

Early releases use `v0.x` tags and include:

- supported workload and platform manifests;
- exact kernel/tool requirements;
- evaluation artifacts;
- known gaps and unsupported claims.

## Changing governance

Governance changes require an RFC, a seven-day public review period, and
approval from two maintainers when two or more maintainers exist.
