#!/usr/bin/env bash
# Smart glasses - one-time Raspberry Pi setup.
# Run on the Pi, inside the folder that contains glasses.py:   bash setup.sh
set -euo pipefail
cd "$(dirname "$0")"
DIR="$(pwd)"

echo "== 1/5 System packages"
sudo apt-get update
sudo apt-get install -y python3-venv python3-lgpio python3-smbus i2c-tools
# libgpiod (for the DHT21) has a different package name depending on the OS version
sudo apt-get install -y libgpiod3 || sudo apt-get install -y libgpiod2 || true

echo "== 2/5 Enable I2C (MPU-6050) and the serial port for the GPS (console off)"
sudo raspi-config nonint do_i2c 0
sudo raspi-config nonint do_serial_hw 0
sudo raspi-config nonint do_serial_cons 1
bash ./enable-dht-driver.sh   # DHT21 read by the kernel (more reliable)

echo "== 3/5 Python environment"
python3 -m venv --system-site-packages venv
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

echo "== 4/5 Allow GPIO / I2C / serial for user $USER"
sudo usermod -aG gpio,i2c,dialout "$USER"

echo "== 5/5 Auto-start service (enabled later, after wiring)"
sed -e "s#/home/pi/glasses#$DIR#g" -e "s#^User=pi#User=$USER#" glasses.service | sudo tee /etc/systemd/system/glasses.service >/dev/null
sudo systemctl daemon-reload

IP=$(hostname -I | awk '{print $1}')
echo
echo "Done. Glasses IP address: $IP   (enter it in the app: Settings -> Glasses address)"
echo "Reboot now:  sudo reboot"
