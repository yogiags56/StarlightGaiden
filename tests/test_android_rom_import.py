import importlib.util
from pathlib import Path
import unittest
SCRIPT = Path(__file__).resolve().parents[1] / "integration/regaiden-recomp/apply_android_rom_import.py"
spec = importlib.util.spec_from_file_location("android_rom_import", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
FIXTURE = """import java.io.FileOutputStream;\nclass GameActivity {\n    private void handlePickedRomUri(Uri uri) {\n        OLD_IMPORT_BODY\n    }\n    private void showErrorDialog(String message) {}\n}\n"""
class AndroidRomImportIntegrationTests(unittest.TestCase):
    def test_streaming_validation_and_staging(self):
        result = module.transform(FIXTURE)
        for token in ("STARLIGHTGAIDEN_ATOMIC_ROM_IMPORT", "MessageDigest.getInstance",
                      "RE_GAIDEN_ROM_SIZE", "out.getFD().sync()", ".importing", ".previous"):
            self.assertIn(token, result)
        self.assertNotIn("OLD_IMPORT_BODY", result)
    def test_transform_is_idempotent(self):
        once = module.transform(FIXTURE)
        self.assertEqual(module.transform(once), once)
    def test_missing_or_ambiguous_anchor_fails_closed(self):
        with self.assertRaises(RuntimeError): module.transform("class GameActivity {}")
        with self.assertRaises(RuntimeError):
            module.transform(FIXTURE.replace("import java.io.FileOutputStream;\n",
                                             "import java.io.FileOutputStream;\n" * 2))
if __name__ == "__main__": unittest.main()
