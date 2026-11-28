import unittest
from pathlib import Path

from audit_ports import check_access_port, read_interfaces


class AuditTests(unittest.TestCase):
    def test_cisco_example(self):
        config = Path(__file__).with_name("example-config.txt")
        interfaces = read_interfaces(config.read_text(encoding="utf-8").splitlines())
        self.assertEqual(check_access_port(interfaces["fastethernet0/2"]), (True, True))
        self.assertEqual(check_access_port(interfaces["fastethernet0/4"]), (True, False))

    def test_eltex_example(self):
        config = Path(__file__).with_name("eltex-example-config.txt")
        interfaces = read_interfaces(config.read_text(encoding="utf-8").splitlines())
        self.assertEqual(check_access_port(interfaces["gigabitethernet1/0/2"]), (True, True))
        self.assertEqual(check_access_port(interfaces["gigabitethernet1/0/3"]), (True, True))

    def test_last_explicit_setting_wins(self):
        config = [
            "interface FastEthernet0/2", " switchport mode access", " switchport protected",
            " no switchport protected", " switchport mode trunk",
        ]
        commands = read_interfaces(config)["fastethernet0/2"]
        self.assertEqual(check_access_port(commands), (False, False))


if __name__ == "__main__":
    unittest.main()
