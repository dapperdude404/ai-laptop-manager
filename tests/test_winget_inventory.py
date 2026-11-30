import unittest
from winget_inventory import ARGS, sanitize_output, inspect_installed_packages
from unittest.mock import patch
from types import SimpleNamespace

class WingetInventoryTests(unittest.TestCase):
    def test_only_read_only_args(self):
        self.assertEqual(ARGS,("winget","list","--disable-interactivity"))
        self.assertNotIn("uninstall",ARGS)
    def test_no_implicit_licence_accept(self):
        self.assertNotIn("--accept-source-agreements",ARGS)
    def test_terminal_control_removed(self):
        self.assertEqual(sanitize_output("\x1b[31mFoo\x1b[0m\x00\n"),"Foo\n")
    def test_os_guard(self):
        import os
        if os.name!="nt":
            with self.assertRaises(RuntimeError):
                inspect_installed_packages()
    def test_readonly_result_with_mock(self):
        fake=SimpleNamespace(returncode=0,stdout="Name      Id\nApp Test  vendor.test",stderr="")
        with patch("winget_inventory.os.name","nt"):
            with patch("winget_inventory.subprocess.run",return_value=fake) as subprocess_call:
                result=inspect_installed_packages()
        self.assertTrue(result["read_only"])
        self.assertIn("App Test",result["text"])
        args=subprocess_call.call_args.args[0]
        self.assertEqual(args,list(ARGS))
        self.assertFalse(subprocess_call.call_args.kwargs["shell"])
    def test_timeout_limits(self):
        with patch("winget_inventory.os.name","nt"):
            with self.assertRaises(ValueError):
                inspect_installed_packages(timeout=0)
