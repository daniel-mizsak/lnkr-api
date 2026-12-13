"""
Services for lnkr-api.

- Cloudflare R2
- Cloudflare Zero Trust Tunnel
- Cloudflare DNS

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import os

import pulumi
from backup import create_backup_bucket
from dns_record import create_dns_record
from tunnel import configure_tunnel, create_tunnel

account_id = os.environ["CLOUDFLARE_ACCOUNT_ID"]
stack = pulumi.get_stack()
hostname = pulumi.Config().require("hostname")

create_backup_bucket(account_id, os.environ["CLOUDFLARE_BUCKET_NAME"])
tunnel = create_tunnel(account_id, stack)
tunnel_config = configure_tunnel(account_id, tunnel.id, hostname)
create_dns_record(
    zone_id=os.environ["CLOUDFLARE_ZONE_ID"],
    hostname=hostname,
    tunnel_config=tunnel_config,
)
