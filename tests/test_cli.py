import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Console(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def cli(self, *args, stdin="", error=False):
        p = subprocess.run([sys.executable, ROOT/"scripts/play.py", *args],
                           input=stdin, cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, 2 if error else 0, p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        return p.stderr if error else p.stdout

    def test_interactive_zh(self):
        result = self.cli(stdin="访谈；研发；销售\n分支 测试\n休息\n读档 main\n成绩\n重开 再来\n离开\n")
        self.assertIn("离线模拟", result)
        self.assertIn("4,240", result)
        self.assertIn("OK W1", self.cli("check","saves/main.json"))
        self.assertIn("OK W2", self.cli("check","saves/测试.json"))
        self.assertIn("OK W0", self.cli("check","saves/再来.json"))

    def test_interactive_en(self):
        result = self.cli("play","demo.json","--lang","en","--scenario","applause",
                          stdin="talk;sell\nrest\nexit\nquit\n")
        self.assertIn("No buyer budget", result)
        self.assertIn("Closed voluntarily", result)
        self.assertIn("Offline simulation", result)

    def test_batch(self):
        self.cli("new", "a.json","--lang","en")
        self.cli("step","a.json","talk;build;sell")
        self.cli("fork","a.json","b.json")
        v = json.loads(self.cli("step","a.json","talk;intro;negotiate;sell","--json"))
        self.assertEqual(len(v["history"]),1)
        self.assertEqual(len(json.loads((self.root/"a.json").read_text())["history"]),2)
        self.cli("step","b.json","talk;intro;sell")
        self.assertIn("+325", self.cli("compare","a.json","b.json"))
        self.assertIn("3,925", self.cli("card","a.json"))
        self.cli("fork","a.json","old.json","--week","1")
        self.assertIn("OK W1", self.cli("check","old.json"))
        self.cli("restart","a.json","new.json")
        self.assertIn("OK W0", self.cli("check","new.json"))

    def test_sector_view_and_save(self):
        self.cli("new","a.json","--industry","SaaS","--seed","14","--cofounder","yes")
        view = json.loads(self.cli("step","a.json","访谈；销售","--json"))
        self.assertEqual(view["renewal_schedule"]["5"], {"accounts":1, "potential":720})
        self.assertEqual(view["partner_bp"],3000)
        self.assertNotIn("contracts",view)
        self.assertEqual(len(json.loads((self.root/"a.json").read_text())["contracts"]),1)
        self.assertIn("W5",self.cli("show","a.json"))
        self.assertIn("OK W1",self.cli("check","a.json"))

    def test_file_preserved(self):
        self.cli("new","a.json","--cash","405")
        path = self.root/"a.json"
        data = path.read_bytes()
        self.cli("new","a.json",error=True)
        self.cli("step","a.json","build",error=True)
        self.cli("fork","a.json","a.json",error=True)
        self.cli("play","a.json","--seed","2",error=True)
        self.assertEqual(path.read_bytes(),data)
        path.write_text('{"history": []}')
        self.cli("step","a.json","rest",error=True)
        self.assertEqual(path.read_text(),'{"history": []}')


class Distribution(unittest.TestCase):
    def test_skill_entry(self):
        skill = (ROOT/"SKILL.md").read_text()
        head = skill.split("---")[1]
        self.assertIn("name: foundersim", head)
        self.assertIn("description:", head)
        self.assertLess(len(skill.splitlines()), 500)

    def test_distribution_license(self):
        license_text = (ROOT/"LICENSE").read_text(encoding="utf8")
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("Copyright (c) 2026 FounderSim contributors", license_text)
        self.assertIn("license: MIT", (ROOT/"SKILL.md").read_text(encoding="utf8").split("---")[1])
        for name in ("README.md","README.zh-CN.md"):
            self.assertIn("](LICENSE)", (ROOT/name).read_text(encoding="utf8"))

    def test_links(self):
        import re
        for path in ROOT.rglob("*.md"):
            if ".venv" in path.parts:
                continue
            for ref in re.findall(r"\]\(([^)#]+)\)", path.read_text()):
                if "://" not in ref:
                    self.assertTrue((path.parent/ref).is_file(), (path, ref))
