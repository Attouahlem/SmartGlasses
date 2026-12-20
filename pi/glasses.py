#!/usr/bin/env python3
"""
Smart glasses - Raspberry Pi 4 program.

Reads the sensors, reacts locally (obstacle -> vibration/buzzer, darkness -> LED),
and talks to the phone app over a WebSocket server on port 8765.

Run:            python3 glasses.py
Test one part:  python3 glasses.py --test led|buzzer|vibration|ultrasonic|ldr|dht|mpu|gps

Pins (BCM numbering, physical pin in brackets) - see WIRING.md:
  LED (night light)   GPIO17 [11]     status LED   GPIO27 [13]
  Buzzer              GPIO22 [15]     Vibration IN GPIO23 [16]
  HC-SR04 Trig        GPIO24 [18]     HC-SR04 Echo GPIO25 [22]  (through 1k/2k divider!)
  LDR (digital)       GPIO5  [29]     DHT21 data   GPIO4  [7]
  MPU-6050 SDA/SCL    GPIO2/3 [3/5]   GPS TX -> RXD GPIO15 [10], GPS RX -> TXD GPIO14 [8]

TRIAL MODE (--trial): temporary test build WITHOUT resistors - see WIRING-TRIAL.md.
  No LEDs (unless --led) / buzzer (beep -> vibration), HC-SR04 on 3.3 V, LDR (to GND) and DHT21 use the
  Pi's internal pull-ups. Same GPIO pins as the main build.
"""
import argparse
import asyncio
import json
import math
import subprocess
import time

# ---------------------------------------------------------------- pins
PIN_LED, PIN_STATUS, PIN_BUZZER, PIN_VIBRATION = 17, 27, 22, 23
PIN_TRIG, PIN_ECHO, PIN_LDR, PIN_DHT = 24, 25, 5, 4
PORT = 8765

OBSTACLE_WARN_M = 1.0     # vibrate below this distance
OBSTACLE_DANGER_M = 0.5   # vibrate + beep below this distance
OBSTACLE_STILL_S = 3.0    # same distance for this long -> stop warning until it changes
OBSTACLE_MOVE_M = 0.10    # a change bigger than this counts as a new / moving obstacle

TRIAL = False  # set by --trial (temporary build without resistors)
TRIAL_LED = False  # set by --led: the LEDs are wired (with their resistors) in the trial build


class NoDevice:
    """Stands in for a part that is not wired (LEDs / buzzer in trial mode)."""

    def on(self):
        pass

    def off(self):
        pass

    def toggle(self):
        pass


def ldr_input():
    from gpiozero import DigitalInputDevice
    if TRIAL:
        # LDR between GPIO5 and GND + internal pull-up: bright -> pin LOW -> value True ("light")
        return DigitalInputDevice(PIN_LDR, pull_up=True)
    # Main build: LDR to 3V3 + 10k to GND: bright -> pin HIGH -> value True ("light")
    return DigitalInputDevice(PIN_LDR, pull_up=None, active_state=True)


# ---------------------------------------------------------------- hardware (each part optional)
class Hardware:
    def __init__(self):
        from gpiozero import LED, Buzzer, DigitalOutputDevice, DistanceSensor

        self.vibration = DigitalOutputDevice(PIN_VIBRATION)
        if TRIAL and not TRIAL_LED:
            self.led = NoDevice()
            self.status_led = NoDevice()
        else:
            self.led = LED(PIN_LED)
            self.status_led = LED(PIN_STATUS)
        # no buzzer in trial mode: beep -> vibration pulse
        self.buzzer = self.vibration if TRIAL else Buzzer(PIN_BUZZER)
        self.sonar = self._try(lambda: DistanceSensor(echo=PIN_ECHO, trigger=PIN_TRIG, max_distance=4), "HC-SR04")
        self.ldr = self._try(ldr_input, "LDR")
        self.dht = self._try(self._make_dht, "DHT21")
        self.mpu = self._try(MPU6050, "MPU-6050")
        self.gps = self._try(GPS, "GPS")

    @staticmethod
    def _try(factory, name):
        try:
            return factory()
        except Exception as e:  # missing / unplugged part: keep running without it
            print(f"[warn] {name} unavailable: {e}")
            return None

    @staticmethod
    def _make_dht():
        return DHT21()

    def distance_m(self):
        return None if self.sonar is None else self.sonar.distance  # 0..max_distance

    def is_night(self):
        return None if self.ldr is None else not self.ldr.value

    def read_dht(self):
        if self.dht is None:
            return None, None
        return self.dht.read()


