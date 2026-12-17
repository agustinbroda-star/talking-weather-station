"""ENGR 1050 | Talking weather station | run on the Pico W with Thonny.

Displays and announces six saved OLED readings. No sensor or external Python
modules needed. Use replay.bin for the new voice, or leave the existing
18-word speech.bin on the Pico for digit-by-digit speech.
"""
from machine import Pin, SoftI2C
import framebuf
import struct
import time

# Each string preserves exactly one decimal place, including the zero in 29.0.
# (degrees Celsius, relative humidity in percent, pressure in hPa)
READINGS = (
    ("27.6", "51.4", "1005.6"),  # IMG_0317, photo
    ("27.7", "52.2", "1005.7"),  # IMG_0319, 00:03
    ("27.7", "51.5", "1005.6"),  # IMG_0319, 00:24
    ("27.7", "51.3", "1005.6"),  # IMG_0321, 00:00
    ("28.4", "59.4", "1005.7"),  # IMG_0321, 00:39
    ("29.0", "48.5", "1003.1"),  # IMG_0328, 00:13
)

REPEAT = True             # False plays the six records just once
PAUSE_SECONDS = 3         # after the voice finishes
START_AT = 1              # 1 to 6
SDA, SCL, OLED = 0, 1, 0x3C
BCL, LRC, DIN = 10, 11, 12
RATE = 16000

# The 128 x 64 display uses eight horizontal pages of eight pixels each.
pixels = bytearray(1024)
screen = framebuf.FrameBuffer(pixels, 128, 64, framebuf.MONO_VLSB)
previous = bytearray(1024)


def command(bus, value):
    bus.writeto(OLED, bytes((0, value)))
    time.sleep_ms(5)


def open_oled():
    bus = SoftI2C(sda=Pin(SDA), scl=Pin(SCL), freq=50000, timeout=500000)
    # Page addressing, matching the working weather station.
    for value in (0xAE, 0xD5, 0x80, 0xA8, 0x3F, 0xD3, 0, 0x40,
                  0x8D, 0x14, 0x20, 0x02, 0xA1, 0xC8, 0xDA, 0x12,
                  0x81, 0x7F, 0xD9, 0xF1, 0xDB, 0x40, 0xA4, 0xA6, 0xAF):
        command(bus, value)
        time.sleep_ms(30)
    return bus


def display(bus, lines, first):
    screen.fill(0)
    for index, line in enumerate(lines):
        screen.text(line, 0, index * 16)
    # Re-address each block to avoid the partial-text glitch. Skip blocks
    # that already match on the second and subsequent frames.
    for page in range(8):
        for col in range(0, 128, 8):
            start = page * 128 + col
            block = pixels[start:start + 8]
            if not first and block == previous[start:start + 8]:
                continue
            command(bus, 0xB0 + page)
            command(bus, col & 15)
            command(bus, 0x10 | (col >> 4))
            bus.writeto(OLED, b'\x40' + block)
            time.sleep_ms(30)
    previous[:] = pixels


# The optional replay.bin has one introduction, nine phrases ending in
# "point", digits 0-9, and the three units. The old speech.bin has 18 words.
PREFIXES = (("27", "28", "29"), ("48", "51", "52", "59"), ("1003", "1005"))
BASE = (1, 4, 8)


def clip_numbers(row, new_voice):
    if new_voice:
        yield 0  # "Recorded reading"
    for field, value in enumerate(row):
        if new_voice:
            whole, digit = value.split(".")
            yield BASE[field] + PREFIXES[field].index(whole)
            yield 10 + int(digit)
            yield 20 + field
        else:
            yield 12 + field  # temperature is, humidity is, pressure is
            for char in value:
                yield 10 if char == "." else int(char)
            yield 15 + field  # degrees Celsius, percent, hectopascals
        yield -1  # pause between measurements


def open_voice():
    # Each record is an absolute byte offset and byte count (little endian).
    import os
    for path, count in (("/replay.bin", 23), ("/speech.bin", 18)):
        try:
            size = os.stat(path)[6]
            with open(path, "rb") as bank:
                table = []
                for i in range(count):
                    offset, length = struct.unpack("<II", bank.read(8))
                    if offset < count * 8 or length < 2 or length % 2 or offset + length > size:
                        raise ValueError("Invalid speech data")
                    table.append((offset, length))
            print("Voice file:", path)
            return path, table
        except (OSError, ValueError, TypeError):
            pass
    print("Display only. Upload replay.bin to the Pico's top folder and run again.")
    return None


def announce(audio, voice, row):
    path, table = voice
    silence = bytes(1600)  # 50 ms at 16 kHz, mono, signed 16-bit
    with open(path, "rb") as bank:
        for index in clip_numbers(row, path == "/replay.bin"):
            if index < 0:
                for n in range(6):
                    audio.write(silence)
                continue
            offset, remaining = table[index]
            bank.seek(offset)
            # Stream one small block at a time so the recording fits in RAM.
            while remaining:
                data = bank.read(min(1024, remaining))
                if not data:
                    raise ValueError("Incomplete speech file")
                audio.write(data)
                remaining -= len(data)
            audio.write(silence)
    time.sleep_ms(160)  # allow the final buffer to play


def main():
    bus = None
    audio = None
    voice = open_voice()
    if voice:
        try:
            from machine import I2S
            audio = I2S(0, sck=Pin(BCL), ws=Pin(LRC), sd=Pin(DIN),
                        mode=I2S.TX, bits=16, format=I2S.MONO,
                        rate=RATE, ibuf=4096)
        except (ImportError, OSError, ValueError) as err:
            print("I2S unavailable. Continuing with display only.", err)
    try:
        index = START_AT - 1
        while True:
            row = READINGS[index]
            lines = ("REPLAY %02d/%02d" % (index + 1, len(READINGS)),
                     "Temp: " + row[0] + " C", "Hum: " + row[1] + " %",
                     "Pres: " + row[2] + " hPa")
            print(" | ".join(lines))
            try:
                first = bus is None
                if first:
                    print("Writing the first OLED frame. Allow about 7 seconds.")
                    bus = open_oled()
                display(bus, lines, first)
            except OSError as err:
                print("OLED not responding. Retrying on the next record.", err)
                bus = None
            if audio is not None:
                try:
                    announce(audio, voice, row)
                except (OSError, ValueError) as err:
                    print("Voice playback failed.", err)
                    audio.deinit()
                    audio = None
            index += 1
            if index == len(READINGS):
                if not REPEAT:
                    break
                index = 0
            time.sleep(PAUSE_SECONDS if audio is not None else 5)
    except KeyboardInterrupt:
        print("Replay stopped.")
    finally:
        if audio is not None:
            audio.deinit()


if __name__ == "__main__":
    main()
