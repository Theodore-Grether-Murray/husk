#!/usr/bin/env python3
"""Husk — the browser that does the task for you.

A rebranded BrowserOS neo: gn_product stays "browserclaw" so every neo
behavior in the Chromium patches applies; only identity changes.
"""

from ...core.products import HUSK_EXTENSION_ID, ProductDescriptor

HUSK_PRODUCT = ProductDescriptor.define(
    id="husk",
    display_name="Husk",
    windows_installer_guid="{6E0D9A4C-3B71-4F0E-9D5A-8C2B7E41F3A6}",
    summary="The browser that does the task for you",
    description="Husk is a Chromium-based browser with a built-in AI agent.",
    mac_bundle_domain="com.huskbrowser",
    company="Husk",
    homepage_url="https://huskbrowser.com/",
    support_url="https://huskbrowser.com/help",
    bugtracker_url="https://github.com/Theodore-Grether-Murray/husk/issues",
    required_extensions=((HUSK_EXTENSION_ID, "Husk app"),),
    gn_product="browserclaw",
    server_bundle_ids=("browserclaw-server",),
    extra_gn_args=('browseros_product_dir_name_override = "Husk"',),
)
