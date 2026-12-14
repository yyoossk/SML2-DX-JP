# Build: DX(jap v1.0) + bugfixes -> target ROM, then one IPS that works on JP v1.0/1.1/1.2
import sys, os, zlib
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, W)
import ips
j = {k: open(W + f'rom/{k}.gb', 'rb').read() for k in ['j10', 'j11', 'j12']}
DXIPS = [os.path.join(dp, f) for dp, _, fs in os.walk(W + 'in') for f in fs if f.endswith('_jap.ips')][0]
rom = bytearray(ips.apply(j['j10'], open(DXIPS, 'rb').read()))

def put(off, data, expect=None):
    data = bytes.fromhex(data) if isinstance(data, str) else bytes(data)
    if expect is not None:
        e = bytes.fromhex(expect)
        assert rom[off:off + len(e)] == e, (hex(off), rom[off:off + len(e)].hex(), expect)
    rom[off:off + len(data)] = data

free = [0x3fbd]   # bank0 free (orig filler, untouched by DX): 0x3fbd-0x3fff
def alloc(n):
    a = free[0]; free[0] += n; assert free[0] <= 0x4000; return a
def le(v): return bytes([v & 255, v >> 8])

# ---- Fix 1 (v1.1): title-screen demo play debug removed
put(0x1409a, '0000', expect='280c')
# ---- Fix 2 (v1.2): pipe glitch - clear pipe state $A221 at level start
h = alloc(7)
put(h, 'ea6ea2' + 'ea21a2' + 'c9')
put(0x496, 'cd' + le(h).hex(), expect='ea6ea2')
# ---- Fix 3 (v1.2): checkpoint restart table: fill empty entries + entry 31
for i, v in {4: 'a4023d00a1025000', 17: 'b4002700b2005000', 24: 'd4012909c0015009', 25: 'd4014000c0016100',
             26: 'c4012f00c0015000', 27: '04013300f6005000', 28: 'c4012800b6015000', 29: 'a4013600af015000',
             30: 'b4012200be015000'}.items():
    put(0x377b + i * 8, v, expect='00' * 8)
ext = alloc(8); put(ext, '94002800a0005000')
h = alloc(22)
code = ('fa69a2' 'fe1f' '300b' '217b37' '878787' '5f1600' '19' 'c9' '21' + le(ext).hex() + 'c9')
assert len(bytes.fromhex(code)) == 22
put(h, code)
put(0x55ab, 'cd' + le(h).hex() + '18' + '%02x' % (0x55bb - (0x55ab + 5)) + '00' * 11,
    expect='217b37fa69a2cb27cb27cb275f160019')
# ---- Fix 4: pause on the exact frame Mario dies cancels the death -> only allow pause while $FF9B==4
h = alloc(13)
put(h, 'f09b' 'fe04' '2004' 'fa0ea2' 'c9' 'f6ff' 'c9')
put(0x2743, 'cd' + le(h).hex(), expect='fa0ea2')
# ---- more fixes
if os.path.exists(W + 'build/fixes_extra.py') and not os.environ.get('NOEXTRA'):
    exec(open(W + 'build/fixes_extra.py').read())

# header checksums
c = 0
for i in range(0x134, 0x14d): c = (c - rom[i] - 1) & 0xff
rom[0x14d] = c
g = sum(rom) - rom[0x14e] - rom[0x14f]; rom[0x14e] = (g >> 8) & 0xff; rom[0x14f] = g & 0xff
rom = bytes(rom)
open(W + 'build/target.gbc', 'wb').write(rom)

def mkips(target, bases):
    n = len(target); diff = bytearray(n)
    for b in bases:
        m = min(n, len(b))
        for i in range(n):
            if i >= m or b[i] != target[i]: diff[i] = 1
    recs = []; i = 0
    while i < n:
        if not diff[i]: i += 1; continue
        s = i
        while i < n and (diff[i] or (i + 6 < n and any(diff[i:i + 6]))): i += 1
        recs.append((s, i))
    out = bytearray(b'PATCH')
    def emit(o, data):
        k = 0
        while k < len(data):
            r = 1
            while k + r < len(data) and data[k + r] == data[k] and r < 0xffff: r += 1
            if r >= 16:
                out.extend((o + k).to_bytes(3, 'big') + bytes(2) + r.to_bytes(2, 'big') + bytes([data[k]])); k += r; continue
            e = k
            while e < len(data) and e - k < 0xffff:
                r = 1
                while e + r < len(data) and data[e + r] == data[e] and r < 16: r += 1
                if r >= 16: break
                e += 1
            if e == k: e = k + 1
            assert o + k != 0x454f46
            out.extend((o + k).to_bytes(3, 'big') + (e - k).to_bytes(2, 'big') + data[k:e]); k = e
    for s, e in recs: emit(s, target[s:e])
    out += b'EOF'
    return bytes(out)

p = mkips(rom, list(j.values()))
open(W + 'build/patch.ips', 'wb').write(p)
for k, b in j.items():
    assert ips.apply(b, p) == rom, k
print('target CRC32 %08x  size %d  ips %d bytes' % (zlib.crc32(rom), len(rom), len(p)))
for k, b in j.items(): print(k, '%08x' % zlib.crc32(b), '-> OK')
