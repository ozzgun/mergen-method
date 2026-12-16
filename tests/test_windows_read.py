"""Read installed files using a token restricted to ordinary Users access."""
import contextlib
import ctypes
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
# Limit the token to ordinary Users access inside the disposable fixture.
SID = "S-1-5-32-545"


@contextlib.contextmanager
def agent_token():
    class Restriction(ctypes.Structure):
        _fields_ = [("sid", w.LPVOID), ("attributes", w.DWORD)]

    api = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    sid = w.LPVOID()
    original = w.HANDLE()
    limited = w.HANDLE()

    def check(ok):
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error())

    with contextlib.ExitStack() as cleanup:
        check(api.ConvertStringSidToSidW(SID, ctypes.byref(sid)))
        cleanup.callback(kernel.LocalFree, sid)
        check(api.OpenProcessToken(w.HANDLE(-1), 0x000A, ctypes.byref(original)))  # duplicate, query
        cleanup.callback(kernel.CloseHandle, original)
        restriction = Restriction(sid, 0)
        check(api.CreateRestrictedToken(original, 1, 0, None, 0, None, 1,
                                        ctypes.byref(restriction), ctypes.byref(limited)))
        cleanup.callback(kernel.CloseHandle, limited)
        check(api.ImpersonateLoggedOnUser(limited))
        try:
            yield
        finally:
            check(api.RevertToSelf())


@unittest.skipUnless(os.name == "nt", "Windows restricted token")
class WindowsReadTests(unittest.TestCase):
    def test_agent_reads_installed_guidance(self):
        with tempfile.TemporaryDirectory() as temporary:
            for mode in ("project", "global"):
                with self.subTest(scope=mode):
                    home = Path(temporary) / mode
                    home.mkdir()
                    # Exercise a private transaction root independently of the
                    # Python version's handling of mkdir(mode=0o700) on Windows.
                    private = home / ".agents/mergen/.install"
                    private.mkdir(parents=True)
                    subprocess.run(["icacls", str(private), "/inheritance:r", "/grant:r",
                                    "*S-1-3-4:(OI)(CI)F"], check=True, capture_output=True)
                    subprocess.run(["icacls", str(home), "/grant", f"*{SID}:(OI)(CI)RX"],
                                   check=True, capture_output=True)
                    control = home / "ordinary.txt"
                    control.write_bytes(b"readable")
                    args = ["--project", home] if mode == "project" else ["--global", "--home", home]
                    subprocess.run([sys.executable, "-B", ROOT / "install.py", *args,
                                    "--targets", "all", "--copy-skills"], check=True,
                                   capture_output=True, timeout=60)
                    assets = home / ".agents/mergen"
                    expected = {assets / "WORKING_CONTRACT.md": ROOT / "instructions/WORKING_CONTRACT.md"}
                    for source in (ROOT / "skills").glob("*/SKILL.md"):
                        for destination in (".agents/skills", ".claude/skills"):
                            expected[home / destination / source.parent.name / source.name] = source
                    expected = {p: s.read_bytes() for p, s in expected.items()}
                    instructions = home / ("AGENTS.md" if mode == "project" else ".codex/AGENTS.md")
                    with agent_token():
                        self.assertEqual(control.read_bytes(), b"readable")
                        for path, content in expected.items():
                            self.assertEqual(path.read_bytes(), content)
                        self.assertIn(b"mergen:begin", instructions.read_bytes())
                    journal = next((assets / ".install/backups").glob("*/journal.json"))
                    self.assertTrue(journal.is_file())
                    with agent_token():
                        with self.assertRaises(PermissionError):
                            journal.read_bytes()

    def test_protected_personal_instructions_stay_private(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            project.mkdir()
            path = project / "AGENTS.md"
            personal = b"Private project note"
            path.write_bytes(personal)
            # S-1-3-4 is OWNER RIGHTS, independent of the account language.
            subprocess.run(["icacls", str(path), "/inheritance:r", "/grant:r", "*S-1-3-4:F"],
                           check=True, capture_output=True)
            subprocess.run(["icacls", str(project), "/grant", f"*{SID}:(OI)(CI)RX"],
                           check=True, capture_output=True)
            cli = [sys.executable, "-B", ROOT / "install.py", "--project", project]
            for action in ([], ["--remove"]):
                subprocess.run(cli + action, check=True, capture_output=True, timeout=60)
                self.assertTrue(path.read_bytes().startswith(personal))
                with agent_token():
                    with self.assertRaises(PermissionError):
                        path.read_bytes()
            self.assertEqual(path.read_bytes(), personal)
