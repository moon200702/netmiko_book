import importlib.util
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "netmoiko.py"
SPEC = importlib.util.spec_from_file_location("netmoiko", MODULE_PATH)
netmoiko = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(netmoiko)


def test_build_backup_filename_uses_ip_and_date():
    assert netmoiko.build_backup_filename("192.168.1.10", "20260730") == "backup_192.168.1.10_20260730.txt"


def test_build_config_commands_for_cisco_ios():
    device_info = {"device_type": "cisco_ios", "backup_config_commands": ["archive", "path flash:backup"]}
    assert netmoiko.build_config_commands(device_info) == ["archive", "path flash:backup"]


def test_build_config_commands_without_vendor_commands_returns_empty_list():
    device_info = {"device_type": "unknown"}
    assert netmoiko.build_config_commands(device_info) == []
