import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "examples" / "led-indicator-5v"
EPRJ = EX / "hardware" / "led-indicator-5v.eprj3"


class ExampleArtifactsTests(unittest.TestCase):
    def test_final_state_and_validation_summary(self):
        state = json.loads((EX / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["stage"], "verify-passed")
        self.assertEqual(len(state["requirements"]), 4)
        self.assertEqual(state["requirements"][-1]["id"], "R4")
        report = json.loads((EX / "evidence" / "eprj-doctor.json").read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["error"], 0)
        self.assertEqual(report["summary"]["warning"], 0)
        self.assertEqual(report["official_validation"]["summary"]["error"], 0)
        self.assertEqual(report["official_validation"]["summary"]["warning"], 0)

    def test_project_and_manufacturing_exports_exist(self):
        for rel in (
            "led-indicator-5v.eprj3",
            "sch/Schematic1/P1.esch2",
            "pcb/PCB1.epcb2",
        ):
            self.assertGreater((EPRJ / rel).stat().st_size, 100, rel)
        for rel in (
            "wish-bom.csv",
            "wish-netlist.json",
            "led-indicator-5v-pick-and-place.xlsx",
            "led-indicator-5v-gerber.zip",
            "pcb-info.txt",
        ):
            self.assertGreater((EX / "exports" / rel).stat().st_size, 100, rel)

    def test_gerber_zip_contains_expected_files(self):
        with zipfile.ZipFile(EX / "exports" / "led-indicator-5v-gerber.zip") as z:
            names = set(z.namelist())
            self.assertIn("Gerber_TopLayer.GTL", names)
            self.assertIn("Gerber_BoardOutlineLayer.GKO", names)
            self.assertIn("Drill_PTH_Through.DRL", names)
            self.assertIsNone(z.testzip())

    def test_pcb_record_has_track_and_outline(self):
        text = (EPRJ / "pcb" / "PCB1.epcb2").read_text(encoding="utf-8")
        self.assertIn('"layerId":11', text)  # BOARD_OUTLINE polyline
        self.assertIn("debabe121c9714c1", text)
        self.assertIn('"netName":"GND"', text)
        self.assertIn("7ddc69b13caac679", text)


if __name__ == "__main__":
    unittest.main()
