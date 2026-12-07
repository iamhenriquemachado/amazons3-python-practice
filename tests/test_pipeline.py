from s3_pipeline.pipeline import run
from s3_pipeline.processing import process_file
from tests.conftest import BUCKET


def keys(storage):
    return sorted(storage.list_keys(""))


def test_good_csv_is_archived(s3, storage, settings):
    s3.put_object(Bucket=BUCKET, Key="staging/sales.csv", Body=b"id,amount\n1,10\n2,20\n")

    run(storage, settings, process_file)

    assert keys(storage) == ["archive/sales.csv"]


def test_unsupported_file_goes_to_error(s3, storage, settings):
    s3.put_object(Bucket=BUCKET, Key="staging/notes.txt", Body=b"hello")

    run(storage, settings, process_file)

    assert keys(storage) == ["error/notes.txt"]


def test_broken_csv_goes_to_error_and_others_still_succeed(s3, storage, settings):
    s3.put_object(Bucket=BUCKET, Key="staging/empty.csv", Body=b"")
    s3.put_object(Bucket=BUCKET, Key="staging/ok.csv", Body=b"id\n1\n")

    run(storage, settings, process_file)

    assert keys(storage) == ["archive/ok.csv", "error/empty.csv"]


def test_nested_keys_keep_their_subpath(s3, storage, settings):
    s3.put_object(Bucket=BUCKET, Key="staging/2026/12/a.csv", Body=b"id\n1\n")

    run(storage, settings, process_file)

    assert keys(storage) == ["archive/2026/12/a.csv"]


def test_local_temp_files_are_cleaned_up(s3, storage, settings, tmp_path):
    s3.put_object(Bucket=BUCKET, Key="staging/a.csv", Body=b"id\n1\n")
    s3.put_object(Bucket=BUCKET, Key="staging/b.txt", Body=b"x")

    run(storage, settings, process_file)

    assert [p for p in tmp_path.rglob("*") if p.is_file()] == []


def test_on_error_is_called_only_for_failed_files(s3, storage, settings):
    s3.put_object(Bucket=BUCKET, Key="staging/ok.csv", Body=b"id\n1\n")
    s3.put_object(Bucket=BUCKET, Key="staging/bad.txt", Body=b"x")
    failed = []

    run(storage, settings, process_file, on_error=failed.append)

    assert failed == ["staging/bad.txt"]


def test_failing_notifier_does_not_stop_the_run(s3, storage, settings):
    s3.put_object(Bucket=BUCKET, Key="staging/a.txt", Body=b"x")
    s3.put_object(Bucket=BUCKET, Key="staging/b.csv", Body=b"id\n1\n")

    def broken_notifier(key):
        raise RuntimeError("webhook down")

    run(storage, settings, process_file, on_error=broken_notifier)

    assert keys(storage) == ["archive/b.csv", "error/a.txt"]
