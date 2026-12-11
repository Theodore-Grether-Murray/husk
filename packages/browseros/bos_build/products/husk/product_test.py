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
