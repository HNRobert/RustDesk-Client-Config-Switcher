#!/usr/bin/env python3
"""
Configuration File Validation Tool
"""

import json
import sys
import subprocess
import platform
from typing import Dict, Any


def validate_server_config(config: Dict[str, Any], server_name: str) -> bool:
    """Validate single server configuration"""
    required_fields = ['rendezvous_server', 'nat_type', 'serial', 'options']

    for field in required_fields:
        if field not in config:
            print(f"❌ Server {server_name}: Missing required field '{field}'")
            return False

    # Validate rendezvous_server format
    if ':' not in config['rendezvous_server']:
        print(
            f"❌ Server {server_name}: Invalid rendezvous_server format, should be 'IP:port'")
        return False

    # Validate options
    required_options = ['custom-rendezvous-server', 'key']
    for option in required_options:
        if option not in config['options']:
            print(
                f"❌ Server {server_name}: Missing required option '{option}'")
            return False

    print(f"✅ Server {server_name}: Configuration valid")
    return True


def test_ping(server_ip: str, timeout: int = 3) -> bool:
    """Test server connectivity"""
    try:
        ip = server_ip.split(':')[0]

        if platform.system().lower() == "windows":
            cmd = ["ping", "-n", "1", "-w", str(timeout * 1000), ip]
        else:
            cmd = ["ping", "-c", "1", "-W", str(timeout), ip]

        result = subprocess.run(cmd, capture_output=True,
                                text=True, timeout=timeout + 1)
        return result.returncode == 0
    except:
        return False


def validate_config_file(config_path: str) -> bool:
    """Validate configuration file"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Configuration file {config_path} not found")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Configuration file format error: {e}")
        return False

    print(f"📄 Validating configuration file: {config_path}")
    print("-" * 50)

    valid = True

    # Validate settings
    if 'settings' not in config:
        print("❌ Missing 'settings' configuration")
        valid = False
    else:
        settings = config['settings']
        required_settings = ['ping_interval', 'switch_timeout',
                             'ping_threshold', 'rustdesk_config_path']
        for setting in required_settings:
            if setting not in settings:
                print(f"❌ Missing setting: {setting}")
                valid = False

        if all(setting in settings for setting in required_settings):
            print("✅ Settings configuration valid")

    # Validate main server
    if 'main' in config:
        valid &= validate_server_config(config['main'], 'main')
    else:
        print("⚠️  No main server configured")

    # Validate backup servers
    if 'backups' in config and isinstance(config['backups'], list):
        if len(config['backups']) == 0:
            print("⚠️  No backup servers configured")
        else:
            for i, backup in enumerate(config['backups']):
                valid &= validate_server_config(backup, f'backup_{i}')
    else:
        print("⚠️  No backup servers configured")

    print("-" * 50)

    # Test connectivity
    print("🔗 Testing server connectivity:")

    if 'main' in config:
        server_ip = config['main']['rendezvous_server']
        if test_ping(server_ip):
            print(f"✅ Main server ({server_ip}) reachable")
        else:
            print(f"❌ Main server ({server_ip}) unreachable")

    if 'backups' in config:
        for i, backup in enumerate(config['backups']):
            server_ip = backup['rendezvous_server']
            if test_ping(server_ip):
                print(f"✅ Backup server {i} ({server_ip}) reachable")
            else:
                print(f"❌ Backup server {i} ({server_ip}) unreachable")

    return valid


def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else 'config/config.json'

    print("RustDesk Configuration Validation Tool")
    print("=" * 50)

    if validate_config_file(config_path):
        print("\n✅ Configuration file validation passed")
        sys.exit(0)
    else:
        print("\n❌ Configuration file validation failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
