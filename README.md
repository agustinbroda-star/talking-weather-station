# Talking Weather Station

Agustin Broda · ENGR 1050 · Fall 2026

A Raspberry Pi Pico W shows and announces temperature, relative humidity and air pressure. The live prototype used a BME280. The replay reads six saved triples from the earlier hardware tests, so a missing sensor cannot interrupt it.

- [Overview](index.html) shows the goal, outcome, OLED photograph and a spoken reading.
- [Components](components.html) explains the electronics and shows clips from the hardware tests.
- [Final demo](demo.html) pairs all six source frames with their spoken measurements. Select a record, press play, or use **Play all six**. The numbers are transcribed from the OLED at the displayed precision. The gaps are for playback.
- [Narrated replay](assets/Weather-Replay.mp4) plays without the website. The voice is synthesized. The images show the original tests.
- [Data](code/readings.csv) includes the source filename and position for each reading.

## Run on the Pico W

1. Keep the known working OLED and amplifier connections. Disconnect power before moving any wires. The sensor is optional and the replay never reads it. A sensor that holds a shared I²C line low can still interrupt the OLED electrically.
2. Choose **MicroPython (Raspberry Pi Pico)** in Thonny. Use **View › Files**. In the computer pane, open the extracted code folder.
3. Right-click **replay.bin** and choose **Upload to /**. Confirm that it appears in the Pico's top folder. This file is about 832 KiB. Keep the original speech.bin if present. An existing compatible 18-entry speech.bin can be used by itself for digit-by-digit speech.
4. Open [weather_replay.py](code/weather_replay.py) on the computer and press **Run**. The shell prints each reading. Allow about seven seconds for the first full frame. Subsequent frames only update changed blocks. No additional driver modules are required.
5. Stop with **Ctrl+C**. Set REPEAT to False for a single pass. START_AT selects a starting row from 1 to 6. The three-second PAUSE_SECONDS gap starts after each spoken reading. Running this file from Thonny leaves the original main.py intact.

The first OLED frame should show REPLAY 01/06, 27.6 C, 51.4 % and 1005.6 hPa. If the voice file is missing the program keeps displaying data. If the display is disconnected it tries again on the next record and continues audio.

### Signal map from the working program

| Pico W GPIO | Module connection |
| --- | --- |
| GP0 | OLED SDA, formerly shared with BME280 SDA |
| GP1 | OLED SCL, formerly shared with BME280 SCL |
| GP10 | NS4168 BCL |
| GP11 | NS4168 LRC |
| GP12 | NS4168 DIN |

The OLED uses I²C address 0x3C. The amplifier receives 16 kHz mono 16-bit PCM via I²S. Connect the speaker only to the amplifier output. The table lists signals and assumes the existing power and ground wiring.

### Audio and limitations

The new bank has 23 little-endian pairs of absolute byte offset and length. Its clips are a recorded-reading introduction, nine phrases ending in “point”, the ten digits and three units. The Python program streams at most 1,024 bytes of speech per read. The original speech.bin format has 18 entries and a different vocabulary. If both banks exist, the replay prefers replay.bin. The supplied clips cover the six stored measurements. Changing their integer portions can require new clips.

The prerecorded screen frames show the original weather station. The interactive speaker uses new Flite SLT speech assembled from the same clips as the supplied Pico voice bank. Original footage is cropped and muted. The OLED and finger-test clips run at 2× and 3×. The last hardware clip runs at normal speed. The replay logic was checked with simulated hardware. A physical retest of this version remains open.

## Host on GitHub Pages

Open index.html locally, or upload the extracted files, including both folders, to the root of a GitHub repository. Keep the three HTML files together. Under **Settings › Pages**, choose **Deploy from a branch**, then **main** and **/ (root)**. Save. Check the Pages URL while signed out. No build step or external service is needed.

## References and credits

- [ENGR 1050](https://natrask.github.io/engr1050-fall2026/) covers functions, loops, the Pico and Thonny. The layout follows the [example site](https://natrask.github.io/engr1050-project-template/index.html) and [project rubric](https://natrask.github.io/engr1050-fall2026/NewMaterial/FinalProject/rubric.html).
- [MicroPython I²S](https://docs.micropython.org/en/latest/library/machine.I2S.html) and the [BME280 library](https://github.com/robert-hh/BME280) used for the original sensor.
- Original hardware and project media by Agustin Broda. OpenAI ChatGPT and Codex assisted with troubleshooting, transcription, replay programming, simulated testing, speech preparation and the website. New audio synthesized with Flite SLT via FFmpeg. Font licenses accompany the assets.
