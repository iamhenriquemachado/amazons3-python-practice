# S3 Data Pipeline

A Python pipeline that picks up files from an S3 `staging/` prefix, processes them,
and moves each one to `archive/` (success) or `error/` (failure).

It is the starting point for an event-driven data lake on AWS
(S3 → Lambda → Parquet → Glue → Athena). See `docs/LEARNING_NOTES.md`.

## Layout

```
s3_pipeline/
  config.py      settings loaded from environment variables
  storage.py     S3Storage: list, download, move
  processing.py  what to do with one downloaded file
  pipeline.py    run(): staging -> process -> archive/error
  main.py        entry point wiring it all together
tests/           pytest + moto (fake S3, no AWS account needed)
```

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env   # then set S3_BUCKET
```

## Run

```powershell
pytest                      # tests, fully offline
python -m s3_pipeline.main  # against your real bucket (needs AWS credentials)
```

## Configuration

| Variable            | Default      | Meaning                               |
|---------------------|--------------|---------------------------------------|
| `S3_BUCKET`         | (required)   | Bucket to read from and write to      |
| `S3_STAGING_PREFIX` | `staging/`   | Where new files land                  |
| `S3_ARCHIVE_PREFIX` | `archive/`   | Successfully processed files          |
| `S3_ERROR_PREFIX`   | `error/`     | Files that failed processing          |
| `LOCAL_STORAGE_DIR` | `data/temp`  | Local scratch space for downloads     |
