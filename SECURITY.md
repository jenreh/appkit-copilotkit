# Security

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private vulnerability reporting for
this repository, or contact the maintainers directly.

## Secure defaults

- Every route of the CopilotKit runtime needs a valid session of appkit-user. Writes from
  pages of unknown origins are refused.
- A thread can only be read and continued by the user who started it.
- The content of stored threads is encrypted in the database.
- The browser gets an error code and a general text when a run fails. The real error is only
  in the server log, unless you set `expose_errors`.
- A turn has a limit on the number of model requests, and a surface on its size and depth.
- Models write data, never code. Cards and surfaces are checked against a list of components
  before the browser draws them. Links are limited to http and https, images also to `data:`
  URLs.
- Clicks and forms come from the browser, so they are checked for form and size. Your
  tools still have to check whether the user may do what they ask for.
- Secrets come from the secret provider (environment or `.env` by default). `betterleaks` scans every commit
  and pull request.
- Dependencies are locked in `uv.lock` and audited by `task audit` and in CI. GitHub
  Actions and pre-commit hooks are pinned to commit SHAs, tool downloads to checksums,
  and Dependabot keeps them current after a 7-day cooldown.
- The dev container only mounts this project. It gets the host Docker daemon only if
  you chose `devcontainer_docker`, because that is root access to the host.

## Before you deploy

- [ ] Serve the app over HTTPS and follow the
      [advice of appkit-user](https://github.com/jenreh/appkit-user/blob/main/SECURITY.md)
      for the login.
- [ ] Check in every tool of an agent that the signed-in user may do this. A text on a page or
      in a document can make a model call any tool.
- [ ] Ask the user with `HitlSpec` before a tool deletes, sends or buys something.
- [ ] Check who runs the model provider, because the chats are sent there. Free models can use
      them for training.
- [ ] Set `required_role` if only some users may use the agents.
- [ ] Protect the action route of `a2ui_surface` in your app. The example has no login.
- [ ] Back up `app-db-encryption-key`. Stored threads can't be read without it.
- [ ] Keep production secrets in a secret manager, not in files on the host.
- [ ] Run the service as an unprivileged user.
- [ ] Check that the rulesets in [BRANCHING.md](BRANCHING.md#github-rulesets) are active, with
      the `02 Security checks` jobs required and the CodeQL merge gate on.
- [ ] Check the security settings of the GitHub repository. Not every plan has all of them.
      These should be on: Dependabot alerts and security updates, malware alerts, automatic
      dependency submission, secret scanning with push protection, AI Scan (also for AI
      applications) and private vulnerability reporting. CodeQL default setup should be off,
      because `.github/workflows/03_codeql.yml` runs CodeQL.