class DHT21:
    """
    DHT21 / AM2301 temperature + humidity.

    Prefers the Linux kernel driver (dtoverlay=dht11,gpiopin=4 in /boot/firmware/config.txt,
    added by setup.sh): the kernel times the signal far more precisely than Python, which matters
    when the data line only has the Pi's weak internal pull-up. Falls back to adafruit_dht.
    Readings are filtered: impossible values and sudden jumps are rejected.
    """

    def __init__(self):
        import glob
        self.iio = None
        for name_file in glob.glob("/sys/bus/iio/devices/iio:device*/name"):
            with open(name_file) as f:
                if f.read().strip().startswith("dht11"):
                    self.iio = name_file.rsplit("/", 1)[0]
        self.lib = None
        if self.iio is None:
            import adafruit_dht
            import board
            if TRIAL:  # no external 10k pull-up: use the Pi's internal one
                subprocess.run(["pinctrl", "set", str(PIN_DHT), "ip", "pu"], check=False)
            self.lib = adafruit_dht.DHT21(board.D4, use_pulseio=False)
        self.history = []  # last accepted (temp, hum)

    @property
    def source(self):
        return "kernel driver" if self.iio else "python library"

    def _raw(self):
        if self.iio:
            with open(f"{self.iio}/in_temp_input") as f:
                t = int(f.read()) / 1000
            with open(f"{self.iio}/in_humidityrelative_input") as f:
                h = int(f.read()) / 1000
            return t, h
        return self.lib.temperature, self.lib.humidity

    def _plausible(self, t, h):
        if t is None or h is None or not (-40 <= t <= 80) or not (0 <= h <= 100):
            return False
        if len(self.history) >= 3:
            ts = sorted(x[0] for x in self.history)
            hs = sorted(x[1] for x in self.history)
            mt, mh = ts[len(ts) // 2], hs[len(hs) // 2]
            if abs(t - mt) > 4 or abs(h - mh) > 20:  # a real room does not jump like that in 2 s
                return False
        return True

    def read(self):
        """Returns (temp, hum) or (None, None) when this attempt failed or looked wrong."""
        try:
            t, h = self._raw()
        except (OSError, RuntimeError):  # checksum / timeout: normal for DHT sensors, retry later
            return None, None
        if not self._plausible(t, h):
            self.rejected = getattr(self, "rejected", 0) + 1
            if self.rejected >= 5:  # conditions really changed: start over
                self.history.clear()
                self.rejected = 0
            return None, None
        self.rejected = 0
        self.history = (self.history + [(t, h)])[-5:]
        return round(t, 1), round(h, 1)


class MPU6050:
    """Minimal MPU-6050 driver (accelerometer only) over I2C bus 1, address 0x68."""

    ADDR = 0x68

    def __init__(self):
        from smbus2 import SMBus
        self.bus = SMBus(1)
        self.bus.write_byte_data(self.ADDR, 0x6B, 0)  # wake up
        self.bus.write_byte_data(self.ADDR, 0x1C, 0x10)  # accel range +-8 g

    def accel_g(self):
        d = self.bus.read_i2c_block_data(self.ADDR, 0x3B, 6)

        def word(h, l):
            v = (h << 8) | l
            return v - 65536 if v > 32767 else v

        return tuple(word(d[i], d[i + 1]) / 4096.0 for i in (0, 2, 4))  # 4096 LSB/g at +-8 g


class GPS:
    """NEO-6M on the UART (/dev/serial0, 9600 baud), NMEA parsed with pynmea2."""

    def __init__(self):
        import serial
        self.ser = serial.Serial("/dev/serial0", 9600, timeout=0)
        self.buf = b""
        self.fix = None  # (lat, lon)

    def poll(self):
        import pynmea2
        self.buf += self.ser.read(1024)
        *lines, self.buf = self.buf.split(b"\n")
        for raw in lines:
            line = raw.decode("ascii", "ignore").strip()
            if not line.startswith(("$GPRMC", "$GNRMC", "$GPGGA", "$GNGGA")):
                continue
            try:
                msg = pynmea2.parse(line)
            except pynmea2.ParseError:
                continue
            ok = getattr(msg, "status", "A") == "A" and getattr(msg, "gps_qual", 1) not in (0, None)
            if ok and msg.latitude and msg.longitude:
                self.fix = (msg.latitude, msg.longitude)
        return self.fix


def undervoltage():
    """True when the Pi reports low power supply voltage (weak power bank / battery almost empty)."""
    try:
        out = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=2).stdout
        return bool(int(out.strip().split("=")[1], 16) & 0x1)
    except Exception:
        return False


