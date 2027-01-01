# App API contract

One snapshot per version of the API that API-key clients call (the companion app's device key, personal keys, wall
keys): `app-api-<version>.json`. The server's own description is the source (blocwerk `docs/openapi/blocwerk-v1.json`,
written by `build/update-openapi.sh`); a snapshot is a copy of it, never edited by hand.

| version | taken from | what changed |
|---|---|---|
| 1.0.0 | blocwerk `v1.27.1` | first snapshot. Its `info.version` is set to `1.0.0`: that release still wrote `v1`. Known defect of that release: `SplatQuality` has the default `1`; the wire value is `High` |
| 1.1.0 | blocwerk `b206d79` (pre-release `1.28.0-1`) | the app's routes outside the API-key prefixes (device link, account-less gym and public-wall reads, media, cache summary), the public-wall list, operation ids, sign-in schemes; `SplatQuality` defaults to `High` |
| 1.2.0 | blocwerk `dc04a8b` (pre-release `1.28.0-4`) | `GET /api/v1/info` with the contract versions the server implements and still serves; the document describes the client header, the version headers on every answer and the `426` for a client that is too old |
| 1.3.0 | blocwerk `88b49c0` (`v1.28.0`) | wall-training labels: merge and split holds, each with a preview, and undo of such a change |
| 1.6.0 | blocwerk `0131b39` (`v1.29.0`) | a gym's own grades and its setting plan; what a person reads before Wall Training, and that they read it |
| 1.20.0 | blocwerk `v1.30.0` | every operation says what it answers; a wall's place in its gym, new walls for a gym, a gym's invitations, reports, bars and hidden style tags; the kiosk's climber; a wall's switch and photos for Wall Training, its holds' pull direction, squeeze and "right"; the recognition of a photo while it runs, and the pull directions it suggests |
| 1.21.0 | blocwerk `v1.30.1` | while a photo's recognition is watched: whether the server still works on the pull directions that are missing (`directionsPending`); an update of a panel's holds can keep a suggested pull direction unless somebody was faster (`pullWasSuggested`), or remove it (`dropProposedPull`) |
| 1.22.0 | blocwerk, the release after `v1.30.1` | no new route or field. `deleted` in a panel's batch also takes the `clientId` of a hold whose saved id never arrived, and such an id is then used up: a later add with it puts no hold on the wall. The same `clientId` added and deleted in one batch is refused (400). A wall's unsure links can be settled together (`UnsureLink`) |
| 1.23.0 | blocwerk `v1.32.0` | how many walls of your own you have and may have, and asking for another one (`/walls/allowance`, `/walls/requests`); opening a gym answers with one that may be the same (409) unless `addAnyway` is sent; the feed also answers for a gym section and tells of changed grade discussions (`discussion.changed`) |
| 1.24.0 | blocwerk `v1.33.0` | what waits for the signed-in person's answer, as a list and as a count for a badge (`/me/attention`, `/me/attention/count`); a deleted gym is not found everywhere, its climbs stay with their people |
| 1.26.0 | blocwerk `v1.34.0` | includes 1.25.0, which no release served: how a hold product mounts, its set, prices per region, link and picture, which one of a set a hold is and how it is mounted, a wall's own version of a product (`GET /walls/{wallId}/hold-products/{productId}`); and whether a wall's photos are read only on its own runners |
| 1.27.0 | blocwerk `v1.36.0` | a hold's 3D shape on a product or on one hold of its set, for a wall: send, take away, read (`/walls/{wallId}/hold-products/{productId}/model`), and the list `models` on a product |
| 1.28.0 | blocwerk `v1.37.0` | who asks to join a wall: the request says that the person was told (`showsAccount`), the caller's own state has `account` (name, e-mail address, whether it is confirmed), and a pending request and its entry under `/me/attention` have `email` and `emailConfirmed` |

**1.4.0 and 1.5.0 were never served.** The numbers were used on feature branches only, each by two branches with
different content; `0131b39` merged them together, from 1.3.0 straight to 1.6.0. They have no snapshot, and no server
will ever name them.

**1.7.0 to 1.19.0 were in no release.** Pre-releases of `1.30.0` served some of them (1.8.0, 1.11.0, 1.12.0 and 1.18.0);
the others were on main or on feature branches only. They have no snapshot: 1.20.0 is the next one a release serves.

**Snapshots are kept**, and a released one never changes (the tests pin its sha256). One may go only after no server
serves it.

**blocwerk's CI** compares the server's current description with every snapshot from the oldest version the server
still serves up, and with the base branch's file, and fails the pull request on a breaking change
(`build/check-api-contract.sh`; it reads this repository at the commit in `build/api-contract/contracts.ref`). It can
only see what the description says: a response field is covered only where the response is typed, and most responses
are not yet.

The version rules are in [`docs/versioning.md`](../../docs/versioning.md#the-app-api).

## Adding a snapshot

1. A server change that alters the description raises the server's contract version (blocwerk releases up to 1.27.1
   wrote `v1`).
2. After the merge, copy `docs/openapi/blocwerk-v1.json` here as `app-api-<version>.json`, the version being its
   `info.version`; add its table row and its sha256 in `tests/test_app_api.py`.
3. `make test-python` checks the file name against `info.version`, and that no operation (method and path)
   disappeared within a major version. Parameters, fields and response codes are not checked here.
