#!/usr/bin/env python3
"""Golden test for the Husk product descriptor."""

import unittest

from bos_build.core.products import HUSK_EXTENSION_ID
from bos_build.products import PRODUCTS


class HuskProductTest(unittest.TestCase):
    def test_husk_descriptor(self):
        p = PRODUCTS["husk"]
        self.assertEqual(p.gn_product, "browserclaw")
        self.assertEqual((p.display_name, p.dev_display_name), ("Husk", "Husk Dev"))
        self.assertEqual(p.company_full_name, "Husk")
        self.assertEqual(p.mac.bundle_id, "com.huskbrowser.Husk")
        self.assertEqual(p.mac.dev_bundle_id, "com.huskbrowser.dev.Husk")
        self.assertEqual(p.mac.framework_name, "Husk Framework.framework")
        self.assertEqual(p.mac.dmg_volume_name, "Husk")
        self.assertEqual((p.artifact_prefix, p.release_prefix), ("Husk", "husk"))
        self.assertEqual(p.homepage_url, "https://huskbrowser.com/")
        self.assertEqual(p.required_extension_ids, ((HUSK_EXTENSION_ID, "Husk app"),))
        self.assertEqual(p.server_bundle_ids, ("browserclaw-server",))
        self.assertNotIn(
            "browseros", (p.homepage_url + p.support_url + p.bugtracker_url).lower()
        )

    def test_husk_extension_id_shape(self):
        self.assertRegex(HUSK_EXTENSION_ID, r"^[a-p]{32}$")


if __name__ == "__main__":
    unittest.main()


class HuskGnArgsTest(unittest.TestCase):
    def _ctx(self, build_type):
        from pathlib import Path

        from bos_build.core.context import Context
        from bos_build.lib.paths import get_package_root

        return Context(
            root_dir=get_package_root(),
            chromium_src=Path("/nonexistent-src"),
            architecture="arm64",
            build_type=build_type,
            product=PRODUCTS["husk"],
        )

    def test_husk_gn_args_select_neo_with_husk_identity(self):
        for build_type in ("debug", "release"):
            with self.subTest(build_type=build_type):
                args = self._ctx(build_type).get_product_gn_args()
                self.assertIn('browseros_product = "browserclaw"', args)
                self.assertIn('browseros_product_dir_name_override = "Husk"', args)

    def test_other_products_get_no_husk_override(self):
        from bos_build.core.products import get_product_descriptor

        for pid in ("browseros", "browserclaw"):
            self.assertEqual(get_product_descriptor(pid).extra_gn_args, ())
