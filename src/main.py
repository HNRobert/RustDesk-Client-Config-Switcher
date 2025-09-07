#!/usr/bin/env python3
"""
RustDesk Config Switcher
Automatically monitor and switch RustDesk server configurations
"""

import json
import time
import logging
import subprocess
import threading
import os
import signal
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import platform


class RustDeskConfigSwitcher:
    def __init__(self, config_path: str = "config/config.json"):
        """Initialize the config switcher"""
        self.config_path = config_path
        self.config = self._load_config()
        self.current_server = None
        self.ping_history = {}
        self.last_switch_time = 0
        self.running = False
        self.ping_thread = None

        # Setup logging
        self._setup_logging()

        # Register signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.logger.info("RustDesk Config Switcher initialized")

    def _load_config(self) -> Dict:
        """Load configuration file"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)

            # Validate config format
            required_keys = ['settings']
            for key in required_keys:
                if key not in config:
                    raise ValueError(
                        f"Configuration file missing required key: {key}")

            return config
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Configuration file {self.config_path} not found")
        except json.JSONDecodeError as e:
            raise ValueError(f"Configuration file format error: {e}")

    def _setup_logging(self):
        """Setup logging"""
        log_file = self.config['settings'].get(
            'log_file', 'rustdesk_switcher.log')

        # Create log formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Setup root logger
        self.logger = logging.getLogger('RustDeskSwitcher')
        self.logger.setLevel(logging.INFO)

        # File handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def _signal_handler(self, signum, frame):
        """Signal handler"""
        self.logger.info(f"Received signal {signum}, stopping...")
        self.stop()
        sys.exit(0)

    def _ping_server(self, server_ip: str, timeout: int = 3) -> Optional[float]:
        """Ping server and return latency in milliseconds"""
        try:
            # Extract IP from server address
            ip = server_ip.split(':')[0]

            # Choose ping command based on OS
            if platform.system().lower() == "windows":
                cmd = ["ping", "-n", "1", "-w", str(timeout * 1000), ip]
            else:
                cmd = ["ping", "-c", "1", "-W", str(timeout), ip]

            start_time = time.time()
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout + 1)

            if result.returncode == 0:
                elapsed = (time.time() - start_time) * 1000
                return elapsed
            else:
                return None

        except subprocess.TimeoutExpired:
            return None
        except Exception as e:
            self.logger.error(f"Error pinging {server_ip}: {e}")
            return None

    def _get_all_servers(self) -> List[Tuple[str, Dict]]:
        """Get all server configurations"""
        servers = []

        # Add main server
        if 'main' in self.config:
            servers.append(('main', self.config['main']))

        # Add backup servers
        if 'backups' in self.config:
            for i, backup in enumerate(self.config['backups']):
                servers.append((f'backup_{i}', backup))

        return servers

    def _update_ping_history(self, server_id: str, ping_time: Optional[float]):
        """Update server ping history"""
        if server_id not in self.ping_history:
            self.ping_history[server_id] = []

        history = self.ping_history[server_id]
        history.append(ping_time)

        # Maintain history size
        max_history = self.config['settings'].get('ping_history_size', 6)
        if len(history) > max_history:
            history.pop(0)

    def _get_average_ping(self, server_id: str) -> Optional[float]:
        """Get server average ping"""
        if server_id not in self.ping_history:
            return None

        valid_pings = [
            p for p in self.ping_history[server_id] if p is not None]
        if not valid_pings:
            return None

        return sum(valid_pings) / len(valid_pings)

    def _is_server_responsive(self, server_id: str) -> bool:
        """Check if server is responsive"""
        if server_id not in self.ping_history:
            return False

        # Last 6 pings (30 seconds)
        recent_pings = self.ping_history[server_id][-6:]
        responsive_pings = [p for p in recent_pings if p is not None]

        # If no response in last 30 seconds, consider server unavailable
        return len(responsive_pings) > 0

    def _write_rustdesk_config(self, server_config: Dict):
        """Write RustDesk configuration file"""
        config_path = os.path.expanduser(
            self.config['settings']['rustdesk_config_path'])

        # Ensure directory exists
        os.makedirs(os.path.dirname(config_path), exist_ok=True)

        # Build configuration content
        config_content = f"""rendezvous_server = '{server_config['rendezvous_server']}'
