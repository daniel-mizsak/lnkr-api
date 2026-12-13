"""
Cloudflare R2 backups.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import pulumi
import pulumi_cloudflare as cloudflare

BACKUP_PREFIX = "application-database/"
LOCK_SECONDS = 30 * 24 * 60 * 60
MULTIPART_UPLOAD_ABORT_SECONDS = 7 * 24 * 60 * 60
RETENTION_SECONDS = 90 * 24 * 60 * 60


def create_backup_bucket(account_id: str, bucket_name: str) -> cloudflare.R2Bucket:
    """Create the backup bucket and configure its lock and lifecycle rules."""
    bucket = cloudflare.R2Bucket(
        "r2_bucket_lnkr_api_backup",
        account_id=account_id,
        name=bucket_name,
        location="eeur",
        storage_class="Standard",
        opts=pulumi.ResourceOptions(protect=True),
    )

    # A compromised VPS cannot replace or delete a recent backup.
    cloudflare.R2BucketLock(
        "r2_bucket_lnkr_api_backup_lock",
        account_id=account_id,
        bucket_name=bucket.name,
        rules=[
            {
                "id": f"lock-{BACKUP_PREFIX.rstrip('/')}-30-days",
                "condition": {
                    "max_age_seconds": LOCK_SECONDS,
                    "type": "Age",
                },
                "enabled": True,
                "prefix": BACKUP_PREFIX,
            }
        ],
        opts=pulumi.ResourceOptions(protect=True),
    )

    # Each encrypted dump is independent, so R2 can safely delete it after the retention window.
    cloudflare.R2BucketLifecycle(
        "r2_bucket_lnkr_api_backup_lifecycle",
        account_id=account_id,
        bucket_name=bucket.name,
        rules=[
            {
                "id": f"delete-{BACKUP_PREFIX.rstrip('/')}-after-90-days",
                "conditions": {"prefix": BACKUP_PREFIX},
                "abort_multipart_uploads_transition": {
                    "condition": {
                        "max_age": MULTIPART_UPLOAD_ABORT_SECONDS,
                        "type": "Age",
                    },
                },
                "delete_objects_transition": {
                    "condition": {
                        "max_age": RETENTION_SECONDS,
                        "type": "Age",
                    },
                },
                "enabled": True,
            }
        ],
        opts=pulumi.ResourceOptions(protect=True),
    )

    return bucket