# ---------------------------------------------------------------- fall detection
class FallDetector:
    """Free fall (< 0.4 g) followed within 1 s by an impact (> 2.5 g) = fall."""

    def __init__(self):
        self.free_fall_at = 0.0
        self.last_fall = 0.0

    def update(self, ax, ay, az):
        g = math.sqrt(ax * ax + ay * ay + az * az)
        now = time.monotonic()
        if g < 0.4:
            self.free_fall_at = now
        elif g > 2.5 and now - self.free_fall_at < 1.0 and now - self.last_fall > 10:
            self.last_fall = now
            return True
        return False


# ---------------------------------------------------------------- main service
class Glasses:
    def __init__(self, hw: Hardware):
        self.hw = hw
        self.clients = set()
        self.led_mode = "auto"  # auto | on | off
        self.temp = self.hum = None
        self.fall = FallDetector()
        self.last_obstacle_msg = 0.0

    async def broadcast(self, msg):
        data = json.dumps(msg)
        for ws in list(self.clients):
            try:
                await ws.send(data)
            except Exception:
                self.clients.discard(ws)

    async def pulse(self, device, ms):
        device.on()
        await asyncio.sleep(ms / 1000)
        device.off()

    async def measure(self, ws, req_id, ms):
        """Scan step asked by the phone ("look right"...): median distance over `ms`.

        Replies {"type": "measure", "id", "cm"}; cm is None when nothing echoes back,
        which means open space (farther than the sensor's ~4 m range).
        """
        ms = max(300, min(ms, 4000))
        end = time.monotonic() + ms / 1000
        readings, misses = [], 0
        while time.monotonic() < end:
            d = self.hw.distance_m()
            if d is None:
                misses += 1
            else:
                readings.append(d)
            await asyncio.sleep(0.06)
        cm = None
        if readings and len(readings) >= misses:
            readings.sort()
            cm = round(readings[len(readings) // 2] * 100)
        try:
            await ws.send(json.dumps({"type": "measure", "id": req_id, "cm": cm}))
        except Exception:
            pass

    async def handle(self, ws):
        """One phone connection: receive commands (vibrate / beep / led)."""
        self.clients.add(ws)
        self.hw.status_led.on()
        print("[info] phone connected")
        try:
            async for raw in ws:
                try:
                    m = json.loads(raw)
                except ValueError:
                    continue
                if m.get("type") == "vibrate":
                    asyncio.create_task(self.pulse(self.hw.vibration, int(m.get("ms", 300))))
                elif m.get("type") == "beep":
                    asyncio.create_task(self.pulse(self.hw.buzzer, int(m.get("ms", 200))))
                elif m.get("type") == "led" and m.get("mode") in ("auto", "on", "off"):
                    self.led_mode = m["mode"]
                elif m.get("type") == "measure":
                    asyncio.create_task(self.measure(ws, m.get("id"), int(m.get("ms", 1200))))
        finally:
            self.clients.discard(ws)
            if not self.clients:
                self.hw.status_led.off()
            print("[info] phone disconnected")

    async def obstacle_loop(self):
        """Fast local loop (10 Hz): works even without the phone.

        An obstacle that stays at the same distance (a table, a wall while standing still)
        is announced for OBSTACLE_STILL_S seconds, then ignored until the distance changes,
        so the vibration never runs forever.
        """
        ref_d, still_since = None, time.monotonic()
        while True:
            d = self.hw.distance_m()
            now = time.monotonic()
            if d is not None and (ref_d is None or abs(d - ref_d) > OBSTACLE_MOVE_M):
                ref_d, still_since = d, now
            settled = now - still_since > OBSTACLE_STILL_S
            if d is not None and d < OBSTACLE_WARN_M and not settled:
                danger = d < OBSTACLE_DANGER_M
                self.hw.vibration.on()
                if danger:
                    self.hw.buzzer.on()
                await asyncio.sleep(0.08 if danger else 0.15)
                self.hw.vibration.off()
                self.hw.buzzer.off()
                if now - self.last_obstacle_msg > 5:
                    self.last_obstacle_msg = now
                    await self.broadcast({"type": "obstacle", "distance_cm": round(d * 100)})
                await asyncio.sleep(0.05 + d * 0.3)  # closer = faster pulses
            else:
                await asyncio.sleep(0.1)

    async def motion_loop(self):
        while True:
            if self.hw.mpu is not None:
                try:
                    if self.fall.update(*self.hw.mpu.accel_g()):
                        print("[alert] fall detected")
                        await self.broadcast({"type": "fall"})
                except OSError:
                    pass
            await asyncio.sleep(0.02)  # 50 Hz

    async def status_loop(self):
        """Night light + slow sensors + status message to the phone (1 Hz)."""
        n = 0
        while True:
            night = self.hw.is_night()
            if self.led_mode == "on" or (self.led_mode == "auto" and night):
                self.hw.led.on()
            else:
                self.hw.led.off()
            if n % 3 == 0:  # DHT21 can only be read every ~2 s
                t, h = self.hw.read_dht()
                if t is not None:
                    self.temp, self.hum = t, h
            fix = self.hw.gps.poll() if self.hw.gps else None
            d = self.hw.distance_m()
            await self.broadcast({
                "type": "status",
                "distance_cm": None if d is None else round(d * 100),
                "night": night,
                "temp": self.temp,
                "hum": self.hum,
                "gps": {"lat": fix[0], "lon": fix[1], "fix": True} if fix else {"fix": False},
                "undervoltage": undervoltage() if n % 10 == 0 else False,
            })
            n += 1
            await asyncio.sleep(1)

    async def run(self):
        import websockets
        async with websockets.serve(self.handle, "0.0.0.0", PORT):
            print(f"[info] glasses ready on port {PORT}")
            for _ in range(2):  # 2 short beeps = ready
                await self.pulse(self.hw.buzzer, 100)
                await asyncio.sleep(0.1)
            await asyncio.gather(self.obstacle_loop(), self.motion_loop(), self.status_loop())


# ---------------------------------------------------------------- single-part tests (wiring steps)
def run_test(part):
    from gpiozero import LED, Buzzer, DigitalOutputDevice, DistanceSensor
    print(f"Testing {part}{' (trial mode)' if TRIAL else ''} - Ctrl+C to stop")
    if TRIAL and (part == "buzzer" or (part == "led" and not TRIAL_LED)):
        print("Not used in trial mode (needs resistors).")
        return
    if part == "led":
        a, b = LED(PIN_LED), LED(PIN_STATUS)
        while True:
            a.toggle(); b.toggle(); time.sleep(0.5)
    if part == "buzzer":
        z = Buzzer(PIN_BUZZER)
        while True:
            z.beep(0.2, 0.8, n=1, background=False)
    if part == "vibration":
        v = DigitalOutputDevice(PIN_VIBRATION)
        while True:
            v.on(); time.sleep(0.5); v.off(); time.sleep(1)
    if part == "ultrasonic":
        s = DistanceSensor(echo=PIN_ECHO, trigger=PIN_TRIG, max_distance=4)
        while True:
            print(f"distance: {s.distance * 100:.0f} cm"); time.sleep(0.3)
    if part == "ldr":
        l = ldr_input()
        while True:
            print("light (day)" if l.value else "dark (night)"); time.sleep(0.5)
    if part == "dht":
        d = DHT21()
        print("reading with the", d.source)
        ok = tries = 0
        while True:
            tries += 1
            t, h = d.read()
            if t is None:
                print(f"retry   (ok {ok}/{tries})")
            else:
                ok += 1
                print(f"temperature: {t} C  humidity: {h} %   (ok {ok}/{tries})")
            time.sleep(2.5)
    if part == "mpu":
        m = MPU6050()
        while True:
            ax, ay, az = m.accel_g()
            print(f"ax={ax:+.2f} ay={ay:+.2f} az={az:+.2f}  |g|={math.sqrt(ax*ax+ay*ay+az*az):.2f}")
            time.sleep(0.2)
    if part == "gps":
        g = GPS()
        while True:
            print("fix:", g.poll() or "searching satellites (go outside)..."); time.sleep(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", choices=["led", "buzzer", "vibration", "ultrasonic", "ldr", "dht", "mpu", "gps"])
    ap.add_argument("--trial", action="store_true", help="temporary build without resistors (WIRING-TRIAL.md)")
    ap.add_argument("--led", action="store_true", help="with --trial: the LEDs are wired with their resistors")
    args = ap.parse_args()
    TRIAL = args.trial
    TRIAL_LED = args.led
    try:
        if args.test:
            run_test(args.test)
        else:
            asyncio.run(Glasses(Hardware()).run())
    except KeyboardInterrupt:
        print("\nbye")
