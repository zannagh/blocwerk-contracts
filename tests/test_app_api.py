"""The app API snapshots are unchanged, valid, named after their version, and lose no operation within a major."""
import hashlib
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


FOLDER = OPENAPI / "app-api"
# A released snapshot never changes and is only removed on purpose: add each new one here.
RELEASED = {
    "app-api-1.0.0.json": "38d4083c13c6c372506c0ba842a2e6417c3c7c24be2d6d8b645ddf60781011a2",
    "app-api-1.1.0.json": "f30f5b2bd37651566e2ca41c73a18f4947b71fe67dbebb17d80b8064e657bb0c",
    "app-api-1.2.0.json": "d1acf5912a8ac8997ff7763c2a1d8de4a1270846bc4a05ff6ef6e165602a6ee9",
    "app-api-1.3.0.json": "ca0c5654aee1234d4ec7c2295593d1eee051e6a460ef06450d9e83852f1a43cb",
    "app-api-1.6.0.json": "9b9a5682dcdf263e44f0c60a37ec80751cb5f690b0a25aaab643908c2d8750fe",
    "app-api-1.20.0.json": "43da04984ea0c437e81c1ff8e2ffa6c08e925c1ae6e430112b5061f4884dbb3f",
    "app-api-1.21.0.json": "54cfc34b7aa8a15a547b173f5b94c54db0b01e1f672e530e7f2a8007c86f5142",
    "app-api-1.22.0.json": "6a778c7e6eb5844028de20147af54194e302b46b2e3e43d68ed156f7635f7a50",
    "app-api-1.23.0.json": "a94e6540b76780ab388ae448460d5e0cf33d00d8dd083a3188afcb3ef51dceac",
    "app-api-1.24.0.json": "e07befdafdf03883b624cccc6bbefc108816600d0c60c8b55703ba90d088670d",
    "app-api-1.26.0.json": "83668f9a7eaac765b4043616475b9a7d5f4c668f517997f077a899fef984784f",
    "app-api-1.27.0.json": "ce71607e86e6584117ab4fffe77e7a6da913c2edbeeb0c88c0475d13a9bb1599",
    "app-api-1.28.0.json": "a361a8fb8f6a81eb530c9a5fb0924c62dae78a560a42cf45ef9a8cd1f67a24a2",
}
SNAPSHOTS = sorted((p for p in FOLDER.glob("*") if p.name != "README.md"), key=version_of)


def operations(spec):
    return {(method, re.sub(r"\{[^}]+\}", "{}", path)) for path, item in spec["paths"].items() for method in item if method in METHODS}


def test_the_released_snapshots_are_all_there_and_unchanged():
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in SNAPSHOTS} == RELEASED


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
