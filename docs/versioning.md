# Versioning, compatibility and capability negotiation

## What carries a version

| thing | version | where it is visible on the wire |
|---|---|---|
| this repository (schemas, OpenAPI, generated packages) | semver tag `vX.Y.Z` | the NuGet / wheel version consumers pin |
| runner protocol | `MAJOR.MINOR` (today **1.3**) | **not on the wire yet**: negotiated through `capabilities` and response fields (below) |
| app API (API-key clients: the companion app, personal and wall keys) | `MAJOR.MINOR.PATCH` of its own (first snapshot **1.0.0**), one snapshot each in `openapi/app-api/` | the server's description, `info.version` (releases up to blocwerk 1.27.1 wrote `v1`; [below](#the-app-api)) |
| compute job API | `blocwerk-compute/N` (today 1) | `GET /health` → `protocol` |
| each job document | `"version": N` inside the document | `train.json`, `textures-job.json`, `holds-job.json`, `register-job.json`, holds / panels results, `parts.json` (all 1 today, as are the recognition request and result documents; `prepared.json` is 2 and server-internal) |

The runner protocol history:

| runner protocol | what it added | blocwerk |
|---|---|---|
| 1.0 | hello / claim / bundle / progress / result / preview / fail; kinds `splat`, `textures`, `detect-holds`, `register-panels`; pause | `main` |
| 1.1 | kinds `splat-prepare`, `splat-finish`; the runner envelope; per-kind result caps | `staging-o7` (PRs #239, #240) |
| 1.2 | recognition kinds `detect-holds@2`, `outline-holds`, `markers`, `match-panels`, `presence`, `texture-match` (envelope `service: "recognition"`); `GET /api/runners/models/{sha256}`; the instance runner; `leaseSeconds` per lane and the optional claim field `runSeconds` (the run budget); API mapped whenever recognition is on (repository `v0.2.0`) | recognition queue, PRs R2–R6 |
| 1.3 | kind `process-scan`: bundle `job.json` + `model.json`, the scan's files through `GET /api/runners/jobs/{jobId}/scan`, `…/scan/manifest`, `…/scan/files/{name}` (Range, `X-Content-SHA256`), a result zip with `result.json` | `docs/scan-processing.md` |

## Rules

1. **Additive is minor.** A new optional field, a new kind, a new capability, a new optional part, a new enum value
   that old readers never receive (see 3): minor version of this repo, minor version of the protocol.
2. **Anything else is major**: removing or renaming a field, making an optional field required, narrowing a range,
   changing a meaning, changing a zip layout in a way an old reader refuses.
3. **Readers ignore what they do not know; writers never send a new value to a peer that has not said it understands
   it.** The server ignores unknown JSON fields and drops unknown capability names; a runner ignores unknown claim
   fields. New enum values (a new `kind`) only ever reach a runner that advertised them.
4. **Absent equals null** in every document. Writers may omit null fields; readers must treat both the same. (Some
   readers refuse an explicit `null` for an optional number, so the generated C# options leave nulls out.)
5. **The server supports protocol N and N-1.** Runners in the field (the Pi, other people's shared runners,
   `gpu-runner-prod`) are updated by their owners, not by a deploy, so the server must keep serving the previous minor
   and major until those runners are gone.
6. **Documents inside a job carry their own `version`.** A reader refuses a version it does not know (the runner's
   `train.json` reader does) rather than guessing. A breaking document change bumps that `version` and is paired with a
   new capability (rule 3), so only runners that understand it receive it. A changed bundle layout counts as breaking.
   Worked example, runner protocol 1.2: the 1.0 `detect-holds` bundle ships `model.onnx` (~100 MB) with every job,
   which is right for a 425-photo capture and wrong for one interactive photo. Dropping the model from the bundle would
   break every 1.0 runner, so it is a new capability, `detect-holds@2`: its bundle is an envelope with the model named
   by hash (`GET /api/runners/models/{sha256}`). The server offers `detect-holds` to runners that only advertise that
   and `detect-holds@2` to those that advertise it; the 1.0 schemas, fixtures and capture jobs stay until the last 1.0
   runner is gone.

## The app API

The app and the server ship separately, and an app can talk to instances other than the one it was built for. The
API's version is independent of the server's release number and of this repository's tag.

The snapshots are in [`openapi/app-api/`](../openapi/app-api), with tests on them. The server's side and its CI
check are on blocwerk's main branch and not released yet.

### Version numbers

- **Major:** a removed route or method; a new required parameter or body field; a removed or retyped response field;
  a response field that was required and becomes optional; a removed or changed response status code or content type;
  a narrowed set of accepted request values; any other change in the sense of rule 2.
- **Minor:** a new route, a new optional parameter or request field, a new response field, a new value in a response
  enum. A new value is sent only to clients whose contract version includes it (planned).
- **Patch:** only the description changed, not the API.

### Support

- **Supported means "works against that server"**, nothing more. There is no minimum app version as a policy. A client
  is built against one contract version; a server implements one and serves it and every older one it still keeps
  compatible.
- **The server keeps old versions as long as its CI check allows:** the check compares the current description with
  every snapshot from the oldest version served up. It only sees what the description says: response fields are
  covered only where a response is typed, which most are not yet.
- **The server states its current and its oldest served version** in `X-Blocwerk-Contract` and
  `X-Blocwerk-Contract-Oldest` on every answer and in `GET /api/v1/info`.
- **A client names the version it was built against** in `X-Blocwerk-Client: <platform>/<app version> (contract
  <version>)`. On `/api`, one older than the oldest version served is answered `426` with the code `client-update-required`;
  `/api/v1/info` is never refused, and neither is a client that sends no version. **A
  server older than the client** is for the client to notice and to say so.
- A breaking change rolls out like the runner protocol's: add the new shape next to the old one, move the clients,
  then drop the old one.

## Capability negotiation (today)

There is no version number in `hello`. Compatibility is negotiated per feature:

| question | how it is answered |
|---|---|
| May this runner get kind K? | its hello lists capability K (equal to the kind name). The server stores only names it knows; no list or no known name means `splat` only. So a new kind is invisible to old runners, and a new runner's unknown capability is dropped by an old server: a 1.2 instance runner talking to a 1.1 server is a `splat` runner. It therefore refuses to start unless the hello answer confirms a recognition capability (protocol.md §1.5), and ships with its own app version. |
| Does it have the resources for this job? | per kind: `textures` → `requiredMemoryMb` ≤ hello `texturesMemoryMb`; `splat-prepare` / `splat-finish` and the 1.2 recognition kinds → `requiredMemoryMb` ≤ hello `memoryBudgetMb`; `splat` → job quality ≤ `min(hello.maxQuality, claim.maxQuality)` (the server lowers `maxQuality` to what trainer and VRAM support); bundle size ≤ claim `maxBundleBytes`. |
| Does the server understand pausing? | the hello answer has `pauseAware: true`. Without it the runner does not send paused hellos. |
| Does the server know `reason` on 410? | `reason` present. Without it a runner treats a `410` as `requeued` (keeps checkpoints). |
| Was this claim made by an older server? | no `kind` → `splat`; no `previews` → false; no `requiredMemoryMb` → no memory gate. |
| Can this compute worker do X? | `GET /health` → `kinds` (the app splits a splat into prepare/finish only when both are listed), `prepareOutputs` (`sparse.zip`, `anchors`: markerless captures), `maxQuality` (ultra without a runner), `protocol`. |

## How a breaking change rolls out

The order is always: contracts first, then the server accepts both, then the clients move, then the old one goes.

1. **Contracts (minor):** add v2 *next to* v1: a new capability name (for example `splat@2` or `textures-v2`), a new
   document `version`, new schemas and fixtures. v1 stays untouched and tested.
2. **Server:** accepts and offers both. A job that needs v2 is only offered to runners that advertise the v2
   capability; everyone else keeps getting v1 jobs. Deploy the server **before** any runner advertises v2 (an older
   server would drop the unknown capability, which is safe, but nothing would use it).
3. **Runners / workers:** ship images that advertise v2 (and, while v1 jobs may still be queued, v1 too).
4. **Drop v1 (contracts major):** one server release after the last v1 runner is gone (check the runners list in the
   app: `RunnerVersion` and stored capabilities). Remove v1 schemas in a major release of this repository.

A field rename is the same dance: add the new field (minor), servers read both and write both, clients move, drop the
old field (major).

## Planned (not implemented): `protocol` in hello

The platform-split design (blocwerk `.me/design-2026-10-27-platform-split.md` §4.2, §6) plans a hello v2 that reports
the runner's protocol version, executor, free disk, wakeability and power state, and job requirements as a record
(`{capability, minVramMb?, minMemoryMb, executor[], protocol}`). When it lands it is additive (rule 1): an optional
`protocol` field in hello, ignored by today's servers; the server then derives N/N-1 support from it instead of from
capability names alone.
