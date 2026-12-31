import csv
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import live_control as lc

PROJECT = r"C:\Work\Plant.spf\Project.spj"
INSTANCE = {"pid": 10, "started": "2026-12-31T10:00:00", "exe": r"C:\SysCAD139\bin\SysCAD93.exe"}
GOOD_AUTH = {"copilot_session": "cs1", "syscad_pid": 10,
             "syscad_started": "2026-12-31T10:00:00", "project": PROJECT}


class FakeBoundary:
    """Mimics SysCAD: ReportTags writes Tag,Value rows; blank value for unknown tags."""

    def __init__(self, instances=None, project=PROJECT, version="139.37100",
                 values=None, complete=True, dispatch_error=None):
        self._instances = [INSTANCE] if instances is None else instances
        self.project, self.version = project, version
        self.values = values or {}
        self.complete = complete
        self.dispatch_error = dispatch_error
        self.dispatched = []
        self.waited = []

    def instances(self):
        return self._instances

    def dispatch(self, exe, script_path):
        with open(script_path) as f:
            text = f.read()
        self.dispatched.append(text)
        if self.dispatch_error:
            raise self.dispatch_error
        report, marker = text.strip().splitlines()
        args = lambda line: [p.strip().strip('"') for p in line[line.index("(") + 1:-1].split(",")]
        _, template, output = args(report)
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
            open(args(marker)[0], "w").close()  # Conditions export may be empty

    def wait_for_report(self, path, timeout):
        self.waited.append(path)
        return os.path.exists(path)

class LiveReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_report(self, boundary, tags=("Feed.Qm (t/h)",), auth=GOOD_AUTH, session="cs1",
                   workspace=PROJECT, state=None):
        state = state or tempfile.mkdtemp(dir=self.tmp.name)
        return lc.report_tags(boundary, list(tags), run_dir=self.tmp.name, workspace_project=workspace,
                              authorization=auth, copilot_session=session, timeout=1, state_dir=state)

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

    def test_each_script_ends_with_condition_marker_to_new_unique_file(self):
        b = FakeBoundary(values={"Feed.Qm (t/h)": "50"})
        self.run_report(b)
        self.run_report(b)
        last = [s.strip().splitlines()[-1] for s in b.dispatched]
        self.assertTrue(all(o.startswith("ReportConditions(") for o in last))
        self.assertEqual(len(set(last)), 4)
        self.assertEqual(len(b.waited), 8)  # marker and tag report, for each of 4 scripts

    def test_timeout_is_reported_and_not_resubmitted(self):
        b = FakeBoundary(complete=False)
        r = self.run_report(b)
        self.assertEqual(r["status"], "timeout")
        self.assertEqual(len(b.dispatched), 1)

    def test_dispatch_timeout_or_failure_is_uncertain_and_not_resubmitted(self):
        for err in (lc.DispatchTimeout("sender timed out"), lc.DispatchError("exit 1")):
            b = FakeBoundary(dispatch_error=err)
            r = self.run_report(b)
            self.assertEqual(r["status"], "uncertain", err)
            self.assertIn("not resubmitted", r["reason"])
            self.assertEqual(len(b.dispatched), 1)

    def test_report_that_cannot_be_parsed_after_marker_is_uncertain(self):
        class Bad(FakeBoundary):
            def dispatch(self, exe, script_path):
                super().dispatch(exe, script_path)
                out = [l for l in self.dispatched[-1].splitlines() if l.startswith("ReportTags")][0]
                with open(out.split('"')[3], "w") as f:
                    f.write("garbage")
        r = self.run_report(Bad())
        self.assertEqual(r["status"], "uncertain")

    def test_disallowed_commands_are_refused_before_dispatch(self):
        b = FakeBoundary()
        for cmd in ("LoadProject(x.spf)", "StartSolve()", "WaitTime(5)", "Exit()", "Bogus()",
                    "SaveProject()", "LoadScenario(a.scn)"):
            with self.assertRaises(lc.Refused, msg=cmd):
                lc.dispatch_script(b, INSTANCE, self.tmp.name, [cmd])
        self.assertEqual(b.dispatched, [])

    def test_one_fully_validated_command_per_line_no_newline_injection(self):
        b = FakeBoundary()
        bad = ("SolveUntilCount(1)\nLoadProject(x.spf)", "SolveUntilCount(1)\r\nExit()",
               "SolveUntilCount(1)\rExit()", "SolveUntilCount(1)\x0bExit()",
               "SolveUntilCount(1)\u2028Exit()", "SolveUntilCount(1)\x85Exit()",
               "SolveUntilCount(1) Exit()", "SolveUntilCount(1);ok\nExit()",
               "SetTag(A.B (t/h), 1) LoadProject(x.spf)", "SolveUntilCount(1", "SolveUntilCount",
               "SolveUntilCount (1)x")
        for cmd in bad:
            with self.assertRaises(lc.Refused, msg=repr(cmd)):
                lc.dispatch_script(b, INSTANCE, self.tmp.name, [cmd])
        with self.assertRaises(lc.Refused):
            _ = lc._report_script(self.tmp.name, ["Good (t/h)\nExit()"])
        self.assertEqual(b.dispatched, [])

    def test_allowed_commands_pass_classification(self):
        for cmd in ("SetTag(A.B (t/h), 1)", "SolveUntilCount(1)", "ReportConditions(x.csv)",
                    'ReportTags(TagList, "C:\\a b\\t.csv", "C:\\a b\\o.csv")',
                    'SetTag(A.B (t/h), ")")', "SolveUntilCount(1) ; trailing comment",
                    "SaveScenario(new.scn)", "; comment", ""):
            self.assertIsNone(lc.check_command(cmd), cmd)


