#!/usr/bin/env python3
"""Husk builds its server and app extension from this repo with Husk switches on."""

import unittest
from pathlib import Path

from bos_build.core.products import HUSK_EXTENSION_ID
from bos_build.products.resource_sources import source_resources_for_product
from bos_build.release.extensions.specs import spec_by_name
from bos_build.release.server_resources import server_build_command


class HuskReleaseWiringTest(unittest.TestCase):
    def test_husk_server_is_built_with_the_husk_feature(self):
        command, _ = server_build_command("husk", "darwin-arm64", Path("/a"), Path("/t"))
        self.assertIn("--features", command)
        self.assertEqual(command[command.index("--features") + 1], "husk")

    def test_neo_server_build_is_unchanged(self):
        command, _ = server_build_command("browserclaw", "darwin-arm64", Path("/a"), Path("/t"))
        self.assertNotIn("--features", command)

    def test_husk_source_resources(self):
        r = source_resources_for_product("husk")
        self.assertEqual(r.server_component, "claw-server-rust")
        self.assertEqual(r.extension_name, "husk")
        self.assertEqual(r.onboarding_component, "claw-onboard")
        self.assertEqual(r.external_extension_names, ())  # no BrowserOS bug reporter

    def test_husk_extension_spec(self):
        spec = spec_by_name("husk")
        self.assertEqual(spec.extension_id, HUSK_EXTENSION_ID)
        self.assertIn("VITE_HUSK=1", spec.build)
        self.assertEqual(spec.dist_path, "apps/claw-app/dist/chrome-mv3")
        self.assertEqual(spec.signing_key_env, "HUSK_EXTENSION_KEY")
        self.assertEqual(spec.required_env, ())  # no analytics key needed


if __name__ == "__main__":
    unittest.main()
