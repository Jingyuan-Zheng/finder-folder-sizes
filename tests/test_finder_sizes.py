import importlib.machinery
import importlib.util
import plistlib
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "finder-sizes"
LOADER = importlib.machinery.SourceFileLoader("finder_sizes", str(SCRIPT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
finder_sizes = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(finder_sizes)


class BinaryPlistPatchTests(unittest.TestCase):
    @staticmethod
    def apply_patch(payload):
        patch = finder_sizes.false_boolean_patch(payload)
        if patch is None:
            return payload
        offset, old_reference, new_reference = patch
        changed = bytearray(payload)
        assert changed[offset : offset + len(old_reference)] == old_reference
        changed[offset : offset + len(old_reference)] = new_reference
        return bytes(changed)

    def test_enables_only_calculate_all_sizes_with_shared_booleans(self):
        original = {
            "showIconPreview": True,
            "calculateAllSizes": False,
            "anotherFalseSetting": False,
            "useRelativeDates": True,
        }
        payload = plistlib.dumps(original, fmt=plistlib.FMT_BINARY, sort_keys=False)

        changed = plistlib.loads(self.apply_patch(payload))

        self.assertTrue(changed["calculateAllSizes"])
        self.assertFalse(changed["anotherFalseSetting"])
        self.assertTrue(changed["showIconPreview"])
        self.assertTrue(changed["useRelativeDates"])

    def test_already_enabled_record_requires_no_patch(self):
        payload = plistlib.dumps(
            {"calculateAllSizes": True, "showIconPreview": True},
            fmt=plistlib.FMT_BINARY,
            sort_keys=False,
        )

        self.assertIsNone(finder_sizes.false_boolean_patch(payload))

    def test_missing_field_is_rejected(self):
        payload = plistlib.dumps(
            {"showIconPreview": True},
            fmt=plistlib.FMT_BINARY,
            sort_keys=False,
        )

        with self.assertRaisesRegex(ValueError, "field is missing"):
            finder_sizes.false_boolean_patch(payload)


if __name__ == "__main__":
    unittest.main()
