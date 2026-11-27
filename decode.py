"""Decode USBPcap captures into the HID commands a host app sent to the keyboard.

    python decode.py captures\red-static-*.pcap            # list commands
    python decode.py captures\red-*.pcap --vid 3554        # only one vendor
    python decode.py --diff captures\red-*.pcap captures\blue-*.pcap

Shows, per device (VID:PID): HID SET_REPORT / GET_REPORT control transfers and
interrupt OUT transfers, i.e. what the app *sent*, plus the device's replies.
Ordinary key presses (interrupt IN) are hidden unless --all is given.
"""
import argparse, glob, struct, sys
from collections import defaultdict

LINKTYPE_USBPCAP = 249
XFER = {0: 'ISO', 1: 'INT', 2: 'CTRL', 3: 'BULK'}
REPORT_TYPE = {1: 'Input', 2: 'Output', 3: 'Feature'}


def read_pcap(path):
    with open(path, 'rb') as f:
        data = f.read()
    if len(data) < 24:
        return
    magic = data[:4]
    if magic == b'\xd4\xc3\xb2\xa1':
        e = '<'
    elif magic == b'\xa1\xb2\xc3\xd4':
        e = '>'
    else:
        raise ValueError(f'{path}: not a classic pcap file (pcapng not supported)')
    linktype = struct.unpack(e + 'I', data[20:24])[0]
    if linktype != LINKTYPE_USBPCAP:
        raise ValueError(f'{path}: linktype {linktype}, expected USBPcap (249)')
    off = 24
    while off + 16 <= len(data):
        sec, usec, incl, _orig = struct.unpack(e + 'IIII', data[off:off + 16])
        off += 16
        yield sec + usec / 1e6, data[off:off + incl]
        off += incl


def parse(pkt):
    """USBPcap packet header -> dict (always little-endian)."""
    if len(pkt) < 27:
        return None
    hlen, irp, status, func, info, bus, dev, ep, xfer, dlen = struct.unpack('<HQIHBHHBBI', pkt[:27])
    p = dict(irp=irp, status=status, func=func, from_dev=bool(info & 1), bus=bus, dev=dev,
             ep=ep, xfer=xfer, stage=None, data=pkt[hlen:hlen + dlen])
    if xfer == 2 and hlen >= 28:
        p['stage'] = pkt[27]  # 0 setup, 1 data, 2 status, 3 complete
    return p


class Device:
    def __init__(self):
        self.vid = self.pid = None
        self.events = []  # (time, text, payload bytes)
        self.out_eps = set()  # endpoints the host wrote to

    def name(self, bus, dev):
        if self.vid is None:
            return f'bus{bus}/dev{dev} (VID:PID unknown)'
        return f'{self.vid:04X}:{self.pid:04X} (bus{bus}/dev{dev})'


def hexs(b):
    return ' '.join(f'{x:02X}' for x in b)


def decode(paths, show_all=False):
    devs = defaultdict(Device)
    pending = {}  # irp -> setup info for control transfers awaiting data/completion
    for path in paths:
        for t, raw in read_pcap(path):
            p = parse(raw)
            if not p:
                continue
            key = (p['bus'], p['dev'])
            d = devs[key]

            if p['xfer'] == 2:  # control
                if p['stage'] == 0 and len(p['data']) >= 8:
                    bm, breq, wval, widx, wlen = struct.unpack('<BBHHH', p['data'][:8])
                    pending[p['irp']] = dict(bm=bm, req=breq, wval=wval, widx=widx, wlen=wlen,
                                             t=t, key=key, data=bytearray(p['data'][8:]))
                    continue
                s = pending.get(p['irp'])
                if not s:
                    continue
                if p['stage'] == 1 and not p['from_dev']:
                    s['data'] += p['data']  # OUT data stage
                    continue
                if p['stage'] in (1, 3) and p['from_dev']:
                    s['data'] += p['data']  # IN data or completion
                if p['stage'] == 3 or (p['stage'] == 1 and p['from_dev']):
                    pending.pop(p['irp'], None)
                    handle_ctrl(devs[s['key']], s, show_all)
                continue

            if p['xfer'] in (1, 3):  # interrupt / bulk
                is_in = bool(p['ep'] & 0x80)
                if not p['data']:
                    continue  # the URB submit (IN) or completion (OUT) carries no payload
                if is_in and not show_all:
                    # Replies on vendor endpoints are still interesting: keep IN on endpoints
                    # the host has also written to (heuristic for "command/response" pipes).
                    if (p['ep'] & 0x0F) not in d.out_eps:
                        continue
                if not is_in:
                    d.out_eps.add(p['ep'] & 0x0F)
                arrow = '<-' if is_in else '->'
                d.events.append((t, f'{arrow} {XFER[p["xfer"]]} EP{p["ep"] & 0x0F}{"in" if is_in else "out"}'
                                    f' len={len(p["data"])}', bytes(p['data'])))
    return devs