class SysCADBoundaryDispatchTests(unittest.TestCase):
    """Real dispatch code against a stand-in sender; SysCAD is never involved."""

    def sender(self, d, body):
        p = os.path.join(d, "sender.cmd")
        with open(p, "w") as f:
            f.write("@echo off\r\n" + body + "\r\n")
        return p

    def test_slow_sender_raises_timeout_and_is_not_killed(self):
        with tempfile.TemporaryDirectory() as d:
            exe = self.sender(d, "ping -n 4 127.0.0.1 >nul")
            started = time.monotonic()
            with self.assertRaises(lc.DispatchTimeout):
                lc.SysCADBoundary(dispatch_timeout=0.3).dispatch(exe, os.path.join(d, "s.ssc"))
            self.assertLess(time.monotonic() - started, 2)

    def test_nonzero_sender_exit_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(lc.DispatchError):
                lc.SysCADBoundary(dispatch_timeout=5).dispatch(self.sender(d, "exit /b 3"),
                                                              os.path.join(d, "s.ssc"))


class OneScriptAtATimeTests(unittest.TestCase):
    """Serialization is per SysCAD instance, shared by every helper process via the state dir."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = os.path.join(self.tmp.name, "state")

    def call(self, boundary, auth=GOOD_AUTH, state=None, tags=("Feed.Qm (t/h)",)):
        return lc.report_tags(boundary, list(tags), run_dir=tempfile.mkdtemp(dir=self.tmp.name),
                              workspace_project=PROJECT, authorization=auth, copilot_session="cs1",
                              timeout=1, state_dir=state or self.state)

    def test_concurrent_call_is_blocked_while_a_script_is_in_flight(self):
        inner = []

        class Reentrant(FakeBoundary):
            def dispatch(boundary, exe, script_path):
                if not inner:
                    inner.append(self.call(other))
                super().dispatch(exe, script_path)
        other = FakeBoundary()
        r = self.call(Reentrant(values={"Feed.Qm (t/h)": "1"}))
        self.assertEqual(r["status"], "ok")
        self.assertEqual(inner[0]["status"], "blocked")
        self.assertEqual(other.dispatched, [])

    def test_successful_and_refused_calls_release_the_instance(self):
        self.assertEqual(self.call(FakeBoundary(), tags=["bad\nname"])["status"], "refused")
        self.assertEqual(self.call(FakeBoundary(values={"Feed.Qm (t/h)": "1"}))["status"], "ok")
        self.assertEqual(self.call(FakeBoundary(values={"Feed.Qm (t/h)": "1"}))["status"], "ok")

    def test_unresolved_timeouts_block_later_calls_without_dispatch(self):
        for first in (FakeBoundary(dispatch_error=lc.DispatchTimeout("slow")),
                      FakeBoundary(complete=False)):
            state = tempfile.mkdtemp(dir=self.tmp.name)
            self.assertIn(self.call(first, state=state)["status"], ("uncertain", "timeout"))
            later = FakeBoundary(values={"Feed.Qm (t/h)": "1"})
            r = self.call(later, state=state)
            self.assertEqual(r["status"], "blocked")
            self.assertIn("unresolved", r["reason"])
            self.assertEqual(later.dispatched, [])

    def test_block_survives_the_helper_process_and_applies_across_run_dirs(self):
        code = ("import sys; sys.path[:0]=[r'%s', r'%s']\n"
                "import tests.test_live_control as t, live_control as lc, tempfile\n"
                "r = lc.report_tags(t.FakeBoundary(dispatch_error=lc.DispatchTimeout('x')), ['A (t/h)'],\n"
                "    run_dir=tempfile.mkdtemp(), workspace_project=t.PROJECT, authorization=t.GOOD_AUTH,\n"
                "    copilot_session='cs1', timeout=1, state_dir=r'%s')\n"
                "print(r['status'])\n") % (REPO, os.path.join(REPO, "scripts"), self.state)
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "uncertain", out.stderr)
        later = FakeBoundary(values={"Feed.Qm (t/h)": "1"})
        self.assertEqual(self.call(later)["status"], "blocked")
        self.assertEqual(later.dispatched, [])

    def test_interrupted_dispatch_stays_blocked(self):
        class Interrupted(FakeBoundary):
            def dispatch(self, exe, script_path):
                raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.call(Interrupted())
        later = FakeBoundary()
        self.assertEqual(self.call(later)["status"], "blocked")
        self.assertEqual(later.dispatched, [])

    def block(self):
        self.call(FakeBoundary(dispatch_error=lc.DispatchTimeout("slow")))

    def clear(self, boundary=None, auth=GOOD_AUTH, verified="Watched SysCAD: no script running, solver idle"):
        return lc.clear_block(boundary or FakeBoundary(), auth, "cs1", self.state, verified)

    def test_clearing_a_block_needs_explicit_verification_and_valid_authorization(self):
        self.block()
        for kwargs in ({"verified": ""}, {"verified": "   "}, {"auth": None},
                       {"auth": dict(GOOD_AUTH, syscad_pid=99)}):
            self.assertIn(self.clear(**kwargs)["status"], ("refused", "needs-authorization"), kwargs)
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")
        self.assertEqual(self.clear()["status"], "cleared")
        self.assertEqual(self.call(FakeBoundary(values={"Feed.Qm (t/h)": "1"}))["status"], "ok")

    def test_clearing_never_dispatches(self):
        self.block()
        b = FakeBoundary()
        self.clear(boundary=b)
        self.assertEqual(b.dispatched, [])

    def test_an_uncertain_outcome_blocks_a_newly_authorized_replacement_instance(self):
        self.block()
        new = dict(INSTANCE, pid=11)
        later = FakeBoundary(instances=[new], values={"Feed.Qm (t/h)": "1"})
        r = self.call(later, auth=dict(GOOD_AUTH, syscad_pid=11))
        self.assertEqual(r["status"], "blocked")
        self.assertEqual(later.dispatched, [])

    def test_a_clean_run_does_not_block_a_later_replacement_instance(self):
        self.assertEqual(self.call(FakeBoundary(values={"Feed.Qm (t/h)": "1"}))["status"], "ok")
        new = dict(INSTANCE, pid=11)
        r = self.call(FakeBoundary(instances=[new], values={"Feed.Qm (t/h)": "1"}),
                      auth=dict(GOOD_AUTH, syscad_pid=11))
        self.assertEqual(r["status"], "ok")

    def test_clearing_for_the_replacement_instance_needs_verification_and_no_active_owner(self):
        self.block()
        new = dict(INSTANCE, pid=11)
        auth = dict(GOOD_AUTH, syscad_pid=11)
        b = FakeBoundary(instances=[new])
        self.assertEqual(lc.clear_block(b, auth, "cs1", self.state, "")["status"], "refused")
        self.assertEqual(lc.clear_block(b, auth, "cs1", self.state, "user checked idle")["status"], "cleared")


class LockNamespaceAndOwnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = os.path.join(self.tmp.name, "state")

    def test_every_production_invocation_uses_the_same_lock_namespace(self):
        code = "import sys; sys.path.insert(0, r'%s')\nimport live_control as lc; print(lc.default_state_dir())" % (
            os.path.join(REPO, "scripts"))
        seen = set()
        for i in range(2):
            env = dict(os.environ, LOCALAPPDATA=os.path.join(self.tmp.name, f"la{i}"),
                       TEMP=os.path.join(self.tmp.name, f"t{i}"), USERPROFILE=os.path.join(self.tmp.name, f"u{i}"))
            out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env,
                                 cwd=self.tmp.name)
            seen.add(out.stdout.strip())
        self.assertEqual(len(seen), 1, seen)

    def test_environment_variables_cannot_split_the_lock_namespace(self):
        code = "import sys; sys.path.insert(0, r'%s')\nimport live_control as lc; print(lc.default_state_dir())" % (
            os.path.join(REPO, "scripts"))
        seen = set()
        for i in range(3):
            env = dict(os.environ, PROGRAMDATA=os.path.join(self.tmp.name, f"pd{i}"),
                       ALLUSERSPROFILE=os.path.join(self.tmp.name, f"au{i}"))
            out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env,
                                 cwd=self.tmp.name)
            self.assertEqual(out.returncode, 0, out.stderr)
            seen.add(out.stdout.strip())
        self.assertEqual(len(seen), 1, seen)
        self.assertNotIn(self.tmp.name, seen.pop())

    def test_unresolvable_or_inaccessible_lock_directory_fails_explicitly(self):
        with unittest.mock.patch.object(lc, "_known_folder_program_data",
                                        side_effect=lc.StateDirUnavailable("no known folder")):
            with self.assertRaises(lc.StateDirUnavailable):
                lc.default_state_dir()
            with unittest.mock.patch("sys.stdout"):
                self.assertEqual(lc.main(["clear-block", "--copilot-session", "c",
                                          "--user-verified-idle", "x"]), 1)
        blocked = os.path.join(self.tmp.name, "file")
        open(blocked, "w").close()  # a file where the directory must go
        with unittest.mock.patch.object(lc, "_known_folder_program_data", return_value=blocked):
            with self.assertRaises(lc.StateDirUnavailable):
                lc.default_state_dir()

    def test_cli_has_no_way_to_choose_another_state_dir(self):
        for cmd in (["report-tags", "--copilot-session", "c", "--project", "p", "--run-dir", "r",
                     "--tags", "A"], ["clear-block", "--copilot-session", "c", "--user-verified-idle", "x"]):
            with self.assertRaises(SystemExit), unittest.mock.patch("sys.stderr"):
                lc.main(cmd + ["--state-dir", self.tmp.name])

    def hold_owner_in_other_process(self):
        lock = lc._lock_path(self.state, INSTANCE)
        code = ("import sys; sys.path.insert(0, r'%s')\nimport live_control as lc\n"
                "o = lc._Owner(r'%s'); lc._acquire(r'%s', {'copilot_session': 'other'})\n"
                "print('held', flush=True); sys.stdin.readline()\n") % (
            os.path.join(REPO, "scripts"), lock, lock)
        proc = subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True)
        self.assertEqual(proc.stdout.readline().strip(), "held")
        self.addCleanup(lambda: (proc.stdin.close(), proc.wait()))
        return lock, proc

    def test_clear_block_refuses_while_another_process_owns_the_script(self):
        lock, proc = self.hold_owner_in_other_process()
        r = lc.clear_block(FakeBoundary(), GOOD_AUTH, "cs1", self.state, "user looked, idle")
        self.assertEqual(r["status"], "refused")
        self.assertTrue(os.path.exists(lock))
        later = FakeBoundary()
        r = lc.report_tags(later, ["A (t/h)"], run_dir=tempfile.mkdtemp(dir=self.tmp.name),
                           workspace_project=PROJECT, authorization=GOOD_AUTH, copilot_session="cs1",
                           timeout=1, state_dir=self.state)
        self.assertEqual(r["status"], "blocked")
        self.assertEqual(later.dispatched, [])

    def test_clear_block_works_once_the_owner_process_is_gone(self):
        lock, proc = self.hold_owner_in_other_process()
        proc.stdin.close()
        proc.wait()
        r = lc.clear_block(FakeBoundary(), GOOD_AUTH, "cs1", self.state, "user looked, idle")
        self.assertEqual(r["status"], "cleared")

    def test_clear_block_refuses_during_an_in_process_dispatch(self):
        results = []

        class Clearing(FakeBoundary):
            def dispatch(boundary, exe, script_path):
                results.append(lc.clear_block(FakeBoundary(), GOOD_AUTH, "cs1", self.state, "claimed idle"))
                super().dispatch(exe, script_path)
        r = lc.report_tags(Clearing(values={"A (t/h)": "1"}), ["A (t/h)"],
                           run_dir=tempfile.mkdtemp(dir=self.tmp.name), workspace_project=PROJECT,
                           authorization=GOOD_AUTH, copilot_session="cs1", timeout=1, state_dir=self.state)
        self.assertEqual(r["status"], "ok")
        self.assertEqual(results[0]["status"], "refused")

    def test_owner_taken_before_the_lock_file_so_clear_cannot_race_in(self):
        lock = lc._lock_path(self.state, INSTANCE)
        owner = lc._Owner(lock)
        self.addCleanup(owner.release)
        self.assertFalse(os.path.exists(lock))
        r = lc.clear_block(FakeBoundary(), GOOD_AUTH, "cs1", self.state, "idle")
        self.assertEqual(r["status"], "refused")


class Rewriting(FakeBoundary):
    """After the identity read, replaces the tag report with `rows(tags)` under `header`."""

    def __init__(self, rows, header=("Tag", "Value"), **kw):
        super().__init__(**kw)
        self.rows, self.header = rows, header

    def dispatch(self, exe, script_path):
        super().dispatch(exe, script_path)
        if len(self.dispatched) == 2:
            first = self.dispatched[1].splitlines()[0]
            template, output = [p.strip().strip('"') for p in first[first.index("(") + 1:-1].split(",")][1:]
            with open(template, newline="") as f:
                tags = [r[0] for r in csv.reader(f)][1:]
            identity = [["PlantModel.System.PrjFile", self.project], ["PlantModel.System.Version", self.version]]
            tags = [t for t in tags if t not in dict(identity)]
            with open(output, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(self.header)
                w.writerows(identity + self.rows(tags))


class ReportContentTests(unittest.TestCase):
    TAGS = ["A (t/h)", "B (t/h)"]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = os.path.join(self.tmp.name, "state")

    def call(self, boundary, tags=None):
        return lc.report_tags(boundary, tags or self.TAGS, run_dir=tempfile.mkdtemp(dir=self.tmp.name),
                              workspace_project=PROJECT, authorization=GOOD_AUTH, copilot_session="cs1",
                              timeout=1, state_dir=self.state)

    def test_whitespace_only_and_nan_values_are_failed_but_real_strings_survive(self):
        values = ["   ", "NaN", "nan", "-1.#IND", "Running", "NaNometer", "-1.5"]
        for v in values:
            r = self.call(Rewriting(lambda tags, v=v: [[tags[0], v], [tags[1], "7"]]))
            self.assertEqual(r["status"], "ok", v)
            bad = v.strip() == "" or v.lower() == "nan" or v == "-1.#IND"
            self.assertEqual(r["tags"][self.TAGS[0]]["status"], "failed" if bad else "ok", repr(v))
            if not bad:
                self.assertEqual(r["tags"][self.TAGS[0]]["value"], v)
            self.assertEqual(r["tags"][self.TAGS[1]], {"status": "ok", "value": "7"})

    def test_malformed_ambiguous_reports_are_uncertain_never_ok(self):
        cases = {
            "wrong header": Rewriting(lambda t: [[t[0], "1"], [t[1], "2"]], header=("Name", "Val")),
            "duplicate tag": Rewriting(lambda t: [[t[0], "1"], [t[0], "2"], [t[1], "3"]]),
            "missing tag": Rewriting(lambda t: [[t[0], "1"]]),
            "extra tag": Rewriting(lambda t: [[t[0], "1"], [t[1], "2"], ["Other (t/h)", "3"]]),
            "short row": Rewriting(lambda t: [[t[0], "1"], [t[1]]]),
            "long row": Rewriting(lambda t: [[t[0], "1"], [t[1], "2", "3"]]),
        }
        for name, boundary in cases.items():
            self.setUp()
            r = self.call(boundary)
            self.assertEqual(r["status"], "uncertain", name)
            self.assertNotIn("tags", r, name)

    def test_duplicate_requested_tags_are_refused_before_dispatch(self):
        b = FakeBoundary()
        self.assertEqual(self.call(b, tags=["A (t/h)", "A (t/h)"])["status"], "refused")
        self.assertEqual(b.dispatched, [])

    def test_whitespace_only_identity_values_are_not_accepted(self):
        r = self.call(FakeBoundary(project="   "))
        self.assertEqual(r["status"], "refused")


class ProcessIdentityTests(unittest.TestCase):
    NEW = dict(INSTANCE, pid=11, started="2026-12-31T12:00:00")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = os.path.join(self.tmp.name, "state")

    def call(self, boundary):
        return lc.report_tags(boundary, ["A (t/h)"], run_dir=tempfile.mkdtemp(dir=self.tmp.name),
                              workspace_project=PROJECT, authorization=GOOD_AUTH, copilot_session="cs1",
                              timeout=1, state_dir=self.state)

    def test_project_switched_in_the_same_process_is_never_reported_as_authorized(self):
        class Switching(FakeBoundary):
            def dispatch(self, exe, script_path):
                if self.dispatched:  # after the identity read, the user opens another project
                    self.project = r"C:\Other\Plant.spf\Project.spj"
                super().dispatch(exe, script_path)
        r = self.call(Switching(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")  # the block is retained

    def test_tag_report_itself_carries_the_project_it_was_read_from(self):
        b = FakeBoundary(values={"A (t/h)": "1"})
        self.assertEqual(self.call(b)["status"], "ok")
        with open(b.dispatched[1].splitlines()[0].split('"')[1], newline="") as f:
            asked = [r[0] for r in csv.reader(f)][1:]
        self.assertIn("PlantModel.System.PrjFile", asked)
        self.assertIn("A (t/h)", asked)

    def test_restart_between_identity_and_tag_reads_never_reaches_the_new_instance(self):
        class Restarting(FakeBoundary):
            def instances(self):
                return [ProcessIdentityTests.NEW] if len(self.dispatched) >= 1 else [INSTANCE]
        b = Restarting(values={"A (t/h)": "1"})
        r = self.call(b)
        self.assertNotEqual(r["status"], "ok")
        self.assertEqual(len(b.dispatched), 1)  # only the identity read; the tag script never ran

    def test_identity_is_rechecked_immediately_before_each_dispatch(self):
        class ChangesAtDispatchCheck(FakeBoundary):
            calls = 0

            def instances(self):
                ChangesAtDispatchCheck.calls += 1
                return [INSTANCE] if ChangesAtDispatchCheck.calls == 1 else [ProcessIdentityTests.NEW]
        b = ChangesAtDispatchCheck()
        r = self.call(b)
        self.assertEqual(r["status"], "refused")
        self.assertEqual(b.dispatched, [])
        # refused before dispatch, so nothing is left blocked
        self.assertEqual(self.call(FakeBoundary(values={"A (t/h)": "1"}))["status"], "ok")

    def test_changed_supported_build_is_reported_accurately_with_an_untested_warning(self):
        class Upgrading(FakeBoundary):
            def dispatch(self, exe, script_path):
                if self.dispatched:
                    self.version = "139.37200"
                super().dispatch(exe, script_path)
        r = self.call(Upgrading(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["build"], "139.37200")
        self.assertTrue(any("139.37200" in w and "untested" in w for w in r["warnings"]), r["warnings"])

    def test_build_that_drops_below_the_minimum_is_refused_with_no_values(self):
        class Downgrading(FakeBoundary):
            def dispatch(self, exe, script_path):
                if self.dispatched:
                    self.version = "139.37000"
                super().dispatch(exe, script_path)
        r = self.call(Downgrading(values={"A (t/h)": "1"}))
        self.assertIn(r["status"], ("refused", "needs-authorization"))
        self.assertNotIn("tags", r)

    def test_identity_is_checked_after_every_attempted_dispatch_even_on_timeout_or_failure(self):
        class Restarts(FakeBoundary):
            def instances(self):
                return [ProcessIdentityTests.NEW] if self.dispatched else [INSTANCE]
        for kw in ({"complete": False}, {"dispatch_error": lc.DispatchTimeout("slow")},
                   {"dispatch_error": lc.DispatchError("exit 1")}):
            self.setUp()
            r = self.call(Restarts(**kw))
            self.assertEqual(r["status"], "uncertain", kw)
            self.assertIn("another instance", r["reason"], kw)

    def test_instance_change_during_a_script_is_reported_uncertain_and_blocks(self):
        class RestartsDuringScript(FakeBoundary):
            def instances(self):
                return [ProcessIdentityTests.NEW] if self.dispatched else [INSTANCE]
        r = self.call(RestartsDuringScript())
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertIn("another instance", r["reason"])  # disclosed: a report may exist from a different instance
        later = FakeBoundary()
        self.assertEqual(self.call(later)["status"], "blocked")
        self.assertEqual(later.dispatched, [])

    def test_discovery_failure_after_dispatch_is_uncertain_and_keeps_the_block(self):
        class DiscoveryBreaks(FakeBoundary):
            def instances(self):
                if len(self.dispatched) >= 2:
                    raise OSError("process discovery failed")
                return [INSTANCE]

            def dispatch(self, exe, script_path):
                # only the tag script misbehaves; the identity read (first dispatch) is normal
                second = len(self.dispatched) == 1
                self.complete, err = (self._c or not second), (self._e if second else None)
                self.dispatch_error = err
                super().dispatch(exe, script_path)
        for kw in ({}, {"complete": False}, {"dispatch_error": lc.DispatchError("exit 1")}):
            self.setUp()
            b = DiscoveryBreaks(values={"A (t/h)": "1"})
            b._c, b._e = kw.get("complete", True), kw.get("dispatch_error")
            r = self.call(b)
            self.assertEqual(r["status"], "uncertain", kw)
            self.assertNotIn("tags", r)
            self.assertIn("another instance", r["reason"], kw)
            later = FakeBoundary()
            self.assertEqual(self.call(later)["status"], "blocked", kw)
            self.assertEqual(later.dispatched, [])

    def test_truncated_or_malformed_csv_is_uncertain_never_values(self):
        class Raw(FakeBoundary):
            def __init__(self, tail, **kw):
                super().__init__(**kw)
                self.tail = tail

            def dispatch(self, exe, script_path):
                super().dispatch(exe, script_path)
                if len(self.dispatched) == 2:
                    first = self.dispatched[1].splitlines()[0]
                    output = [p.strip().strip('"') for p in first[first.index("(") + 1:-1].split(",")][2]
                    with open(output, newline="") as f:
                        text = f.read()
                    with open(output, "w", newline="") as f:
                        f.write(text.replace("A (t/h),1", self.tail))
        for tail in ('A (t/h),"42', 'A (t/h),"4"2"'):
            self.setUp()
            r = self.call(Raw(tail, values={"A (t/h)": "1"}))
            self.assertEqual(r["status"], "uncertain", tail)
            self.assertNotIn("tags", r, tail)

    def test_accepted_race_applies_only_to_read_only_report_commands(self):
        # dispatch_script is the only dispatch point: state-changing commands never reach the sender
        for line in ('SetTag(Feed.Qm (t/h), 5)', 'SetTags(a.csv)', 'Solve()', 'SolveUntilTime(10)',
                     'SolveUntilCount(1)', 'SaveScenario(new.scn)', 'ProcessSetTags(a.xlsx)',
                     'SaveProject()', 'RestartHistorian()', 'LoadScenario(a.scn)'):
            b = FakeBoundary()
            with self.assertRaises(lc.Refused, msg=line):
                lc.dispatch_script(b, INSTANCE, tempfile.gettempdir(), [line])
            self.assertEqual(b.dispatched, [])


class AssessScriptTests(unittest.TestCase):
    """Classification before any dispatch (#37). Pure: no boundary is involved."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def assess(self, lines, mode="ProBal"):
        return lc.assess_script(lines, mode)

    def test_refused_commands_are_refused_whatever_else_is_in_the_script(self):
        for cmd in ("LoadProject(x.spf)", "CloseProject()", "Exit()", "ExecuteMacro(m)", "StartSolve()",
                    "StopSolve()", "WaitTime(5)", "Bogus()"):
            r = self.assess(["SetTag(A.B (t/h), 1)", cmd])
            self.assertEqual(r["status"], "refused", cmd)
            self.assertIn(cmd.split("(")[0].lower(), r["reason"].lower())

    def test_dynamic_refuses_solve_and_probal_allows_it(self):
        self.assertEqual(self.assess(["Solve()"], "Dynamic")["status"], "refused")
        self.assertEqual(self.assess(["Solve()"], "ProBal")["status"], "blocked")
        self.assertEqual(self.assess(["Solve()"], "Unknown")["status"], "refused")

    def test_state_changing_scripts_are_blocked_not_dispatchable(self):
        for lines in (["SetTag(A.B (t/h), 1)"], ["SetTags(a.csv)"], ["SolveUntilTime(60)"],
                      ["SaveScenario(%s)" % os.path.join("{tmp}", "new.scn")]):
            lines = [l.replace("{tmp}", self.tmp.name) for l in lines]
            r = self.assess(lines, "Dynamic")
            self.assertEqual(r["status"], "blocked", lines)
            self.assertIn("--sendrequired", r["reason"])

    def test_read_only_script_is_not_blocked(self):
        out = os.path.join(self.tmp.name, "o.csv")
        r = self.assess([f'ReportTags(TagList, "t.csv", "{out}")', f'ReportConditions("{out}.c")'])
        self.assertEqual(r["status"], "read-only")

    def test_report_to_an_existing_file_is_refused(self):
        existing = os.path.join(self.tmp.name, "old.csv")
        open(existing, "w").close()
        for line in (f'ReportTags(TagList, "t.csv", "{existing}")', f'ReportConditions("{existing}")'):
            self.assertEqual(self.assess([line])["status"], "refused", line)

    def test_asked_every_time_commands_carry_their_warnings(self):
        existing = os.path.join(self.tmp.name, "old.scn")
        open(existing, "w").close()
        cases = {"SaveProject()": "no backup", "RestartHistorian()": "ask",
                 "LoadScenario(a.scn)": "ask", f'SaveScenario("{existing}")': "overwrit"}
        for line, text in cases.items():
            r = self.assess([line])
            self.assertEqual(r["status"], "blocked", line)
            self.assertIn(line.split("(")[0], [a["command"] for a in r["asked_every_time"]])
            self.assertIn(text, " ".join(a["warning"] for a in r["asked_every_time"]).lower())
        self.assertIn("prune", " ".join(a["warning"] for a in self.assess(["SaveProject()"])["asked_every_time"]))

    def test_new_scenario_file_is_covered_not_asked(self):
        r = self.assess([f'SaveScenario("{os.path.join(self.tmp.name, "new.scn")}")'])
        self.assertEqual(r["asked_every_time"], [])

    def test_restore_warning_and_dynamic_inventory_warning(self):
        r = self.assess(["SetTag(A.B (t/h), 1)", "SolveUntilTime(60)"], "Dynamic")
        text = " ".join(r["warnings"]).lower()
        self.assertIn("restoring", text)
        self.assertIn("inventories", text)

    def test_check_script_command_reports_without_touching_syscad(self):
        script = os.path.join(self.tmp.name, "a.ssc")
        with open(script, "w") as f:
            f.write("SetTag(A.B (t/h), 1)\nSolve()\n")
        out = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "live_control.py"),
                              "check-script", "--mode", "ProBal", "--script", script],
                             capture_output=True, text=True)
        self.assertEqual(json.loads(out.stdout)["status"], "blocked")
        self.assertNotEqual(out.returncode, 0)



