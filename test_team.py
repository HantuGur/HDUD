"""Cek penyimpanan tim tanpa membaca data asli."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import team


class TeamTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.private = Path(tmp.name) / ".streamlit" / "tim.json"
        self.public = Path(tmp.name) / "tim-publik.json"
        for k, v in [("PRIVATE", self.private), ("PUBLIC", self.public)]:
            p = patch.object(team, k, v)
            p.start()
            self.addCleanup(p.stop)
        self.example = {
            "group": "07",
            "kelas": "Kelas A",
            "members": [{"name": "Uji", "id": "00102"}],
        }

    @patch.object(team, "editable", return_value=True)
    def test_save_and_reload(self, _):
        team.store(self.example)
        self.assertEqual(team.load()["members"][0]["id"], "00102")
        self.assertEqual(len(team.load()["members"]), 3)
        self.assertEqual(team.load()["group"], "07")
        team.store({})
        self.assertEqual(team.load()["members"][0]["id"], "")

    @patch.object(team, "editable", return_value=False)
    def test_read_only(self, _):
        self.private.parent.mkdir()
        self.private.write_text(json.dumps(self.example))
        self.assertEqual(team.load()["group"], "")
        with self.assertRaises(PermissionError):
            team.store({})
        self.public.write_text(json.dumps({"group": "02"}))
        self.assertEqual(team.load()["group"], "02")
        self.assertEqual(team.load()["members"][0]["name"], "")
