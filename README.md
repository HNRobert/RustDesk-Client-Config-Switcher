# RustDesk Client Config Switcher

A Python tool that automatically monitors and switches RustDesk server configurations. This tool can automatically select the best RustDesk server based on server response times, ensuring connection stability and optimal performance.

## Features

- 🚀 **Automatic Server Switching**: Automatically select the best server based on ping latency
- 📊 **Real-time Monitoring**: Monitor all configured servers every 5 seconds
- 🔄 **Smart Switching Strategy**: Main server priority, backup servers selected by latency
- 📝 **Detailed Logging**: Record all switching operations and latency information
- ⚙️ **Flexible Configuration**: JSON format configuration file, easy to modify
- 🔒 **Failover**: Automatically switch when current server is unresponsive
- 🎯 **Latency Optimization**: Automatically switch when better latency servers are found

## Project Structure

```text
RustDesk-Client-Config-Switcher/
├── src/                        # Source code
│   ├── main.py                # Main program
│   ├── start.py               # Startup script
│   └── validate_config.py     # Configuration validation tool
├── config/                     # Configuration files
│   ├── config.json           # Main configuration file
│   └── config.example.json   # Example configuration file
├── scripts/                    # Installation and service scripts
│   ├── install.sh            # Installation script
│   └── rustdesk-switcher.service # systemd service file
├── run.py                     # Main entry point
├── rustdesk.sh               # Original shell script (reference)
├── README.md                 # Documentation
└── LICENSE                   # License file
```

## Installation and Usage

### Method 1: Quick Installation (Recommended)

```bash
# Clone the project
git clone https://github.com/your-username/RustDesk-Client-Config-Switcher.git
cd RustDesk-Client-Config-Switcher

# Run installation script (requires root privileges)
sudo ./scripts/install.sh
```

### Method 2: Manual Installation

#### 1. Clone Project

```bash
git clone https://github.com/your-username/RustDesk-Client-Config-Switcher.git
cd RustDesk-Client-Config-Switcher
```

#### 2. Configure Servers

Edit `config/config.json` file to configure your RustDesk server information:

```json
{
    "main": {
        "name": "Main Server",
        "rendezvous_server": "192.168.1.2:21116",
        "nat_type": 1,
        "serial": 0,
        "options": {
            "allow-linux-headless": "Y",
            "custom-rendezvous-server": "192.168.1.2",
            "local-ip-addr": "192.168.1.9",
            "direct-server": "Y",
            "key": "YOUR_SERVER_KEY_HERE",
            "verification-method": "use-permanent-password"
        }
    },
    "backups": [
        {
            "name": "Backup Server 1",
            "rendezvous_server": "10.0.0.100:21116",
            "nat_type": 1,
            "serial": 0,
            "options": {
                "allow-linux-headless": "Y",
                "custom-rendezvous-server": "10.0.0.100",
                "local-ip-addr": "192.168.1.9",
                "direct-server": "Y",
                "key": "YOUR_BACKUP_KEY_HERE",
                "verification-method": "use-permanent-password"
            }
        }
    ],
    "settings": {
        "ping_interval": 5,
        "switch_timeout": 30,
        "ping_threshold": 100,
        "rustdesk_config_path": "~/.config/rustdesk/RustDesk2.toml",
        "log_file": "rustdesk_switcher.log",
        "ping_timeout": 3,
        "ping_history_size": 6
    }
}
```

> 💡 **Tip**: You can copy `config/config.example.json` to `config/config.json` to start configuration

#### 3. Validate Configuration

```bash
python3 src/validate_config.py
```

#### 4. Start Program

```bash
# Direct start
python3 run.py

# Or use startup script
python3 src/start.py

# Specify configuration file
python3 src/start.py --config config/my_config.json
```

#### 5. Set Execute Permissions (Linux/macOS)