class RelativeRunDirTests(unittest.TestCase):
    def test_relative_run_dir_still_dispatches_absolute_script_report_and_marker_paths(self):
        paths = []

        class Recording(FakeBoundary):
            def dispatch(self, exe, script_path):
                paths.append(script_path)
                with open(script_path) as f:
                    paths.extend(p.strip().strip('"') for line in f.read().splitlines()
                                 for p in line[line.index("(") + 1:-1].split(",") if p.strip().strip('"') != "TagList")
                super().dispatch(exe, script_path)
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                os.makedirs("rel", exist_ok=True)
                r = lc.report_tags(Recording(values={"A (t/h)": "1"}), ["A (t/h)"], run_dir="rel",
                                   workspace_project=PROJECT, authorization=GOOD_AUTH,
                                   copilot_session="cs1", timeout=1, state_dir=os.path.join(d, "state"))
            finally:
                os.chdir(old)
        self.assertEqual(r["status"], "ok")
        self.assertTrue(paths)
        for p in paths:
            self.assertTrue(os.path.isabs(p), p)

    def test_dispatch_script_never_hands_the_sender_a_relative_path(self):
        seen = []

        class Recording(FakeBoundary):
            def dispatch(self, exe, script_path):
                seen.append(script_path)
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                os.makedirs("rel")
                lc.dispatch_script(Recording(), INSTANCE, "rel", ['ReportConditions("C:\\x\\m.csv")'])
            finally:
                os.chdir(old)
        self.assertTrue(os.path.isabs(seen[0]), seen)


