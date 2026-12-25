# MultiLink Proof

A proof-of-concept that creates a ZIP from harmless generated samples, uploads it to Fil One (S3-compatible), and verifies both the S3 round trip and a presigned HTTP download.

> Make this repository **Private** before exposing a signed URL. A presigned URL is a bearer credential: anyone who obtains it can download the object until expiry. Never commit credentials, signed URLs, or real user files.

## What this proof checks

1. Creates a ZIP containing three harmless text samples.
2. Checks archive integrity and member count.
3. Uploads the ZIP to Fil One.
4. Checks remote size, downloads it through the S3 API, and compares SHA-256.
5. Generates a GET presigned URL valid for 10 minutes.
6. Downloads through that exact HTTP URL and checks status, size, and SHA-256.
7. Displays the URL in the Actions run summary only when the repository is private.

The signed URL is never included in the JSON report, ZIP artifact, or console logs. In a public repository it is generated and tested internally but deliberately not exposed.

## GitHub configuration

Add these Actions **variables**:

| Name | Example |
|---|---|
| `S3_ENDPOINT_URL` | `https://s3.eu-west-1.filonecontent.com` |
| `S3_REGION` | `eu-west-1` |
| `S3_BUCKET` | your bucket name |

Add these Actions **secrets**:

| Name | Value |
|---|---|
| `S3_ACCESS_KEY_ID` | Fil One S3 access key |
| `S3_SECRET_ACCESS_KEY` | Fil One S3 secret key |

Use a bucket-restricted key with the minimum permissions required. Never place real values in README, workflow YAML, Issues, or logs.

## Run

1. Make this repository **Private** before exposing a signed URL.
2. Open **Actions** and select **MultiLink ZIP and S3 Proof**.
3. Select **Run workflow** and set `upload_to_s3=true`.
4. Wait for the job to complete.
5. In the run summary, copy the temporary URL and immediately test it with IDM. It expires after 10 minutes.
6. If it expires, run the workflow again.

For a public repository, the workflow still performs the HTTP download verification but does not reveal the signed URL.

## Storage behavior and limits

- Object key: `MultiLink/proof/multilink-proof-sample.zip`.
- The object is not deleted automatically. Remove it manually from Fil One when no longer needed.
- GitHub-hosted runners are temporary, not permanent web servers.
- The ZIP and JSON report artifact expires after 7 days.
- This is a technical proof using generated sample data only. Test only files you own or are authorized to distribute, and follow the destination service's terms.

## Local run

```bash
python -m pip install -r requirements.txt
python scripts/proof.py
```

For a local S3 test, configure environment variables privately and set `UPLOAD_TO_S3=true`. The URL is not exposed locally unless `EXPOSE_PRESIGNED_URL=true` is explicitly set.
