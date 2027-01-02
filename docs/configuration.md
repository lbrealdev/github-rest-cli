# Configuration

`github-rest-cli` uses Dynaconf for settings. Prefer environment variables; optional files are supported for local development. The API origin is read directly from the environment and cannot be changed by a settings file.

For creating a GitHub token and required scopes, see [Authentication](authentication.md).

## Environment variables (recommended)

| Variable | Setting | Required | Description |
| --- | --- | --- | --- |
| `GITHUB_AUTH_TOKEN` | `AUTH_TOKEN` | Yes | GitHub personal access token |
| `GITHUB_API_URL` | environment only | No | GitHub REST API origin (default: `https://api.github.com`); must use `https://` |
| `SET_ENV` | environment switcher | No | Active Dynaconf environment (`development`, `testing`, `production`, …) |

Example:

```shell
export GITHUB_AUTH_TOKEN="<github-auth-token>"
# optional:
export GITHUB_API_URL="https://api.github.com"
```

Dynaconf uses the `GITHUB_` prefix, so `AUTH_TOKEN` in a settings file maps to `GITHUB_AUTH_TOKEN` in the environment. Environment variables override file values. `GITHUB_API_URL` is read directly from the environment; `API_URL` in a settings file is ignored.

## Optional settings files

When present in the **current working directory**, Dynaconf loads (in order):

1. `settings.toml` — non-secret defaults
2. `.secrets.toml` — local secrets (gitignored via `.secrets.*`)

An installed package does not ship these files; env vars alone are enough for normal use. They can supply `AUTH_TOKEN` and other Dynaconf settings, but they cannot change the API origin.

### Recommended layout

Put credentials in `.secrets.toml` (do **not** commit this file):

```toml
# .secrets.toml
[default]
AUTH_TOKEN = "ghp_your_token_here"
```

Non-secret defaults can go in `settings.toml`; do not put `API_URL` there, because settings files cannot change the API origin.

To use a different GitHub API origin, set `GITHUB_API_URL` in the environment. The URL must use `https://`:

```shell
export GITHUB_API_URL="https://github.example.com/api/v3"
```

Then run from that directory:

```shell
github-rest-cli repo list
```

Optional environment selection:

```shell
export SET_ENV=development
github-rest-cli repo list
```

Matching sections in the files (for example `[development]`) are used when `SET_ENV` is set.

### Security notes

- Prefer `.secrets.toml` or `GITHUB_AUTH_TOKEN` for tokens. Never commit PATs.
- `.secrets.*` is listed in `.gitignore`.
- Files are read from the process **current working directory**, not necessarily the package install location. They can supply `AUTH_TOKEN`, but they cannot change the API origin: `GITHUB_API_URL` is read only from the environment (or the built-in default), and non-HTTPS values are refused.

## Contributor tooling

List defined parameters:

```shell
just dl
# equivalent: just dynaconf-list
```

Validate parameters:

```shell
just dv
# equivalent: just dynaconf-validate
```

Validation expects `dynaconf_validators.toml` at the project root.

Implementation lives in `src/github_rest_cli/config.py`.

## References

- [Authentication](authentication.md)
- [CLI guide](cli.md)
- [dynaconf/dynaconf](https://github.com/dynaconf/dynaconf)
- [Dynaconf documentation](https://www.dynaconf.com/)
- [Dynaconf API](https://www.dynaconf.com/api/)