def handle_ctrl(d, s, show_all):
    bm, req, wval, widx, data = s['bm'], s['req'], s['wval'], s['widx'], bytes(s['data'])
    # Standard GET_DESCRIPTOR(Device) reply -> learn VID:PID
    if bm == 0x80 and req == 6 and (wval >> 8) == 1 and len(data) >= 12 and data[1] == 1:
        d.vid, d.pid = struct.unpack('<HH', data[8:12])
        return
    rtype, rid = wval >> 8, wval & 0xFF
    if bm == 0x21 and req == 0x09:
        d.events.append((s['t'], f'-> SET_REPORT {REPORT_TYPE.get(rtype, rtype)} id=0x{rid:02X} if={widx}'
                                 f' len={len(data)}', data))
    elif bm == 0xA1 and req == 0x01:
        d.events.append((s['t'], f'<- GET_REPORT {REPORT_TYPE.get(rtype, rtype)} id=0x{rid:02X} if={widx}'
                                 f' len={len(data)}', data))
    elif show_all or (bm & 0x60):  # class/vendor requests other than the above
        d.events.append((s['t'], f'.. CTRL bm=0x{bm:02X} req=0x{req:02X} wValue=0x{wval:04X} wIndex={widx}'
                                 f' len={len(data)}', data))


def expand(patterns):
    out = []
    for pat in patterns:
        out += sorted(glob.glob(pat)) or [pat]
    return out


def report(devs, vid=None):
    for (bus, dev), d in sorted(devs.items()):
        if not d.events or (vid is not None and d.vid != vid):
            continue
        print(f'\n=== {d.name(bus, dev)}: {len(d.events)} transfers')
        t0 = d.events[0][0]
        for t, text, payload in d.events:
            print(f'  {t - t0:8.3f}s  {text}')
            body = payload.rstrip(bytes(1))
            for i in range(0, len(body), 32):
                print(f'             {hexs(body[i:i + 32])}')
            if len(body) < len(payload):
                print(f'             ... +{len(payload) - len(body)} zero bytes')


def flat(devs, vid=None):
    return [(text.split(' len=')[0], payload) for d in devs.values()
            if vid is None or d.vid == vid for _, text, payload in d.events]


def diff(a, b):
    print(f'A: {len(a)} transfers, B: {len(b)} transfers')
    for i, ((ta, pa), (tb, pb)) in enumerate(zip(a, b)):
        if ta == tb and pa == pb:
            continue
        print(f'\n#{i}  A: {ta}\n     B: {tb}')
        n = max(len(pa), len(pb))
        cols = [j for j in range(n) if (pa[j] if j < len(pa) else None) != (pb[j] if j < len(pb) else None)]
        print(f'     bytes differing at offsets: {cols}')
        print('     A: ' + ' '.join(f'[{pa[j]:02X}]' if j in cols else f'{pa[j]:02X}' for j in range(len(pa))))
        print('     B: ' + ' '.join(f'[{pb[j]:02X}]' if j in cols else f'{pb[j]:02X}' for j in range(len(pb))))
    if len(a) != len(b):
        print(f'\n(lengths differ; {abs(len(a) - len(b))} extra transfers in the longer capture not compared)')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*')
    ap.add_argument('--vid', type=lambda s: int(s, 16), help='only this vendor id (hex)')
    ap.add_argument('--all', action='store_true', help='also show interrupt IN (typing) and other control traffic')
    ap.add_argument('--diff', nargs=2, metavar=('A', 'B'), help='compare two captures (globs ok, quote them)')
    a = ap.parse_args()
    if a.diff:
        da, db = (decode(expand([g]), a.all) for g in a.diff)
        diff(flat(da, a.vid), flat(db, a.vid))
    elif a.files:
        report(decode(expand(a.files), a.all), a.vid)
    else:
        ap.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
