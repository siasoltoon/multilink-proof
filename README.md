# MultiLink Proof

A proof-of-concept that creates one ZIP from multiple **locally generated test files**, optionally uploads it to an S3-compatible Fil One bucket, and verifies the upload by downloading it back and comparing SHA-256.

> This repository is public. Never commit credentials, private URLs, presigned URLs, or real user files. Do not print secrets or signed URLs in Actions logs.

## What this proof checks

1. Creates a ZIP containing three harmless text samples.
2. Checks archive integrity and member count.
3. Optionally uploads the ZIP to Fil One using its S3-compatible API.
4. Checks remote object size.
5. Downloads the object back inside the temporary runner and compares SHA-256.
6. Publishes only the harmless ZIP and a report as a short-lived Actions artifact.

It does **not** fetch arbitrary URLs, act as a CDN, provide permanent hosting, generate presigned URLs, or integrate with URLDL. This proof uses generated test data only.

## GitHub configuration

Add these repository **Actions variables**:

| Name | Example |
|---|---|
| `S3_ENDPOINT_URL` | `https://s3.eu-west-1.filonecontent.com` |
| `S3_REGION` | `eu-west-1` |
| `S3_BUCKET` | your bucket name |

Add these repository **Actions secrets**:

| Name | Value |
|---|---|
| `S3_ACCESS_KEY_ID` | Fil One S3 access key |
| `S3_SECRET_ACCESS_KEY` | Fil One S3 secret key |

Use a bucket-restricted key with the minimum permissions required. Never place real values in README, workflow YAML, Issues, or logs.

## Run

1. Open **Actions** in this repository.
2. Select **MultiLink ZIP and S3 Proof**.
3. Select **Run workflow**.
4. First run with `upload_to_s3=false` to validate ZIP generation only.
5. After adding the variables and secrets, run again with `upload_to_s3=true`.

The S3 run writes to:

`MultiLink/proof/multilink-proof-sample.zip`

The object is not deleted automatically. Remove it manually from Fil One when no longer needed.

## Important limits

- GitHub-hosted runners are temporary, not permanent web servers.
- The Actions artifact expires after 7 days; the Fil One object remains until manually deleted or removed by a storage lifecycle policy.
- No presigned URL is generated or exposed by this workflow.
- Test only files you own or are authorized to distribute, and follow the destination service's terms.

## Local run

```bash
python -m pip install -r requirements.txt
python scripts/proof.py
```

For a local S3 test, configure environment variables privately and set `UPLOAD_TO_S3=true`.
