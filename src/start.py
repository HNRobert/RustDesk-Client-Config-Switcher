#!/usr/bin/env python3
"""
RustDesk Config Switcher Start Script
"""

import os
import sys
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description='RustDesk Config Auto Switcher')
    parser.add_argument('--config', '-c', default='config/config.json',
                        help='Configuration file path (default: config/config.json)')
    parser.add_argument('--daemon', '-d', action='store_true',
                        help='Run in daemon mode')

    args = parser.parse_args()

    # Check if config file exists
    if not os.path.exists(args.config):
        print(f"Error: Configuration file {args.config} not found")
        sys.exit(1)

    # Import main module
    try:
        sys.path.insert(0, 'src')
        from main import RustDeskConfigSwitcher
    except ImportError as e:
        print(f"Error: Cannot import main module: {e}")
        sys.exit(1)

    # Create and start switcher
    switcher = None
    try:
        switcher = RustDeskConfigSwitcher(args.config)

        if args.daemon:
            print("Starting in daemon mode...")
            # Daemon process logic can be added here

        print(f"Using configuration file: {args.config}")
        print("Press Ctrl+C to stop the program")
        switcher.start()

    except KeyboardInterrupt:
        print("\nStopping...")
        if switcher:
            switcher.stop()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
