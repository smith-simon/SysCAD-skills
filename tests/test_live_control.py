import csv
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import live_control as lc

PROJECT = r"C:\Work\Plant.spf\Project.spj"
INSTANCE = {"pid": 10, "started": "2026-12-31T10:00:00", "exe": r"C:\SysCAD139\bin\SysCAD93.exe"}
GOOD_AUTH = {"copilot_session": "cs1", "syscad_pid": 10,
             "syscad_started": "2026-12-31T10:00:00", "project": PROJECT}


class FakeBoundary:
    """Mimics SysCAD: ReportTags writes Tag,Value rows; blank value for unknown tags."""

    def __init__(self, instances=None, project=PROJECT, version="139.37100",
                 values=None, complete=True):
        self._instances = [INSTANCE] if instances is None else instances
        self.project, self.version = project, version
        self.values = values or {}
        self.complete = complete
        self.dispatched = []
        self.waited = []

    def instances(self):
        return self._instances

    def dispatch(self, exe, script_path):
        with open(script_path) as f:
            text = f.read()
        self.dispatched.append(text)
        last = text.strip().splitlines()[-1]
        template, output = [p.strip().strip('"') for p in last[last.index("(") + 1:-1].split(",")[1:]]
        with open(template, newline="") as f:
            tags = [r[0] for r in csv.reader(f)][1:]
        known = {"PlantModel.System.PrjFile": self.project,
                 "PlantModel.System.Version": self.version, **self.values}
        if self.complete:
            with open(output, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Tag", "Value"])
                for t in tags:
                    w.writerow([t, known.get(t, "")])

    def wait_for_report(self, path, timeout):
        self.waited.append(path)
        return os.path.exists(path)


class LiveReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_report(self, boundary, tags=("Feed.Qm (t/h)",), auth=GOOD_AUTH, session="cs1",
                   workspace=PROJECT):
        return lc.report_tags(boundary, list(tags), run_dir=self.tmp.name, workspace_project=workspace,
                              authorization=auth, copilot_session=session, timeout=1)

    def test_refuses_without_authorization(self):
        b = FakeBoundary()
        r = self.run_report(b, auth=None)
        self.assertEqual(r["status"], "refused")
        self.assertEqual(b.dispatched, [])

    def test_refuses_when_syscad_closed(self):
        b = FakeBoundary(instances=[])
        r = self.run_report(b)
        self.assertEqual(r["status"], "refused")
        self.assertIn("not running", r["reason"])
        self.assertEqual(b.dispatched, [])

    def test_refuses_with_two_instances(self):
        b = FakeBoundary(instances=[INSTANCE, dict(INSTANCE, pid=11)])
        r = self.run_report(b)
        self.assertEqual(r["status"], "refused")
        self.assertIn("2", r["reason"])
        self.assertEqual(b.dispatched, [])

    def test_new_copilot_session_or_syscad_session_needs_authorization(self):
        for kwargs in ({"session": "cs2"},
                       {"auth": dict(GOOD_AUTH, syscad_pid=99)},
                       {"auth": dict(GOOD_AUTH, syscad_started="2026-12-31T11:00:00")}):
            b = FakeBoundary()
            r = self.run_report(b, **kwargs)
            self.assertEqual(r["status"], "needs-authorization", kwargs)
            self.assertEqual(b.dispatched, [])

    def test_other_project_than_workspace_is_reported_without_reading_tags(self):
        b = FakeBoundary(project=r"C:\Other\Other.spf\Project.spj")
        r = self.run_report(b)
        self.assertEqual(r["status"], "project-mismatch")
        self.assertEqual(r["loaded_project"], r"C:\Other\Other.spf\Project.spj")
        self.assertEqual(len(b.dispatched), 1)  # identity read only

    def test_project_changed_since_authorization_needs_authorization(self):
        other = r"C:\Other\Other.spf\Project.spj"
        b = FakeBoundary(project=other)
        r = self.run_report(b, workspace=other)
        self.assertEqual(r["status"], "needs-authorization")

    def test_workspace_may_be_the_spf_folder(self):
        b = FakeBoundary(values={"Feed.Qm (t/h)": "50"})
        r = self.run_report(b, workspace=r"C:\Work\Plant.spf")
        self.assertEqual(r["status"], "ok")

    def test_build_before_139_37057_is_refused_and_untested_build_warns(self):
        r = self.run_report(FakeBoundary(version="139.37056"))
        self.assertEqual(r["status"], "refused")
        r = self.run_report(FakeBoundary(version="139.37088", values={"Feed.Qm (t/h)": "5"}))
        self.assertEqual(r["status"], "ok")
        self.assertTrue(any("untested" in w for w in r["warnings"]))
        r = self.run_report(FakeBoundary(version="139.37100", values={"Feed.Qm (t/h)": "5"}))
        self.assertEqual(r["warnings"], [])

    def test_reports_values_and_flags_misspelled_tag_as_failed_not_blank(self):
        b = FakeBoundary(values={"Feed.Qm (t/h)": "50"})
        r = self.run_report(b, tags=["Feed.Qm (t/h)", "Fedd.Qm (t/h)"])
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["tags"]["Feed.Qm (t/h)"], {"status": "ok", "value": "50"})
        self.assertEqual(r["tags"]["Fedd.Qm (t/h)"], {"status": "failed", "value": None})

    def test_each_script_ends_with_report_to_new_unique_file(self):
        b = FakeBoundary(values={"Feed.Qm (t/h)": "50"})
        self.run_report(b)
        self.run_report(b)
        outs = [s.strip().splitlines()[-1] for s in b.dispatched]
        self.assertTrue(all(o.startswith("ReportTags(") for o in outs))
        self.assertEqual(len(set(outs)), 4)

    def test_timeout_is_reported_and_not_resubmitted(self):
        b = FakeBoundary(complete=False)
        r = self.run_report(b)
        self.assertEqual(r["status"], "timeout")
        self.assertEqual(len(b.dispatched), 1)

    def test_disallowed_commands_are_refused_before_dispatch(self):
        b = FakeBoundary()
        for cmd in ("LoadProject(x.spf)", "StartSolve()", "WaitTime(5)", "Exit()", "Bogus()",
                    "SaveProject()", "LoadScenario(a.scn)"):
            with self.assertRaises(lc.Refused, msg=cmd):
                lc.dispatch_script(b, INSTANCE, self.tmp.name, [cmd])
        self.assertEqual(b.dispatched, [])

    def test_allowed_commands_pass_classification(self):
        for cmd in ("SetTag(A.B (t/h), 1)", "SolveUntilCount(1)", "ReportConditions(x.csv)",
                    "SaveScenario(new.scn)", "; comment", ""):
            self.assertIsNone(lc.check_command(cmd))


class WaitForReportTests(unittest.TestCase):
    def test_incomplete_or_missing_report_is_not_complete(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.csv")
            self.assertFalse(lc.wait_until_complete(p, timeout=0.2, poll=0.05))
            with open(p, "w") as f:
                f.write("Tag,Value\nA,1\n")
            self.assertTrue(lc.wait_until_complete(p, timeout=1, poll=0.05))


if __name__ == "__main__":
    unittest.main()
