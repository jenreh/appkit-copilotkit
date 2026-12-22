# Release

The version and the release notes come from the Conventional Commits. Both packages get the
same version, and appkit-copilotkit needs exactly this version of appkit-a2ui.

```sh
task release:suggest
task release:build
```

`release:build` asks you to confirm the suggested version. Then it bumps the
version, commits, pushes and creates a GitHub release. The workflow
`05_publish_to_pypi.yml` then tests and builds both packages. It publishes appkit-a2ui first.

If only one of the two packages was published, run the failed job again. PyPI accepts the
same files a second time.

## Set up PyPI once

GitHub publishes without a password, as a
[trusted publisher](https://docs.pypi.org/trusted-publishers/). Both packages are already on PyPI,
because appkit published them before. Each needs a new publisher with these values:

| Field | Value |
| --- | --- |
| Owner and repository | `jenreh/appkit-copilotkit` |
| Workflow | `05_publish_to_pypi.yml` |
| Environment | `pypi` |

> [!NOTE]
> Pushing to the default branch needs the bypass of the ruleset described in
> [BRANCHING.md](https://github.com/jenreh/appkit-copilotkit/blob/main/BRANCHING.md).
