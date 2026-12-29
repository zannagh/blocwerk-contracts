# App API contract

One snapshot per version of the API that API-key clients call (the companion app's device key, personal keys, wall
keys): `app-api-<version>.json`. The server's own description is the source (blocwerk `docs/openapi/blocwerk-v1.json`,
written by `build/update-openapi.sh`); a snapshot is a copy of it, never edited by hand.

| version | taken from | what changed |
|---|---|---|
| 1.0.0 | blocwerk `v1.27.1` | first snapshot. Its `info.version` is set to `1.0.0`: that release still wrote `v1`. Known defect of that release: `SplatQuality` has the default `1`; the wire value is `High` |

**Snapshots are kept.** blocwerk's CI compares the server's current description with every snapshot from the oldest
version the server still serves up to the newest one, so a removed or changed route or field fails the pull request.
A snapshot goes only after the server no longer serves it.

The version rules are in [`docs/versioning.md`](../../docs/versioning.md#the-app-api).

## Adding a snapshot

1. A server change that alters the description raises the server's contract version (blocwerk).
2. After the merge, copy `docs/openapi/blocwerk-v1.json` here as `app-api-<info.version>.json` and add its table row.
3. `make test-python` checks the file name against `info.version` and that nothing disappeared within a major version.
