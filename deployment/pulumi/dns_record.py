"""
Cloudflare DNS.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import pulumi
import pulumi_cloudflare as cloudflare


def create_dns_record(
    zone_id: str,
    hostname: str,
    tunnel_config: cloudflare.ZeroTrustTunnelCloudflaredConfig,
) -> cloudflare.DnsRecord:
    """Route the API hostname through the configured tunnel."""
    return cloudflare.DnsRecord(
        "dns_record_lnkr_api",
        zone_id=zone_id,
        name=hostname,
        type="CNAME",
        content=pulumi.Output.format("{}.cfargotunnel.com", tunnel_config.tunnel_id),
        proxied=True,
        ttl=1,  # Automatic TTL.
        opts=pulumi.ResourceOptions(protect=True),
    )
