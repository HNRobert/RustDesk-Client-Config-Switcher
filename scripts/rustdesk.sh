#!/bin/bash

# Previous version, used for reference
#---------------------------------------------------------------
#   -> filename : rustdesk.sh
#	-> sudo chmod u+x rustdesk.sh
#	-> Usage : ./rustdesk.sh
#----------------------------------------------------------------------------------------------------------------

clear
echo "┌────────────────────────────────────────────────────────────────────┐"
echo "│ This app is used for RUSTDESK                                      │"
echo "│ Purpose : restart rustdesk service after having selected a Network │"
echo "└────────────────────────────────────────────────────────────────────┘"
echo
echo "┌─────────────────────────────────────┐"
echo "│ Please, Select your Network below ! │"
echo "└─────────────────────────────────────┘"
echo "(1) - 192.168.1.2"
echo "(2) - xxx.xxx.xxx.xxx"

#rustdeskconfig file
rustdeskfile="/home/USERNAME/.config/rustdesk/RustDesk2.toml"

#asks the user to select his network
read -p "Network : " rustdesknetwork


#replace content of rustdeskconfig file using user's choice
case $rustdesknetwork in
    
  1) cat > $rustdeskfile << EOF
rendezvous_server = '192.168.1.2:21116'
nat_type = 1
serial = 0
[options]
allow-linux-headless = 'Y'
custom-rendezvous-server = '192.168.1.2'
local-ip-addr = '192.168.1.9'
direct-server = 'Y'
key = 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX'
verification-method = 'use-permanent-password'
EOF
    echo "192.168.1.2 Selected."
;;


  2) cat > $rustdeskfile << EOF
rendezvous_server = 'xxx.xxx.xxx.xxx:21116'
nat_type = 1
serial = 0
[options]
allow-linux-headless = 'Y'
custom-rendezvous-server = 'xxx.xxx.xxx.xxx'
local-ip-addr = '192.168.1.9'
direct-server = 'Y'
key = 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX'
verification-method = 'use-permanent-password'
EOF

echo "xxx.xxx.xxx.xxx Selected."
;;


*)
echo "bad choice: $rustdesknetwork"
;;
esac

#restart rustdesk service
echo "MYPASSWORD" | sudo -S service rustdesk restart 2> /dev/null

#stop rustdesk application
echo "MYPASSWORD" | sudo -S pkill rustdesk 2> /dev/null