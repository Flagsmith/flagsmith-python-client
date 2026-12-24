import json

import pytest
from pyfakefs.fake_filesystem import FakeFilesystem

from flagsmith import Flagsmith
from flagsmith.offline_handlers import LocalFileHandler


def test_local_file_handler(
    fs: FakeFilesystem,
    environment_json: str,
) -> None:
    # Given
    environment_document_file_path = "/some/path/environment.json"
    fs.create_file(environment_document_file_path, contents=environment_json)
    local_file_handler = LocalFileHandler(environment_document_file_path)

    # When
    result = local_file_handler.get_environment()

    # Then
    assert result == json.loads(environment_json)


def test_local_file_handler__invalid_contents__raises_expected(
    fs: FakeFilesystem,
) -> None:
    # Given
    environment_document_file_path = "/some/path/environment.json"
    fs.create_file(environment_document_file_path, contents="{}")

    # When & Then
    with pytest.raises(KeyError):
        LocalFileHandler(environment_document_file_path)


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_offline_flags_preserve_unicode_from_local_file(
    fs: FakeFilesystem, environment_json: str, encoding: str
) -> None:
    # Given
    document = json.loads(environment_json)
    value = "Café"
    feature = next(
        state
        for state in document["feature_states"]
        if state["feature"]["name"] == "some_feature"
    )
    feature["feature_state_value"] = value
    path = "/some/path/environment.json"
    fs.create_file(
        path, contents=json.dumps(document, ensure_ascii=False).encode(encoding)
    )

    # When
    client = Flagsmith(offline_mode=True, offline_handler=LocalFileHandler(path))
    flags = client.get_environment_flags()

    # Then
    assert flags.get_feature_value("some_feature") == value
