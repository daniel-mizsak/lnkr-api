"""
Cloudflare Zero Trust Tunnel.

Copyright (C) 2026 "Daniel Mizsak" <daniel@mizsak.com>
"""

import pulumi
import pulumi_cloudflare as cloudflare


def create_tunnel(account_id: str, stack: str) -> cloudflare.ZeroTrustTunnelCloudflared:
    """Create the remotely managed tunnel for the stack."""
    return cloudflare.ZeroTrustTunnelCloudflared(
        "zero_trust_tunnel_cloudflared_lnkr_api",
        account_id=account_id,
        name=f"lnkr-api-{stack.lower()}",
        config_src="cloudflare",
        opts=pulumi.ResourceOptions(protect=True),
    )


def configure_tunnel(
    account_id: str,
    tunnel_id: pulumi.Input[str],
    hostname: str,
) -> cloudflare.ZeroTrustTunnelCloudflaredConfig:
    """Route API requests to Traefik's internal HTTP entry point."""
    return cloudflare.ZeroTrustTunnelCloudflaredConfig(
        "zero_trust_tunnel_cloudflared_config_lnkr_api",
        account_id=account_id,
        tunnel_id=tunnel_id,
        config={
            "ingresses": [
                # In Cloudflare, manually enable Always Use HTTPS under SSL/TLS → Edge Certificates for lnkr.by.
                {"hostname": hostname, "service": "http://traefik:8081"},
                {"service": "http_status:404"},
            ],
        },
    )
