# LaserTrack — product brief

Status: requirements captured from Kyle on 2026-11-16; software and
electronics direction added 2026-11-18. Cartridge and slot are modelled and
printed (feel confirmed good, 2026-11-20). Set-top box first pass modelled
2026-11-20 (`cad/models/box.py`), not printed.
Software v1 running on the Pi since 2026-11-20: channels and Plex cartridges
(simulated tag) verified on the CRT. The RC522 was wired and read real
tags on 2026-11-21. 2026-11-24: NFC is being replaced by a cartridge PCB with contact
pads and pogo pins in the slot; see `cartridge.md`.
Items marked **Open** are not decided.

## What it is

A device for watching TV and movies from Kyle's own library that behaves like
old television rather than a streaming menu. It does two things:

1. **Channels.** Turn it on and it is already playing scheduled channels you
   flip through, like broadcast TV.
2. **Cartridges.** Insert a physical cartridge and it plays what that
   cartridge stands for: a movie, a show, a playlist, or any piece of media.

The cartridge is the centrepiece. If only one thing is excellent, it is the
feel of holding, inserting and watching a cartridge.

## Form factors

- **Set-top box** that plugs into a TV.
- **All-in-one TV**: a screen with the box built in. This may come later, or
  first.

Requirement: parts are portable between form factors. The cartridge receptacle
in particular is a self-contained module (slot, pogo pins and their
board) with a defined mounting interface, so the same model drops into the box
or the TV.

## Reference projects

LaserTrack is a combination of two existing open-source projects. Both run on
a Raspberry Pi under Linux and both play video with mpv.

| | FieldStation42 | 240-MP |
|---|---|---|
| What it gives us | Scheduled TV channels | Simple VCR-style media player, with NFC |
| Stack | Python, mpv | C++/Qt6 + QML, mpv |
| Media | Local folders per channel; mkv supported; network storage can be linked | Local files, Plex, Jellyfin, Emby; mkv supported |
| Control | Keyboard/IR via Flirc, web remote, REST API on port 4242, socket file | Keyboard, USB remotes, gamepads (7 actions) |
| NFC | None | PN532 USB or ACR122U; each card maps to content via a text file |
| Useful hook | `POST /player/break-in` plays a file then returns to the channel | Cards can be written from the UI |
| Licence | MPL-2.0 | GPL-3.0 |

Sources: https://github.com/shane-mason/FieldStation42 and
https://github.com/anthonycaccese/240-MP (read 2026-11-16).

Principle taken from 240-MP: navigation is not complicated. Few options, few
buttons, no deep menus.

## Software

Decided 2026-11-18 (option (a) of the three considered; see `decisions.md`).

- **FieldStation42 runs the channels, unmodified.**
- **A small LaserTrack daemon (Python) runs everything else**: it reads the
  cartridge slot, buttons, knob and IR receiver; switches between CHANNELS and
  CARTRIDGE mode; plays cartridges with its own mpv; drives the small screen
  and on-screen text.
- **The daemon owns all input.** The same button means different things per
  mode (Ch ▲ changes channel, or skips to the next episode), so FS42 and mpv
  never read keys directly.
- **Mode switching (changed 2026-12-03):** a toggle on the front panel picks
  TV or CARTRIDGE mode. A cartridge can sit in the slot while the box stays
  on TV; flipping the toggle to CARTRIDGE stops FS42's player and starts the
  cartridge, and flipping back returns to channels, which pick up whatever
  is scheduled now. A short "tape loading" clip covers the gap. Still open:
  what CARTRIDGE mode shows with no cartridge in, and whether pulling the
  cartridge out in CARTRIDGE mode returns to channels by itself.
- **Boot spinner (2026-12-03):** the small screen shows a loading icon as
  soon as the Pi can drive it after power-on. It replaces the status LED.
- **No menus on the TV.** On-screen text is passive and VCR-style (`▶ PLAY`,
  `CH 03`, loading screens), in the spirit of 240-MP. Cartridges are assigned
  from a small web page on the LAN, opened on a phone: insert a blank
  cartridge, the TV shows `UNASSIGNED CARTRIDGE`, pick its media on the page.
- **Plex for cartridges only** (see Media).
- **v1 (2026-11-19)** covers channels, cartridges through Plex, the
  assignment page and NFC. Not yet: buttons, knob, IR, LCD, DIP switch,
  loading clip. See `software/README.md`.

## Media

- Library lives on Kyle's NAS, exposed as a network share. Files are `.mkv`
  Blu-ray rips (mostly H.264 at 20–40 Mbps; some older discs may be VC-1 or
  MPEG-2, which the Pi 4 cannot decode in hardware).
