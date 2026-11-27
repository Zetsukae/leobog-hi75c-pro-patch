# Leobog Hi75C Pro – USB protocol notes

Decoded from USB captures of LEOBOG ONE v2.0 (patched with an A3 profile), wired mode.
✅ = seen in a capture and confirmed by a diff. ❓ = guess, not yet confirmed.

## Transport
- Wired: VID:PID `258A:010C`, 2.4G dongle `3554:FA09` (not decoded yet).
- Everything goes through **HID Feature report `0x06`, 520 bytes**, on interface 1.
  Write = `SET_REPORT(Feature, 0x06)`. To read: send the request with SET_REPORT,
  then `GET_REPORT(Feature, 0x06)`. The reply starts by echoing the 8-byte header.

## Packet header (8 bytes)
| offset | value | meaning |
|---|---|---|
| 0 | `06` | report id |
| 1 | cmd | command; bit 7 set = read (`0x84` reads what `0x04` writes) ✅ |
| 2–3 | `00 00` | ❓ offset / page |
| 4–5 | `01 00` | ❓ always `01 00` so far |
| 6–7 | length, little-endian | number of data bytes that follow ✅ |

Data blocks that are written end with the trailer **`5A A5`** as their last two bytes ✅.

## Commands seen
| cmd | dir | len | what |
|---|---|---|---|
| `0x82` | read | 6 | model id → `03 00 00 00 00 A3` (Hi75C Pro = A3) ✅ |
| `0x84` / `0x04` | read / write | 128 | main config block (effect, brightness, … ❓). LEOBOG ONE reads it, then writes it back before every change ✅ |
| `0x0A` | write | 512 | colour palette table ✅ (see below) |
| `0x08` | write | 378 | per-LED direct colour frame, 126 × RGB ❓. This is what OpenRGB streams every ~1.5 s; all zeros = all LEDs black ✅ |

## `0x0A` colour palette table ✅
512 data bytes = groups of **7 RGB colours (21 bytes) per effect**, effect 0 first.
Factory default for each group: red, green, blue, yellow, magenta, cyan, white
(`FF0000 00FF00 0000FF FFFF00 FF00FF 00FFFF FFFFFF`). Group 0 is all zeros.

Setting the static effect to a colour in LEOBOG ONE only changed **colour #1 of group 1**
(data offset 21–23 = header offset 29–31): red `FF 00 00` vs blue `00 00 FF`.
The config block (`0x04`) was identical in both captures.

## Order LEOBOG ONE uses for "Apply"
1. `0x84` read config → 2. `0x04` write config (unchanged here) → 3. `0x0A` write palette.

## Still to decode
Config block layout (needs captures of: other effects, brightness 1 vs 4, speed, Win-lock),
key remaps, macros, knob, Fn layers, and the 2.4G dongle path.
