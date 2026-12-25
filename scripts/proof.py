#!/usr/bin/env python3
"""Create a harmless sample ZIP and optionally verify an S3-compatible upload."""
from __future__ import annotations
import hashlib, json, os, tempfile, zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "proof-output"
ZIP_PATH = OUT / "multilink-proof-sample.zip"

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def make_sample_zip():
    OUT.mkdir(parents=True, exist_ok=True)
    samples = {
        "sample/part-01.txt": "MultiLink proof sample file 1\n",
        "sample/part-02.txt": "MultiLink proof sample file 2\n",
        "sample/part-03.txt": "MultiLink proof sample file 3\n",
    }
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, body in samples.items():
            archive.writestr(name, body.encode("utf-8"))
    with zipfile.ZipFile(ZIP_PATH) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"ZIP integrity failed: {bad}")
        if len(archive.namelist()) != len(samples):
            raise RuntimeError("ZIP member count mismatch")
    return ZIP_PATH, sha256_file(ZIP_PATH), ZIP_PATH.stat().st_size

def s3_client():
    import boto3
    from botocore.config import Config
    endpoint = os.environ.get("S3_ENDPOINT_URL", "").strip()
    region = os.environ.get("S3_REGION", "eu-west-1").strip()
    access = os.environ.get("S3_ACCESS_KEY_ID", "").strip()
    secret = os.environ.get("S3_SECRET_ACCESS_KEY", "").strip()
    if not all((endpoint, region, access, secret)):
        raise RuntimeError("Missing S3 endpoint, region, access key, or secret key.")
    return boto3.client(
        "s3", endpoint_url=endpoint, region_name=region,
        aws_access_key_id=access, aws_secret_access_key=secret,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )

def upload_and_verify(path: Path, expected_sha: str, expected_size: int):
    bucket = os.environ.get("S3_BUCKET", "").strip()
    prefix = os.environ.get("S3_PREFIX", "MultiLink/proof").strip().strip("/")
    if not bucket:
        raise RuntimeError("Missing S3_BUCKET.")
    key = f"{prefix}/multilink-proof-sample.zip"
    client = s3_client()
    client.upload_file(str(path), bucket, key, ExtraArgs={"ContentType": "application/zip"})
    head = client.head_object(Bucket=bucket, Key=key)
    remote_size = int(head["ContentLength"])
    if remote_size != expected_size:
        raise RuntimeError(f"Remote size mismatch: local={expected_size}, remote={remote_size}")
    with tempfile.TemporaryDirectory() as temp_dir:
        downloaded = Path(temp_dir) / "roundtrip.zip"
        client.download_file(bucket, key, str(downloaded))
        if sha256_file(downloaded) != expected_sha:
            raise RuntimeError("SHA-256 mismatch after S3 round trip.")
    return {"upload": "success", "bucket": bucket, "key": key,
            "size_bytes": remote_size, "sha256": expected_sha,
            "roundtrip_sha256_match": True}

def main():
    path, digest, size = make_sample_zip()
    result = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "zip": path.name, "size_bytes": size, "sha256": digest,
        "zip_integrity": "passed", "sample_members": 3,
    }
    if os.environ.get("UPLOAD_TO_S3", "false").lower() == "true":
        result["s3"] = upload_and_verify(path, digest, size)
    else:
        result["s3"] = {"upload": "skipped", "reason": "UPLOAD_TO_S3 is not true"}
    (OUT / "proof-report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