```bash
chmod +x src/main.py
chmod +x src/start.py
chmod +x src/validate_config.py
chmod +x scripts/install.sh
chmod +x run.py
```

## Configuration

### Server Configuration

- **main**: Main server configuration (priority use)
- **backups**: Backup server list
- **name**: Server name (for log display)
- **rendezvous_server**: RustDesk relay server address
- **options**: RustDesk client configuration options

### Program Settings

- **ping_interval**: Ping detection interval (seconds), default 5 seconds
- **switch_timeout**: Switch cooldown time (seconds), default 30 seconds
- **ping_threshold**: Latency difference threshold (milliseconds), default 100ms
- **rustdesk_config_path**: RustDesk configuration file path
- **log_file**: Log file path
- **ping_timeout**: Ping timeout (seconds)
- **ping_history_size**: Number of ping history records to keep

## How It Works

### Switching Strategy

1. **Main Server Priority**: Always use main server if available
2. **Failover**: Automatically switch when current server doesn't respond for 30 seconds
3. **Performance Optimization**: Automatically switch when better latency server found (difference > 100ms)
4. **Cooldown Time**: Wait 30 seconds after each switch before next evaluation

### Monitoring Mechanism

- Ping all configured servers every 5 seconds
- Maintain latency history for each server
- Calculate average latency as switching criterion
- Real-time monitoring of current server health

### Logging

The program records the following information:

- Server switching operations
- Latency comparison for each switch
- Server connection status
- Error and warning information

## Supported Operating Systems

- ✅ Linux
- ✅ macOS  
- ✅ Windows

## Example Log Output

```log
2025-09-07 10:30:15 - INFO - RustDesk Config Switcher initialized
2025-09-07 10:30:15 - INFO - Starting RustDesk Config Auto Switcher
2025-09-07 10:30:16 - INFO - Switching server: None -> main
2025-09-07 10:30:16 - INFO - Server main (Main Server)
2025-09-07 10:30:16 - INFO - Latency: 25.3ms
2025-09-07 10:30:16 - INFO - Updated RustDesk config file: ~/.config/rustdesk/RustDesk2.toml
2025-09-07 10:30:16 - INFO - Restarted RustDesk service
2025-09-07 10:31:45 - WARNING - Current server main not responding
2025-09-07 10:31:45 - INFO - Switching server: main -> backup_0
2025-09-07 10:31:45 - INFO - Server backup_0 (Backup Server 1)
2025-09-07 10:31:45 - INFO - Latency: 45.7ms (previous: timeout)
```

## Troubleshooting

### Common Issues

1. **Permission Issues**: Ensure the program has permission to modify RustDesk configuration file
2. **Network Issues**: Check if server addresses and ports are correct
3. **RustDesk Path**: Confirm the RustDesk path in configuration file is correct

### Debugging Suggestions

1. Use `src/validate_config.py` to validate configuration
2. Check log file to understand switching history
3. Manually ping servers to test network connectivity

## Migration from Shell Script

If you previously used `rustdesk.sh`, you can migrate by following these steps:

1. Convert shell script server configurations to JSON format
2. Run `src/validate_config.py` to validate configuration
3. Start Python program to replace manual script execution

## System Service (Linux)

After installation, you can manage the service using systemd:

```bash
# Start service
sudo systemctl start rustdesk-switcher

# Stop service
sudo systemctl stop rustdesk-switcher

# Enable auto-start
sudo systemctl enable rustdesk-switcher

# Check status
sudo systemctl status rustdesk-switcher

# View logs
sudo journalctl -u rustdesk-switcher -f
```

## Command Line Usage

After installation, you can use the following commands:

```bash
# Validate configuration
rustdesk-validate

# Start switcher
rustdesk-switcher

# Or use the run script
python3 run.py
```

## Contributing

Bug reports and feature requests are welcome! If you'd like to contribute code, please:

1. Fork this repository
2. Create your feature branch
3. Commit your changes
4. Create a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