nat_type = {server_config['nat_type']}
serial = {server_config['serial']}
[options]
"""

        for key, value in server_config['options'].items():
            if isinstance(value, str):
                config_content += f"{key} = '{value}'\n"
            else:
                config_content += f"{key} = {value}\n"

        # Write file
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)

        self.logger.info(f"Updated RustDesk config file: {config_path}")

    def _restart_rustdesk(self):
        """Restart RustDesk service"""
        try:
            if platform.system().lower() == "linux":
                # Linux system restart service
                subprocess.run(
                    ["sudo", "systemctl", "restart", "rustdesk"], check=True)
                subprocess.run(["pkill", "rustdesk"], check=False)
            elif platform.system().lower() == "windows":
                # Windows system restart service
                subprocess.run(
                    ["taskkill", "/f", "/im", "rustdesk.exe"], check=False)
            else:
                # macOS or other systems
                subprocess.run(["pkill", "rustdesk"], check=False)

            self.logger.info("Restarted RustDesk service")
        except Exception as e:
            self.logger.error(f"Failed to restart RustDesk service: {e}")

    def _switch_to_server(self, server_id: str, server_config: Dict):
        """Switch to specified server"""
        if self.current_server == server_id:
            return

        old_server = self.current_server
        current_ping = self._get_average_ping(server_id)
        old_ping = self._get_average_ping(old_server) if old_server else None

        self.logger.info(f"Switching server: {old_server} -> {server_id}")
        self.logger.info(
            f"Server {server_id} ({server_config.get('name', server_id)})")
        self.logger.info(
            f"Latency: {current_ping:.1f}ms (previous: {old_ping:.1f}ms)" if old_ping else f"Latency: {current_ping:.1f}ms")

        # Write config and restart service
        self._write_rustdesk_config(server_config)
        self._restart_rustdesk()

        self.current_server = server_id
        self.last_switch_time = time.time()

    def _find_best_server(self) -> Optional[Tuple[str, Dict]]:
        """Find the best server"""
        servers = self._get_all_servers()
        best_server = None
        best_ping = float('inf')

        # Check main server first
        for server_id, server_config in servers:
            if server_id == 'main' and self._is_server_responsive(server_id):
                avg_ping = self._get_average_ping(server_id)
                if avg_ping is not None:
                    self.logger.info(
                        f"Main server available, latency: {avg_ping:.1f}ms")
                    return (server_id, server_config)

        # Find best among backup servers
        for server_id, server_config in servers:
            if not self._is_server_responsive(server_id):
                continue

            avg_ping = self._get_average_ping(server_id)
            if avg_ping is not None and avg_ping < best_ping:
                best_ping = avg_ping
                best_server = (server_id, server_config)

        return best_server

    def _should_switch_server(self) -> bool:
        """Determine if server should be switched"""
        current_time = time.time()
        switch_timeout = self.config['settings']['switch_timeout']
        ping_threshold = self.config['settings']['ping_threshold']

        # If current server is not responsive
        if self.current_server and not self._is_server_responsive(self.current_server):
            self.logger.warning(
                f"Current server {self.current_server} not responding")
            return True

        # Check if switch cooldown period has passed
        if current_time - self.last_switch_time < switch_timeout:
            return False

        # Find best server
        best_server = self._find_best_server()
        if not best_server:
            return False

        best_server_id, _ = best_server

        # Always switch to main server if available
        if best_server_id == 'main' and self.current_server != 'main':
            return True

        # Check latency difference
        if self.current_server:
            current_ping = self._get_average_ping(self.current_server)
            best_ping = self._get_average_ping(best_server_id)

            if current_ping is not None and best_ping is not None:
                ping_diff = current_ping - best_ping
                if ping_diff > ping_threshold:
                    self.logger.info(
                        f"Found better server, latency difference: {ping_diff:.1f}ms")
                    return True

        return False

    def _ping_monitor(self):
        """Ping monitoring thread"""
        while self.running:
            try:
                servers = self._get_all_servers()
                ping_interval = self.config['settings']['ping_interval']
                ping_timeout = self.config['settings']['ping_timeout']

                for server_id, server_config in servers:
                    if not self.running:
                        break

                    server_ip = server_config['rendezvous_server']
                    ping_time = self._ping_server(server_ip, ping_timeout)
                    self._update_ping_history(server_id, ping_time)

                    if ping_time is not None:
                        self.logger.debug(
                            f"Ping {server_id}: {ping_time:.1f}ms")
                    else:
                        self.logger.debug(f"Ping {server_id}: timeout")

                # Check if server switching is needed
                if self._should_switch_server():
                    best_server = self._find_best_server()
                    if best_server:
                        server_id, server_config = best_server
                        self._switch_to_server(server_id, server_config)

                time.sleep(ping_interval)

            except Exception as e:
                self.logger.error(f"Ping monitoring error: {e}")
                time.sleep(self.config['settings']['ping_interval'])

    def start(self):
        """Start monitoring"""
        if self.running:
            self.logger.warning("Monitor is already running")
            return

        self.running = True
        self.logger.info("Starting RustDesk Config Auto Switcher")

        # Initialize: select best server
        best_server = self._find_best_server()
        if not best_server:
            # If no responsive servers, ping once first
            servers = self._get_all_servers()
            for server_id, server_config in servers:
                server_ip = server_config['rendezvous_server']
                ping_time = self._ping_server(server_ip)
                self._update_ping_history(server_id, ping_time)

            best_server = self._find_best_server()

        if best_server:
            server_id, server_config = best_server
            self._switch_to_server(server_id, server_config)
        else:
            self.logger.error("No available servers found")

        # Start ping monitoring thread
        self.ping_thread = threading.Thread(
            target=self._ping_monitor, daemon=True)
        self.ping_thread.start()

        # Main loop
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """Stop monitoring"""
        if not self.running:
            return

        self.logger.info("Stopping RustDesk Config Auto Switcher")
        self.running = False

        if self.ping_thread and self.ping_thread.is_alive():
            self.ping_thread.join(timeout=5)


def main():
    """Main function"""
    switcher = RustDeskConfigSwitcher()

    try:
        switcher.start()
    except KeyboardInterrupt:
        switcher.stop()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
