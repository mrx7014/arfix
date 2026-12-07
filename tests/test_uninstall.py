import importlib
import os
import sys
import tempfile
import unittest
from unittest.mock import patch, call

uninstall = importlib.import_module("arfix.uninstall")


class TestUninstall(unittest.TestCase):

    def test_detect_virtual_environment(self):
        with patch.object(sys, "prefix", "/venv"), \
             patch.object(sys, "base_prefix", "/usr"):
            self.assertTrue(uninstall._is_virtual_env())

    def test_detect_system_environment(self):
        with patch.object(sys, "prefix", "/usr"), \
             patch.object(sys, "base_prefix", "/usr"):
            self.assertFalse(uninstall._is_virtual_env())

    def test_remove_hook_preserves_other_content(self):
        content = (
            "before\n"
            "\n"
            "# ==== arfix auto-wrap (added automatically by install.sh) ====\n"
            "cat() { echo test; }\n"
            "# ==== end arfix auto-wrap ====\n"
            "after\n"
        )

        with tempfile.TemporaryDirectory() as tmp:
            bashrc = os.path.join(tmp, ".bashrc")

            with open(bashrc, "w", encoding="utf-8") as f:
                f.write(content)

            with patch("os.path.expanduser", return_value=bashrc):
                result = uninstall._remove_hook_from_bashrc()

            with open(bashrc, encoding="utf-8") as f:
                updated = f.read()

        self.assertTrue(result)
        self.assertIn("before", updated)
        self.assertIn("after", updated)
        self.assertNotIn("arfix auto-wrap", updated)
        self.assertNotIn("cat() { echo test; }", updated)

    def test_missing_hook_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            bashrc = os.path.join(tmp, ".bashrc")

            with open(bashrc, "w", encoding="utf-8") as f:
                f.write("my normal shell settings\n")

            with patch("os.path.expanduser", return_value=bashrc):
                result = uninstall._remove_hook_from_bashrc()

            with open(bashrc, encoding="utf-8") as f:
                content = f.read()

        self.assertFalse(result)
        self.assertEqual(content, "my normal shell settings\n")

    def test_pip_uninstall_uses_current_python(self):
        with patch(
            "arfix.uninstall.subprocess.run",
            return_value=type("Result", (), {
                "returncode": 0,
                "stderr": "",
            })()
        ) as mocked_run:

            result = uninstall._uninstall_pip_package()

        self.assertTrue(result)

        args = mocked_run.call_args.args[0]
        self.assertEqual(args[0], sys.executable)
        self.assertEqual(args[1:4], ["-m", "pip", "uninstall"])
        self.assertIn("arfix", args)

    def test_virtual_env_does_not_remove_debian_package(self):
        with patch.object(uninstall, "_remove_hook_from_bashrc", return_value=False), \
             patch.object(uninstall, "_is_virtual_env", return_value=True), \
             patch.object(uninstall, "_uninstall_pip_package", return_value=True) as pip_remove, \
             patch.object(uninstall, "_is_installed_via_deb") as deb_check, \
             patch.object(uninstall, "_remove_deb_package") as deb_remove:

            uninstall.uninstall_self()

        pip_remove.assert_called_once()
        deb_check.assert_not_called()
        deb_remove.assert_not_called()




    def test_detect_debian_package_venv(self):
        with patch.object(sys, "prefix", "/opt/arfix/venv"):
            with patch.dict(os.environ, {"PREFIX": "/termux/usr"}):
                self.assertEqual(
                    uninstall._package_venv_kind(),
                    "debian",
                )

    def test_detect_termux_package_venv(self):
        prefix = "/data/data/com.termux/files/usr"

        with patch.object(
            sys, "prefix", prefix + "/opt/arfix/venv"
        ):
            with patch.dict(os.environ, {"PREFIX": prefix}):
                self.assertEqual(
                    uninstall._package_venv_kind(),
                    "termux",
                )

    def test_package_venv_uses_package_manager(self):
        with patch(
            "arfix.uninstall._package_venv_kind",
            return_value="debian",
        ), patch(
            "arfix.uninstall._is_installed_via_deb",
            return_value=True,
        ), patch(
            "arfix.uninstall._remove_deb_package",
            return_value=True,
        ) as deb_remove, patch(
            "arfix.uninstall._uninstall_pip_package"
        ) as pip_remove, patch(
            "arfix.uninstall._remove_hook_from_bashrc",
            return_value=False,
        ):
            uninstall.uninstall_self()

        deb_remove.assert_called_once()
        pip_remove.assert_not_called()

if __name__ == "__main__":
    unittest.main()
