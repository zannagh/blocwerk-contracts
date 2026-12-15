# Where the fixtures come from

`valid/` fixtures must pass their schema and round-trip through the generated C# records and pydantic models;
`invalid/` fixtures must fail their schema (each for one stated reason). Folder = schema path without
`.schema.json`.

**Captured** fixtures are real payloads produced by blocwerk's own code (blocwerk `main` `b3bde069`, `staging-o7`
`373676d3`), unedited. **Derived** fixtures are written from a producer in the code (the C# writer or the Python
runner) or a test literal, where running the producer needs a GPU, a database or an ONNX model.

| fixture | kind | source |
|---|---|---|
| `runner/hello/valid/python-runner-brush-mac.json` | captured | `gpurunner.caps.Capabilities()._doc()` on an Apple Silicon Mac |
| `runner/hello/valid/python-runner-paused-lite.json` | captured | `Capabilities.lite()` + `paused`, as the paused loop sends it |
| `runner/hello/valid/cuda-gsplat-runner.json`, `pre-capabilities-runner.json` | derived | `caps.py` document shape; a runner from before capabilities (`RunnerHello` fields only) |
| `runner/hello-response/*` | derived | `RunnerApiEndpoints.HelloAsync`; `tests/fake_server.py` (with and without `pauseAware`) |
| `runner/claim-request/valid/python-runner.json` | derived | `gpurunner/client.py` `claim()` |
| `runner/claim/valid/*` | derived | `GpuJobQueue.ClaimAsync` → `RunnerClaim` per kind; `server-before-kinds` = the 1.0 shape `fake_server.py` sends |
| `runner/claim/invalid/fake-server-job-id.json` | captured | `tests/fake_server.py` `FakeServer.job()` (non-GUID ids, see `docs/code-vs-docs.md` #16) |
| `runner/claim/valid/run-seconds.json` | derived | `GpuJobQueue.ClaimAsync` → `RunnerClaim.RunSeconds` (runner protocol 1.2); written from the run-budget defaults in `docs/protocol.md` §1.4 |
| `runner/claim/invalid/run-seconds-zero.json` | derived | as `run-seconds`, with the budget below the schema minimum of 1 |
| `runner/progress/valid/heartbeat-initial.json` | derived | `gpurunner/heartbeat.py` initial state |
| `runner/failure/valid/*` | derived | `gpurunner/client.py` `fail()` for pause, SIGTERM, unreachable, fatal |
| `runner/problem/valid/*` | derived | `RunnerApiEndpoints.Gone` / `TooManyRequests` (ASP.NET problem details) |
| `runner/upload-stats/valid/brush-run.json` | derived | `gpurunner/job.py` `trim_stats` over `train.py` stats |
| `jobs/splat/train/valid/profile-*.json` | captured | `splatworker.bundle.train_doc(profiles.resolve(q))` for every quality |
| `jobs/splat/zones/valid/attic-real-geometry.json` | captured | `splatworker.zones.spec()` on The Attic's real geometry (`test/real-data/attic/model.json`), `wallZones: true`; `toWorldMm` set to a scale-only matrix (a real one needs a COLMAP run) |
| `jobs/textures/textures-job/*` | derived | `RunnerTexturesBundle.JobDocument` |
| `jobs/textures/textures-manifest/valid/wall-geometry-synthetic.json` | captured | wall-geometry `POST /v1/jobs/textures` on its test scene (`tests/synthetic.py`), the `textures.json` file |
| `jobs/detect-holds/holds-job/valid/app-defaults.json` | derived | `RunnerHoldsBundle.JobDocument` with the app's default tiling |
| `jobs/detect-holds/holds-result/valid/two-photos.json` | derived | the shape `gpurunner/holds_detect.py` uploads and `RunnerHoldsResult` reads |
| `jobs/recognition/*`, `envelope/parts/*/recognition-*.json`, `runner/claim/valid/recognition-interactive.json`, `runner/hello/valid/instance-runner-recognition.json`, `runner/hello-response/valid/recognition-server.json`, `worker/job-status/valid/recognition-presence-succeeded.json`, `layouts/envelope-result/valid/recognition-status-only.json` | derived | written from the C# types they mirror (`HoldSeed`, `HoldOutlineResult`, `MarkerDetectionOptions` / `MarkerDetectionResult`, `IHoldOverlapMatcher.Match` / `HoldOverlapResult`, `PresenceQuery`, `IPhotoTextureSession.Match` / `PhotoTextureMatch`; blocwerk `src/Blocwerk.Core/Abstractions`) and the recognition queue design; no producer exists yet (runner protocol 1.2) |
| `jobs/register-panels/register-job/valid/attic-cameras.json` | derived | `RunnerPanelsBundle.JobDocument` over three real solved cameras of The Attic |
| `jobs/register-panels/panels-result/valid/from-csharp-test.json` | derived | the literal in `test/Blocwerk.Core.Tests/RunnerPanelPosesTests.cs` |
| `worker/health/valid/*`, `worker/info/valid/*`, `worker/job-accepted/valid/*`, `worker/error/valid/*` | captured | wall-geometry and splat-worker through FastAPI's `TestClient` |
| `worker/job-status/valid/textures-succeeded.json` | captured | wall-geometry textures job status |
| `worker/job-status/valid/golden-result-*-status.json` | captured | `status.json` of blocwerk's contract goldens `docker/compute-jobs-py/tests/contract/result-*.zip` (written by the runner's `pack_result`) |
| `envelope/parts/valid/golden-envelope-*.json` | captured | `parts.json` of `docker/compute-jobs-py/tests/contract/envelope-*.zip` (written by `RunnerComputeEnvelope`) |
| `layouts/envelope-*/valid/golden-*.json` | captured | entry listings of the same golden zips |
| other `layouts/*/valid/*` | derived | the entry names the C# bundle writers produce |
| `worker/job-status/valid/splat-running.json`, `envelope-status-bare-names.json`, `worker/splat-options/*` | derived | `computejobs/jobs.py` `to_status`; the bare-name form `RunnerComputeResult` accepts; `splatworker/options.py` |
| `jobs/process-scan/scan-job/*` | derived | the `job.json` example and field rules of blocwerk `docs/scan-processing.md` (ids made up) |
| `jobs/process-scan/scan-result/valid/job-mode-output.json` | derived | `scan-job pack` of the scan pipeline: the file names it writes, sizes of a real run, hashes and ids made up |
| `runner/scan-files/*`, `layouts/scan-bundle/*`, `layouts/scan-result/*` | derived | blocwerk `docs/scan-processing.md` (routes and allowed names) and the scan runner's reader |
| `runner/claim/valid/process-scan.json`, `runner/hello/valid/scan-runner.json`, `runner/hello/valid/scan-runner-create.json`, `runner/failure/valid/scan-refused.json` | derived | the scan runner's hello and fail bodies; the claim shape as for the other kinds |

To re-capture: run the producers from a blocwerk checkout (wall-geometry and splat-worker requirements installed) and
copy the output here unedited.
