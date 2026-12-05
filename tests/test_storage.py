import pytest

from tests.conftest import BUCKET


def test_move_removes_original(s3, storage):
    s3.put_object(Bucket=BUCKET, Key="uploads/a.csv", Body=b"x")

    storage.move("uploads/a.csv", "processed/a.csv")

    assert list(storage.list_keys("")) == ["processed/a.csv"]


def test_list_keys_skips_folder_markers(s3, storage):
    s3.put_object(Bucket=BUCKET, Key="staging/", Body=b"")
    s3.put_object(Bucket=BUCKET, Key="staging/a.csv", Body=b"x")

    assert list(storage.list_keys("staging/")) == ["staging/a.csv"]


def test_download_keeps_key_path_so_same_names_dont_collide(s3, storage, tmp_path):
    s3.put_object(Bucket=BUCKET, Key="staging/a/x.csv", Body=b"from a")
    s3.put_object(Bucket=BUCKET, Key="staging/b/x.csv", Body=b"from b")

    path_a = storage.download("staging/a/x.csv", str(tmp_path))
    path_b = storage.download("staging/b/x.csv", str(tmp_path))

    assert path_a != path_b
    assert path_a.read_bytes() == b"from a"
    assert path_b.read_bytes() == b"from b"


def test_download_rejects_path_traversal(s3, storage, tmp_path):
    with pytest.raises(ValueError):
        storage.download("staging/../../evil.csv", str(tmp_path / "work"))
