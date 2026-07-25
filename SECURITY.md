# Security Policy

## Reporting

Do not open a public Issue for:

- privilege escalation or BPF verifier bypass;
- unsafe device/DMA access;
- denial of service affecting the host;
- credential, firmware, or private-data exposure;
- a policy bypass that could cause physical actuation.

Use GitHub's private vulnerability reporting or a private Security Advisory for
this repository. Include affected commits, configuration, reproduction steps,
impact, and any proposed mitigation.

Maintainers will acknowledge a complete report within seven days and coordinate
validation, remediation, disclosure, and credit with the reporter.

## Supported versions

Before the first tagged release, only the default branch is supported. Release
support policy will be documented with the first `v0.x` release.

## Safety boundary

Neo is experimental systems software. It must not be treated as a certified
functional-safety system. Tests that can energize physical hardware require an
independent emergency stop, bounded workspace, and explicit operator control.
