import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WISHCTL = ROOT / "scripts" / "wishctl.py"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(WISHCTL), *args], text=True, capture_output=True, encoding="utf-8", cwd=cwd)


class WishctlTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = str(Path(self.tmp.name) / "wishdir")

    def tearDown(self):
        self.tmp.cleanup()

    def new(self):
        r = run("new", "我想做一个 USB 5V 供电的 555 呼吸灯板", "--dir", self.root)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return Path(self.root)

    def test_new_creates_workspace_and_state(self):
        root = self.new()
        for name in ("wish.md", "spec.md", "design.md", "BOM.csv", "state.json", "report.md"):
            self.assertTrue((root / name).exists(), name)
        s = json.loads((root / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(s["schema_version"], 1)
        self.assertEqual(s["stage"], "intake")
        self.assertIn("555 呼吸灯板", s["wish"])

    def test_requirement_gate(self):
        root = self.new()
        r = run("gate", str(root))
        self.assertEqual(r.returncode, 1)
        r = run("add-req", str(root), "--text", "5V USB 输入带上保护", "--accept", "接 5V 时工作；反接不损坏", cwd=str(root))
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run("gate", str(root))
        self.assertEqual(r.returncode, 1)  # no locks yet
        r = run("lock", str(root), "只用 USB 5V，不做市电")
        self.assertEqual(r.returncode, 0)
        r = run("gate", str(root))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_change_record_and_decision(self):
        root = self.new()
        r = run("change", str(root), "把指示灯换成 RGB")
        self.assertEqual(r.returncode, 0)
        self.assertTrue((root / "changes" / "CHG-001.md").exists())
        s = json.loads((root / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(len(s["changes"]), 1)
        self.assertEqual(s["changes"][0]["id"], "CHG-001")
        self.assertEqual(run("decide", str(root), "先用 555 固定功能方案").returncode, 0)
        s = json.loads((root / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(s["decisions"][0]["id"], "D1")

    def test_verify_with_fake_doctor(self):
        root = self.new()
        fake_home = Path(self.tmp.name) / "fake_doctor_home"
        pkg = fake_home / "eprj_doctor"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "__main__.py").write_text(
            "import json,sys\n"
            "if '--out' in sys.argv: open(sys.argv[sys.argv.index('--out')+1],'w').write('stub report')\n"
            "print(json.dumps({'summary': {'error': 0, 'warning': 0}, 'findings': []}))\n",
            encoding="utf-8",
        )
        (root / "hardware" / "demo.eprj3").mkdir()
        r = run("verify", str(root), "--project", str(root / "hardware" / "demo.eprj3"), "--doctor-home", str(fake_home))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        s = json.loads((root / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(s["stage"], "verify-passed")
        self.assertTrue((root / "evidence" / "eprj-doctor.json").exists())
        self.assertTrue((root / "evidence" / "eprj-doctor.md").exists())
        self.assertFalse(s["last_verification"]["official_checked"])
        self.assertIsNone(s["last_verification"]["official_error"])


if __name__ == "__main__":
    unittest.main()
