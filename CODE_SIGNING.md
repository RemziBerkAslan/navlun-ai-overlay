# Code signing policy

**Current status — unsigned.** This project has no approved SignPath Foundation subscription or signed release. Signing is disabled by default. The unsigned ZIP and its SHA-256 checksum do not establish publisher identity.

## Scope and team

Only the project's own `NavlunAIOverlay.exe` built from a reviewed release tag is eligible for the signing request. No third-party application, Python runtime, DLL, plugin or independently supplied binary is a signing target. No UIAccess or elevation is requested.

| Role | Project member | Responsibility |
| --- | --- | --- |
| Author and committer | [@RemziBerkAslan](https://github.com/RemziBerkAslan) | Maintain the sources, assets, dependencies and build scripts. |
| Reviewer | [@RemziBerkAslan](https://github.com/RemziBerkAslan) | Review each contribution from outside the trusted committers before merge. |
| Release approver | [@RemziBerkAslan](https://github.com/RemziBerkAslan) | Inspect source, workflow, build provenance and version, then manually decide on each signing request. |

These are project responsibilities for a single maintainer. They do not assert that a SignPath account has been provisioned. All maintainers must use MFA on GitHub and SignPath. Update this list and the access controls together when membership changes. Investigate reports of policy violations and cooperate with the Foundation.

## Release controls

1. Use protected release tags pointing to reviewed commits on the main branch. Review changes to dependencies, workflows and build scripts as carefully as application source.
2. Use GitHub-hosted Windows runners. Validate tests, the standard-user manifest and PE metadata before submitting the workflow artifact. SignPath must verify the GitHub origin and enforce the [artifact configuration](signpath/artifact-configuration.xml).
3. Only enable the protected signing environment after approval and configuration. Every request requires explicit human approval in SignPath. Never submit a developer workstation build or a pull request artifact.
4. Verify the Authenticode signature and publisher, then publish the reviewed ZIP and matching checksum. Identify unsigned builds as such. Link this policy on every release page.

## Attribution for future signed releases

The following attribution applies **only after approval and only to releases actually signed under the Foundation program**.

> Free code signing provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/)

[Privacy policy](PRIVACY.md) · [Release procedure](docs/RELEASE.md) · [SignPath Foundation conditions](https://signpath.org/terms)
