import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import compare_versions, load_devices, verdict


def device(platform="iOS", version="17.2", encrypted=True,
           jailbroken=False, enrolled=True):
    return {"device_id": "MD-1", "user": "u", "platform": platform,
            "os_version": version, "encrypted": encrypted,
            "jailbroken": jailbroken, "enrolled": enrolled}


class TestMobileDeviceComplianceChecker(unittest.TestCase):
    def test_compliant_device(self):
        label, detail = verdict(device())
        self.assertEqual(label, "COMPLIANT")
        self.assertIn("enrolled, encrypted, OS up to date", detail)

    def test_ios_below_minimum_is_non_compliant(self):
        label, detail = verdict(device(version="16.7"))
        self.assertEqual(label, "NON-COMPLIANT")
        self.assertIn("outdated OS, minimum is iOS 17.0", detail)

    def test_ios_at_minimum_is_compliant(self):
        self.assertEqual(verdict(device(version="17.0"))[0], "COMPLIANT")

    def test_android_below_minimum_is_non_compliant(self):
        label, detail = verdict(device(platform="Android", version="13"))
        self.assertEqual(label, "NON-COMPLIANT")
        self.assertIn("minimum is Android 14", detail)

    def test_android_14_is_compliant(self):
        self.assertEqual(
            verdict(device(platform="Android", version="14"))[0],
            "COMPLIANT")

    def test_not_enrolled_is_non_compliant(self):
        label, detail = verdict(device(enrolled=False))
        self.assertEqual(label, "NON-COMPLIANT")
        self.assertIn("not enrolled in MDM", detail)

    def test_jailbroken_is_non_compliant(self):
        label, detail = verdict(device(jailbroken=True))
        self.assertEqual(label, "NON-COMPLIANT")
        self.assertIn("jailbroken or rooted", detail)

    def test_not_encrypted_is_non_compliant(self):
        label, detail = verdict(device(encrypted=False))
        self.assertEqual(label, "NON-COMPLIANT")
        self.assertIn("not encrypted", detail)

    def test_all_problems_listed_together(self):
        label, detail = verdict(device(version="16.0", encrypted=False,
                                       jailbroken=True, enrolled=False))
        self.assertEqual(label, "NON-COMPLIANT")
        self.assertIn("not enrolled in MDM", detail)
        self.assertIn("jailbroken or rooted", detail)
        self.assertIn("not encrypted", detail)
        self.assertIn("outdated OS", detail)

    def test_unsupported_platform_is_unknown(self):
        label, detail = verdict(device(platform="Windows Phone",
                                       version="10"))
        self.assertEqual(label, "UNKNOWN")
        self.assertIn("unsupported platform", detail)

    def test_unreadable_version_is_unknown(self):
        label, _ = verdict(device(version="soon"))
        self.assertEqual(label, "UNKNOWN")

    def test_version_comparison_pads_short_versions(self):
        self.assertEqual(compare_versions((14,), (14, 0)), 0)
        self.assertEqual(compare_versions((17, 2), (17, 0)), 1)
        self.assertEqual(compare_versions((16, 7), (17, 0)), -1)

    def test_load_devices_reads_sample(self):
        devices = load_devices(
            os.path.join(os.path.dirname(__file__), "sample-devices.csv"))
        self.assertEqual(len(devices), 8)
        labels = [verdict(d)[0] for d in devices]
        self.assertEqual(labels.count("COMPLIANT"), 3)
        self.assertEqual(labels.count("NON-COMPLIANT"), 5)


if __name__ == "__main__":
    unittest.main()
