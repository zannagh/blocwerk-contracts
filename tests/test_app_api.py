"""The app API snapshots are valid, named after their version, and only grow within a major version."""
import re

import pytest
from conftest import OPENAPI, load
from openapi_spec_validator import validate

NAME = re.compile(r"app-api-(\d+)\.(\d+)\.(\d+)\.json")
METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def version_of(path):
    match = NAME.fullmatch(path.name)
    assert match, f"{path.name}: not app-api-<major>.<minor>.<patch>.json"
    return tuple(int(part) for part in match.groups())


SNAPSHOTS = sorted((OPENAPI / "app-api").glob("*.json"), key=version_of)


def operations(spec):
    return {(method, path) for path, item in spec["paths"].items() for method in item if method in METHODS}


def test_there_is_a_snapshot():
    assert SNAPSHOTS


@pytest.mark.parametrize("path", SNAPSHOTS, ids=[p.name for p in SNAPSHOTS])
def test_snapshot_is_valid_and_named_after_its_version(path):
    spec = load(path)
    if path.name == "app-api-1.0.0.json":
        # The released description gives this enum of names a numeric default; the wire value is the name.
        assert spec["components"]["schemas"]["SplatQuality"].pop("default") == 1
    validate(spec)
    assert spec["info"]["version"] == ".".join(str(part) for part in version_of(path))


def test_no_operation_disappears_within_a_major_version():
    for older, newer in zip(SNAPSHOTS, SNAPSHOTS[1:]):
        if version_of(older)[0] != version_of(newer)[0]:
            continue
        missing = operations(load(older)) - operations(load(newer))
        assert not missing, f"{newer.name} lost operations of {older.name}: {sorted(missing)}"
