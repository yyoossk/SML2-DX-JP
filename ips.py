import sys
def apply(rom, ips):
    rom = bytearray(rom); p = 5
    assert ips[:5] == b'PATCH'
    while True:
        if ips[p:p + 3] == b'EOF':
            p += 3
            if len(ips) >= p + 3: n = int.from_bytes(ips[p:p + 3], 'big'); rom = rom[:n]
            break
        o = int.from_bytes(ips[p:p + 3], 'big'); s = int.from_bytes(ips[p + 3:p + 5], 'big'); p += 5
        if s == 0:
            n = int.from_bytes(ips[p:p + 2], 'big'); v = ips[p + 2]; p += 3; d = bytes([v]) * n
        else:
            d = ips[p:p + s]; p += s
        if len(rom) < o + len(d): rom.extend(b'\0' * (o + len(d) - len(rom)))
        rom[o:o + len(d)] = d
    return bytes(rom)
def records(ips):
    p = 5; out = []
    while ips[p:p + 3] != b'EOF':
        o = int.from_bytes(ips[p:p + 3], 'big'); s = int.from_bytes(ips[p + 3:p + 5], 'big'); p += 5
        if s == 0: n = int.from_bytes(ips[p:p + 2], 'big'); p += 3; out.append((o, n))
        else: out.append((o, s)); p += s
    return out
if __name__ == '__main__':
    open(sys.argv[3], 'wb').write(apply(open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read()))
