#!/bin/bash

# RustDesk Config Switcher Installation Script

set -e

echo "=========================================="
echo "RustDesk Config Switcher Installer"
echo "=========================================="

# Check if running as root
if [[ $EUID -ne 0 ]]; then
    echo "This script requires root privileges"
    echo "Please run with: sudo $0"
    exit 1
fi

# Check if Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 not found, please install Python3 first"
    exit 1
fi

echo "✅ Python3 installed: $(python3 --version)"

# Get current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="/opt/rustdesk-switcher"

echo "📁 Installation directory: $INSTALL_DIR"

# Create installation directory
mkdir -p "$INSTALL_DIR"

# Copy files
echo "📋 Copying program files..."
cp -r "$SCRIPT_DIR/src" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/config" "$INSTALL_DIR/"

# Set execute permissions
chmod +x "$INSTALL_DIR/src/main.py"
chmod +x "$INSTALL_DIR/src/start.py"
chmod +x "$INSTALL_DIR/src/validate_config.py"

# Create symbolic links to /usr/local/bin
echo "🔗 Creating command links..."
ln -sf "$INSTALL_DIR/src/main.py" "/usr/local/bin/rustdesk-switcher"
ln -sf "$INSTALL_DIR/src/validate_config.py" "/usr/local/bin/rustdesk-validate"

# Create wrapper script for proper working directory
cat > /usr/local/bin/rustdesk-switcher << 'EOF'
#!/bin/bash
cd /opt/rustdesk-switcher
exec python3 src/main.py "$@"
EOF

cat > /usr/local/bin/rustdesk-validate << 'EOF'
#!/bin/bash
cd /opt/rustdesk-switcher
exec python3 src/validate_config.py "$@"
EOF

chmod +x /usr/local/bin/rustdesk-switcher
chmod +x /usr/local/bin/rustdesk-validate

# If Linux system, install systemd service
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🔧 Installing systemd service..."
    
    # Create service file
    cat > /etc/systemd/system/rustdesk-switcher.service << EOF
[Unit]
Description=RustDesk Config Switcher
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/python3 $INSTALL_DIR/src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    # Reload systemd and enable service
    systemctl daemon-reload
    systemctl enable rustdesk-switcher
    
    echo "✅ systemd service installed"
    echo "Use the following commands to manage the service:"
    echo "  Start: sudo systemctl start rustdesk-switcher"
    echo "  Stop: sudo systemctl stop rustdesk-switcher"
    echo "  Status: sudo systemctl status rustdesk-switcher"
    echo "  Logs: sudo journalctl -u rustdesk-switcher -f"
fi

echo ""
echo "🎉 Installation completed!"
echo ""
echo "Configuration file location: $INSTALL_DIR/config/config.json"
echo "Please edit the configuration file and add your RustDesk server information"
echo ""
echo "Command usage:"
echo "  Validate config: rustdesk-validate"
echo "  Start program: rustdesk-switcher"
echo ""

# Run configuration validation
echo "Validating configuration file..."
cd "$INSTALL_DIR"
if python3 src/validate_config.py config/config.json; then
    echo "✅ Configuration file format is correct"
else
    echo "⚠️  Please check and modify the configuration file: $INSTALL_DIR/config/config.json"
fi

echo ""
echo "Installation completed!"
