# S3 Data Pipeline

A Python batch job that processes files dropped into an Amazon S3 bucket.

For every object under `staging/` it:

1. downloads the file to a local scratch folder,
2. processes it (currently: reads CSVs with pandas and logs the row count),
3. moves it to `archive/` on success or `error/` on failure,
4. optionally posts a Slack alert for each failure.

One bad file never stops the run, and the folder structure under `staging/` is kept
(`staging/2026/12/sales.csv` → `archive/2026/12/sales.csv`).

This is a learning project and the first step toward an event-driven data lake on AWS
(S3 → Lambda → Parquet → Glue → Athena).

## What I learned

### Amazon S3
- S3 has no real folders. A "folder" is a key prefix (`staging/`), and the console creates
  0-byte "folder marker" objects (`staging/`) that code has to skip.
- S3 has no rename or move. A move is a `copy` followed by a `delete_object`.
- Listing returns at most 1,000 keys per call, so listing must use a paginator
  (`list_objects_v2`).
- Using prefixes as workflow states (`staging/` → `archive/` / `error/`) makes it
  easy to see what was processed and what failed, and to re-run failed files.

### boto3 and AWS credentials
- Credentials come from the default chain (environment variables, then
  `~/.aws/credentials` profiles), selected with `AWS_PROFILE`. No keys in the code or in `.env`.
- `AWS_ENDPOINT_URL` points every boto3 call at another endpoint, such as a local fake S3.
- Access is limited with a least-privilege IAM policy scoped to one bucket.

### Secrets
- The Slack webhook URL is stored in AWS Secrets Manager. The repo and `.env` hold only
  the secret's *name*, and the URL lives only in memory during a run.
- `.gitignore` blocks `.env`, credential and key files from being committed.

### Code design
- Configuration comes from environment variables (loaded from `.env` with `python-dotenv`)
  into a frozen dataclass, and fails fast if `S3_BUCKET` is missing.
- Clients are passed into classes (`S3Storage(s3_client, bucket)`) instead of being created
  inside them, so tests can pass in a fake one.
- The processing step is a plain function passed to `run()`, so it can change
  (for example to write Parquet) without touching the S3 logic.
- Errors are isolated per file: a failing file goes to `error/`, a failing Slack alert is
  logged, and the run continues in both cases.
- Downloads keep the key's path, so files with the same name in different prefixes
  don't overwrite each other. A key that would escape the scratch folder (`../`) is refused.
- Temporary local files are always deleted (`finally` block).

### Testing without AWS
- `moto` (`mock_aws`) fakes S3 and Secrets Manager in memory, so the test suite runs offline
  and costs nothing.
- An autouse fixture sets fake credentials, so a test can never reach a real account by
  accident.
- `moto_server` runs a fake S3 over HTTP for manual end-to-end runs
  (`scripts/local_s3.py` seeds and lists it).

## Project layout

```
s3_pipeline/
  config.py        settings loaded from environment variables
  storage.py       S3Storage: list, download, move
  processing.py    what to do with one downloaded file
  pipeline.py      run(): staging -> process -> archive/error
  notifier.py      SlackNotifier: posts to a Slack incoming webhook
  secret_store.py  reads a JSON secret from Secrets Manager
  main.py          entry point that wires everything together
scripts/
  local_s3.py      seed / list a local moto S3 server
samples/           example input files (valid, empty, unsupported)
tests/             pytest + moto
```

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env   # then set S3_BUCKET and AWS_PROFILE
```

## Run

**Tests (offline):**

```powershell
pytest
```

**Against a real bucket:** upload files to the staging prefix, then run the pipeline.

```powershell
aws s3 cp samples\sales.csv s3://<your-bucket>/staging/sales.csv
python -m s3_pipeline.main
aws s3 ls s3://<your-bucket>/ --recursive
```

**Against a local fake S3 (no AWS account needed):**

```powershell
# Terminal 1
moto_server -p 5000

# Terminal 2
$env:AWS_ENDPOINT_URL = "http://localhost:5000"
$env:S3_BUCKET = "demo-bucket"
python scripts/local_s3.py seed   # upload samples/ into staging/
python -m s3_pipeline.main
python scripts/local_s3.py ls     # files are now in archive/ or error/
```

## Configuration

| Variable            | Default     | Meaning                                              |
|---------------------|-------------|------------------------------------------------------|
| `S3_BUCKET`         | (required)  | Bucket to read from and write to                     |
| `S3_STAGING_PREFIX` | `staging/`  | Where new files land                                 |
| `S3_ARCHIVE_PREFIX` | `archive/`  | Successfully processed files                         |
| `S3_ERROR_PREFIX`   | `error/`    | Files that failed processing                         |
| `LOCAL_STORAGE_DIR` | `data/temp` | Local scratch space for downloads                    |
| `AWS_PROFILE`       | (none)      | `~/.aws` profile boto3 uses                          |
| `SLACK_SECRET_ID`   | (none)      | Secrets Manager secret name with `{"webhook_url"}`; alerts are off when unset |

## Next steps

- Write processed data as Parquet to a `curated/` prefix, partitioned by date.
- Trigger the pipeline with AWS Lambda on S3 upload events instead of running it by hand.
- Catalog the data with AWS Glue and query it with Athena.
- Add monitoring (CloudWatch, SNS) and rebuild the infrastructure with AWS CDK.
