#!/usr/bin/env bash
# Enables the Linux kernel driver for the DHT21 on GPIO4 (+ internal pull-up at boot). Reboot after.
set -euo pipefail
CFG=/boot/firmware/config.txt
[ -f "$CFG" ] || CFG=/boot/config.txt
grep -q "^dtoverlay=dht11" "$CFG" || echo "dtoverlay=dht11,gpiopin=4" | sudo tee -a "$CFG" >/dev/null
grep -q "^gpio=4=" "$CFG" || echo "gpio=4=ip,pu" | sudo tee -a "$CFG" >/dev/null
echo "DHT21 kernel driver enabled in $CFG. Now reboot:  sudo reboot"
