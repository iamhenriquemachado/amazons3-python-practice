# Learning Notes

## Phase 0: Foundation

**Python packages.** A folder becomes an importable package when its name is a valid
identifier (`s3_pipeline`, not `s3-pipeline`) and it has an `__init__.py`. Use absolute
imports (`from s3_pipeline.storage import S3Storage`) and run with
`python -m s3_pipeline.main` from the repo root.

**Virtual environments.** `.venv` holds this project's packages, isolated from other
projects. `requirements.txt` is the runtime list (this is what Lambda will need later);
`requirements-dev.txt` adds test-only tools.

**S3 has no folders.** A key is one flat string: `staging/2026/a.csv`. The `/` is only a
convention that the console shows as folders. "Moving" an object is really
*copy + delete*. That's why keys must be handled as full paths, and why a key can
contain `../` (path traversal) and must be validated before writing to disk.

**Fail loudly.** A pipeline must never treat "skipped" as "succeeded". Unsupported or
broken files raise an exception and end up in `error/` where a human can see them.

**Clean up.** Delete temp files in a `finally:` block. In Lambda, `/tmp` is small and is
reused between invocations, so leaks build up across calls.

**Mocking AWS with moto.** `mock_aws()` intercepts boto3 and simulates S3 in memory.
The real code runs unchanged; tests are free, fast and need no account. Fake
credentials in the test setup guarantee a test can never touch real AWS.

**Regression tests.** Write a test that reproduces a bug, then fix it. The test keeps
the bug from coming back.

### Exercise
Add support for `.json` files in `processing.py` (hint: `pd.read_json`) and write a
test proving a JSON file ends up in `archive/`.