class WaitForClosedFileTests(unittest.TestCase):
    def test_file_is_complete_only_when_no_writer_has_it_open(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m.csv")
            self.assertFalse(lc.wait_for_closed_file(p, timeout=0.2, poll=0.05))  # missing
            with open(p, "w") as writer:  # still being written, even though empty and openable
                self.assertFalse(lc.wait_for_closed_file(p, timeout=0.3, poll=0.05))
                writer.write("Tag,Value\n")
            self.assertTrue(lc.wait_for_closed_file(p, timeout=1, poll=0.05))

    def test_empty_closed_file_is_complete(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m.csv")
            open(p, "w").close()
            self.assertTrue(lc.wait_for_closed_file(p, timeout=1, poll=0.05))

    def test_completion_that_cannot_be_checked_is_uncertain_not_success(self):
        with unittest.mock.patch.object(lc.os, "name", "posix"):
            with self.assertRaises(lc.Uncertain):
                lc.wait_for_closed_file("x", timeout=0.1, poll=0.05)


class ReportCompletionTests(unittest.TestCase):
    def test_report_still_open_after_marker_is_uncertain_not_ok(self):
        class ReportStillOpen(FakeBoundary):
            def wait_for_report(self, path, timeout):
                return "done-" in os.path.basename(path)
        with tempfile.TemporaryDirectory() as d:
            r = lc.report_tags(ReportStillOpen(), ["Feed.Qm (t/h)"], run_dir=d, workspace_project=PROJECT,
                               authorization=GOOD_AUTH, copilot_session="cs1", timeout=1,
                               state_dir=os.path.join(d, "state"))
        self.assertEqual(r["status"], "uncertain")


class ErrorResponseTests(unittest.TestCase):
    def test_error_like_values_are_failed_never_ok(self):
        values = {"A (t/h)": "ERROR: unknown tag", "B (t/h)": "  error", "C (t/h)": "#N/A",
                  "D (t/h)": "Tag not found", "E (t/h)": "Invalid tag", "F (t/h)": "12.5",
                  "G (t/h)": "Ready", "H (t/h)": "0"}
        with tempfile.TemporaryDirectory() as d:
            r = lc.report_tags(FakeBoundary(values=values), list(values), run_dir=d,
                               workspace_project=PROJECT, authorization=GOOD_AUTH,
                               copilot_session="cs1", timeout=1, state_dir=os.path.join(d, "state"))
        tags = r["tags"]
        for t in "ABCDE":
            self.assertEqual(tags[f"{t} (t/h)"]["status"], "failed", t)
            self.assertIsNone(tags[f"{t} (t/h)"]["value"])
        self.assertIn("ERROR: unknown tag", tags["A (t/h)"]["error"])
        for t in "FGH":
            self.assertEqual(tags[f"{t} (t/h)"]["status"], "ok", t)


class SenderExitTests(unittest.TestCase):
    """A sender that exited non-zero (not timed out) neither proves nor disproves completion:
    the unique marker and the validated report decide, and the exit code stays visible."""

    class ExitsOne(FakeBoundary):
        def dispatch(self, exe, script_path):
            try:
                super().dispatch(exe, script_path)
            finally:
                raise lc.DispatchError("sender exited with code 1", code=1)

    class ExitsOneRewriting(Rewriting):
        def dispatch(self, exe, script_path):
            try:
                super().dispatch(exe, script_path)
            finally:
                raise lc.DispatchError("sender exited with code 1", code=1)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = os.path.join(self.tmp.name, "state")

    def call(self, boundary):
        return lc.report_tags(boundary, ["A (t/h)"], run_dir=tempfile.mkdtemp(dir=self.tmp.name),
                              workspace_project=PROJECT, authorization=GOOD_AUTH, copilot_session="cs1",
                              timeout=1, state_dir=self.state)

    def test_nonzero_exit_with_marker_and_valid_report_returns_values_and_surfaces_the_exit(self):
        r = self.call(self.ExitsOne(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["tags"]["A (t/h)"], {"status": "ok", "value": "1"})
        self.assertEqual(r["sender_exit_codes"], [1, 1])
        self.assertTrue(any("exit code 1" in w for w in r["warnings"]), r["warnings"])
        self.assertEqual(self.call(FakeBoundary(values={"A (t/h)": "1"}))["status"], "ok")  # lock released

    def test_nonzero_exit_without_marker_is_uncertain_and_keeps_the_block(self):
        r = self.call(self.ExitsOne(complete=False))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertIn("code 1", r["reason"])
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")

    def test_nonzero_exit_with_malformed_report_is_uncertain_and_blocks(self):
        r = self.call(self.ExitsOneRewriting(lambda t: [[t[0], "1"], [t[0], "2"]], values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertIn("code 1", r["reason"])
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")

    def test_nonzero_exit_with_missing_report_after_marker_names_the_exit(self):
        class NoReport(self.ExitsOne):
            def dispatch(self, exe, script_path):
                try:
                    super().dispatch(exe, script_path)
                finally:
                    for f in os.listdir(os.path.dirname(script_path)):
                        if f.startswith("report-"):
                            os.remove(os.path.join(os.path.dirname(script_path), f))
        r = self.call(NoReport(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertIn("code 1", r["reason"])
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")

    def test_nonzero_exit_with_project_switched_during_dispatch_is_uncertain_and_blocks(self):
        class Switching(self.ExitsOne):
            def dispatch(self, exe, script_path):
                if self.dispatched:
                    self.project = r"C:\Other\Plant.spf\Project.spj"
                super().dispatch(exe, script_path)
        r = self.call(Switching(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertIn("code 1", r["reason"])
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")

    def test_project_switched_during_a_clean_dispatch_is_uncertain_and_blocks(self):
        class Switching(FakeBoundary):
            def dispatch(self, exe, script_path):
                if self.dispatched:
                    self.project = r"C:\Other\Plant.spf\Project.spj"
                super().dispatch(exe, script_path)
        r = self.call(Switching(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")

    def test_project_mismatch_before_any_tag_script_is_still_a_plain_mismatch_and_releases(self):
        b = FakeBoundary(project=r"C:\Other\Plant.spf\Project.spj", values={"A (t/h)": "1"})
        r = self.call(b)
        self.assertEqual(r["status"], "project-mismatch")
        self.assertEqual(len(b.dispatched), 1)  # only the identity read was sent
        self.assertEqual(self.call(FakeBoundary(values={"A (t/h)": "1"}))["status"], "ok")

    def test_nonzero_exit_with_changed_identity_is_uncertain_and_blocks(self):
        class Restarts(self.ExitsOne):
            def instances(self):
                return [ProcessIdentityTests.NEW] if self.dispatched else [INSTANCE]
        r = self.call(Restarts(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertIn("another instance", r["reason"])
        self.assertIn("code 1", r["reason"])
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")

    def test_exit_from_the_identity_script_reaches_every_final_result(self):
        class PerScript(FakeBoundary):
            """Per-dispatch outcome: 'exit1' (script runs, sender exits 1), 'timeout', 'ok', or 'bad'."""
            def __init__(self, plan, **kw):
                super().__init__(**kw)
                self.plan = plan

            def dispatch(self, exe, script_path):
                step = self.plan[len(self.dispatched)]
                if step == "timeout":
                    self.dispatched.append(open(script_path).read())
                    raise lc.DispatchTimeout("sender did not return")
                super().dispatch(exe, script_path)
                if step == "bad":  # duplicate tag row in the tag report
                    out = [p.strip().strip('"') for p in
                           self.dispatched[-1].splitlines()[0][self.dispatched[-1].index("(") + 1:-1]
                           .split(",")][2]
                    with open(out, "a", newline="") as f:
                        f.write("Dup (t/h),1\r\n")
                if step == "exit1":
                    raise lc.DispatchError("sender exited with code 1", code=1)

        cases = {
            "second script times out": (["exit1", "timeout"], {}),
            "second report malformed": (["exit1", "bad"], {}),
            "project mismatch after exit": (["exit1"], {"project": r"C:\Other\Plant.spf\Project.spj"}),
            "second script exits non-zero too": (["exit1", "exit1"], {}),
        }
        for name, (plan, kw) in cases.items():
            self.setUp()
            r = self.call(PerScript(plan, values={"A (t/h)": "1"}, **kw))
            self.assertNotIn("tags", r, name) if name != "second script exits non-zero too" else None
            self.assertEqual(r["sender_exit_codes"], [1, 1] if "too" in name else [1], name)
            if r["status"] != "ok":
                self.assertIn("code 1", r["reason"], name)
            if name == "project mismatch after exit":
                self.assertEqual(r["status"], "project-mismatch")
            elif "too" not in name:
                self.assertEqual(r["status"], "uncertain", name)
                self.assertEqual(self.call(FakeBoundary())["status"], "blocked", name)

    def test_sender_timeout_is_never_treated_like_a_nonzero_exit(self):
        class TimesOutAfterWriting(FakeBoundary):
            def dispatch(self, exe, script_path):
                try:
                    super().dispatch(exe, script_path)
                finally:
                    raise lc.DispatchTimeout("sender did not return")
        r = self.call(TimesOutAfterWriting(values={"A (t/h)": "1"}))
        self.assertEqual(r["status"], "uncertain")
        self.assertNotIn("tags", r)
        self.assertEqual(self.call(FakeBoundary())["status"], "blocked")


if __name__ == "__main__":
    unittest.main()
