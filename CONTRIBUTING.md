# Contributing to Neo

Thank you for helping build a reproducible Linux platform for embodied
robotics.

## Project language

English is the working language for all public Neo content, including
documentation, Issues, Discussions, pull requests, reviews, commit messages,
and code comments. Keeping one project language prevents parallel
translations from drifting apart.

## Before opening code

- Use Discussions for open-ended ideas and questions.
- Use an Issue for a reproducible bug, workload request, or scoped proposal.
- Use an RFC Issue before changing a public schema, privileged policy,
  evaluation protocol, kernel interface, or governance.

## Evidence expected

Workload and performance changes should report:

- source commits and dirty state;
- kernel version, commit, configuration, and toolchain;
- hardware/BSP/firmware manifest where applicable;
- workload, model, input, seed, and interference schedule;
- baseline and compared policy;
- latency distributions and task/robot outcomes;
- trace and result artifact locations;
- failures and exclusions.

## Development flow

1. Fork the repository and create a topic branch.
2. Keep changes scoped and commits understandable.
3. Add or update tests and documentation.
4. Run the repository checks.
5. Sign every commit:

   ```bash
   git commit -s
   ```

6. Open a pull request using the template.

The sign-off certifies the
[Developer Certificate of Origin](https://developercertificate.org/).

## Kernel and BPF work

- Check the relevant upstream Linux subsystem and mailing-list history first.
- Prefer existing hooks and mechanisms.
- Keep CO-RE and exact-kernel constraints explicit.
- BPF programs must declare an SPDX license compatible with their hooks and
  helpers.
- Kernel patches follow Linux coding style, `checkpatch.pl`, KUnit/kselftest,
  and the normal email-based upstream process.
- A GitHub pull request is project review, not a substitute for upstream kernel
  review.

## Rust

- Format with `cargo fmt`.
- Run `cargo clippy --all-targets --all-features -- -D warnings`.
- Avoid `unsafe` unless the safety contract is documented next to the block.

## Conduct and security

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
Security-sensitive findings follow [SECURITY.md](SECURITY.md), not public
Issues.