- A Plex server also runs on the NAS, with hardware transcoding (Kyle,
  2026-11-19). Kyle currently watches over Wi-Fi with Plex transcoding down
  for the CRT.
- **Share:** SMB, `//192.168.1.157/storage`. The box mounts only its `media`
  folder, **read-only** (decided 2026-11-19, see `decisions.md`).
- **Cartridges play through Plex** (decided 2026-11-18), so they share Plex's
  Continue Watching with Kyle's phone:
  - Movie: start at Plex's saved position; report progress every ~10 s and
    "stopped" when the cartridge is pulled. Plex marks it watched at 90%.
  - Show: play Plex's On Deck episode for that show, then continue to the next.
  - Playlist or collection: the box remembers which item is current (Plex
    playlists don't); each item's position still comes from Plex. Shuffle is
    a per-cartridge option.
  - Quality: composite only for now (HDMI dropped 2026-12-03), so Plex is
    asked for a ~480p transcode.
- **Channels read the share directly**, as FS42 expects, and must not touch
  Plex watch history.
- **No duplicate library.** Kyle does not want transcoded copies of the
  library just for the channels; disk space is expensive.
- ~~How channels get playable quality without copies.~~ Measured 2026-11-19:
  the Pi 4 plays the raw files (H.264, 4K HEVC, and VC-1 in software) with
  0% dropped frames on composite once `mpv.conf` uses `profile=fast` and
  `hwdec=v4l2m2m-copy,drm`. VC-1 (72 files) is marginal. See `decisions.md`.
- **Open:** Ethernet or Wi-Fi. Measured 2026-11-21: the home Wi-Fi is
  2.4 GHz only and can't carry 35–40 Mbit/s Blu-ray rips for channels
  (stutters); Ethernet is needed unless channels change approach.

## Cartridge

Requirements:

- Looks and feels good; this is the priority over everything else.
- Fits inside a standard audio cassette case.
- The case carries a printed J-card.
- Printed in two halves, top and bottom, screwed together.
- Hex-socket screws visible on the top face as a design element.
- A small PCB on the bottom edge with 6 gold contact pads spread along its
  length (5V, GND, TX, RX, SWIO, 3V3) and a microcontroller that identifies the cartridge (2026-11-24,
  replaces the NFC tag; see `cartridge.md`).
- Optional internal weights for heft.
- Internal ribs on both halves; the front ones stiffen the label face
  (2026-11-20).
- LEDs in the cartridge while it plays, powered and driven through the
  contacts. Subtle, not distracting. They sit elsewhere in the cartridge,
  wired to the PCB.
- Room for later add-ons through connectors on the PCB, a small e-ink screen
  in particular (2026-11-24).
- Material: matte PLA, printed on the H2D.

Measured (2026-11-17): Kyle's cases are 103 x 64 x 14 mm inside, with
pegless trays. The cartridge is 101 x 62 x 12.5 mm (see `decisions.md`).

- Inserts into the box **long edge first**, about 1/3 in, label facing the
  user. The J-card carries the portrait poster; the cartridge label is a
  landscape version.
- M3 x 6 hex-socket screws, heads on the front (label) face.
- Contacts, PCB and lights: `cartridge.md`.

**Open:**

- ~~What a cartridge stores.~~ Decided 2026-11-18: only an ID (now the
  chip's factory unique ID, 2026-11-24); the box holds the ID-to-media table,
  so cartridges can be reassigned without rewriting.
- ~~NFC tag type.~~ Decided 2026-11-18: NTAG215 stickers. Superseded
  2026-11-24: no NFC; the cartridge PCB identifies it (`cartridge.md`).
- Screw size and whether threads are heat-set inserts or cut into the plastic.
- Weight material and target mass.
- ~~LED contact style.~~ Decided 2026-11-24: Mill-Max pogo pins in the slot
  floor against gold pads on the cartridge PCB. Still open: LED colour and
  behaviour, and whether they are in V1.
- ~~How the cartridge is retained and how insertion feels.~~ Decided
  2026-11-18: end tracks on rails, plus spring ball plungers clicking into
  seats on the back face (see `decisions.md`). Feel still to be tuned on a print.
- How much of the cartridge stays visible when inserted, which decides
  whether a J-card-style label or the LED is seen during playback.
- J-card template size and how it is printed.

## Controls

Decided 2026-11-18:

| Control | TV (channels) mode | Cartridge mode |
|---|---|---|
| Power | Safe shutdown / wake | same |
| Play/Pause | (none, or mute) | Pause / resume |
| Stop/Eject | (none) | Stop, save position to Plex, back to channels; Play resumes |
| Ch ▲ / Ch ▼ | Change channel | Next / previous episode (or seek in a movie) |
| Volume knob (rotary encoder) | Volume; press to mute | same |

- Buttons and knob are wired to Pi GPIO and read by Linux's kernel drivers
  (`gpio-keys`, `rotary-encoder`), which work on interrupts and don't drop
  presses while the Pi is busy decoding.
- **IR receiver is in V1** (hardware and input handling). Which remote to use
  (an old VCR remote, a bought one, or a custom printed one) is worked out later.
- First pass (2026-11-20): 12 x 12 mm tactile switches under printed caps,
  EC11 encoder with a printed knob. Not bought; easy to swap (`params.py`).
  Parts list: `electronics/box-parts.md`.
- **Open:** button feel once printed; whether Stop stays or pulling the
  cartridge is enough (4 buttons instead of 5).

## Hardware

Decided 2026-11-18 unless marked Open. Wiring goes in `electronics/` as pin maps.

| Part | Role | Notes |
|---|---|---|
| Raspberry Pi 4 (Kyle's) | Main board; runs FS42 and the daemon | 3.3 V logic. Only board in V1 |
| ~~RC522 NFC reader (Kyle's)~~ | Retired 2026-11-24 once the cartridge PCB works | Replaced by the slot's pogo-pin board (`cartridge.md`) |
| Slot pogo-pin board (custom PCB, 6× Mill-Max 0906) | Cartridge presence, ID, serial link, power and programming | Full-duplex 3.3 V UART to the Pi; 5 V through a current-limited switch (about 0.6 A) and a 3.3 V regulator fed from it. See `cartridge.md` |
| WCH-LinkE programmer | Flashes cartridge chips through the slot | USB to the Pi |
| 1.54" 240×240 IPS LCD (ST7789, SPI) | Cover art and progress in cartridge mode; channel number in TV mode | LCD rather than OLED: no burn-in from a channel number shown for hours. Suggested: Adafruit product 3787 (not bought) |
| 5 push buttons + EC11 rotary encoder with push | Controls above | |
| IR receiver (TSOP38238) | Remote, later | Behind one of the front perforation holes, so it doesn't show (2026-12-03) |
| Mode switch | TV or CARTRIDGE mode | Panel-mount mini toggle on the front panel beside the knob (2026-12-03; was the back-panel HDMI/composite switch) |
| Power button on GPIO3 | Safe shutdown and wake | Pulling power can corrupt the SD card |
| Heatsink + 30 mm 5 V fan | Cooling in a closed box | Pi switches the fan by temperature; exhausts through the top grille, intake through the front perforations |
| Back panel | Power jack, one 3.5 mm 4-pole AV jack (panel extension), Pi's own Ethernet/USB through a cutout | Kyle's AV cable splits video and stereo audio, so no RCA jacks (2026-11-20). HDMI dropped for now (2026-12-03) |
| 5 V 4 A barrel-jack supply (Mean Well GST25 series) | Power for everything | Panel 5.5 x 2.1 jack, then a short barrel-to-USB-C lead into the Pi (2026-11-20, replaces the official USB-C supply) |

- **No microcontroller in the box.** Superseded for cartridges 2026-11-24:
  each cartridge carries a small WCH RISC-V chip that also drives its lights
  (see `cartridge.md` and `decisions.md`). The box itself stays Pi only.

### Video output

- **Composite only for now (2026-12-03).** The Pi's own composite out to the
  CRT; `config.txt` is set for composite permanently. HDMI was dropped from
  the back panel and the output switch went with it. If HDMI comes back, it
  needs a panel extension and a way to pick the output again.
- ~~A switch on a GPIO pin selects HDMI or composite at boot~~ (superseded
  2026-12-03; the toggle is now the TV/CARTRIDGE mode switch).

## Set-top box

First pass modelled 2026-11-20; details and reasons in `decisions.md`.

- About 250 x 150 x 72 mm plus 5 mm feet. Styled after Kyle's reference
  photos: mint top and tan bottom shells with curled sides, lime chassis plate
  as a stripe at the seam, white inset panels, orange knob, black feet.
- Top: the cartridge slot (rim flush, like a bezel) and a fan grille.
- Front: screen, Power, Play/Pause, Stop, Ch ▲, Ch ▼, status LED, IR window,
  volume knob, perforated air intake.
- Back: power jack, HDMI, AV jack, output switch, Pi Ethernet/USB.
- SD card: reached by removing the back top tile (four screws underneath).
- Slot: the pogo-pin slot (`slot_pcb.py`) on 13 mm risers; its header
  plugs pass through an opening in the plate (2026-11-30).
- **Open:** every bought part's real dimensions (test pieces in
  `panel_test.py`); how it looks and prints.

## Scope

V1 is the set-top box with on-box buttons, IR receiver, channels, and
cartridge playback. Not in V1: the remote itself. Not decided for V1:
cartridge LEDs, the all-in-one TV.
