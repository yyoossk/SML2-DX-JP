R=['b','c','d','e','h','l','[hl]','a'];RP=['bc','de','hl','sp'];RP2=['bc','de','hl','af'];CC=['nz','z','nc','c']
ALU=['add a,','adc a,','sub ','sbc a,','and ','xor ','or ','cp ']
def ins(m,pc):
    o=m[0]; b1=m[1] if len(m)>1 else 0; b2=m[2] if len(m)>2 else 0
    w=b1|b2<<8; rel=(pc+2+(b1-256 if b1>127 else b1))&0xffff
    x,y,z=o>>6,(o>>3)&7,o&7
    if o==0xcb:
        X,Y,Z=b1>>6,(b1>>3)&7,b1&7
        if X==0: return (['rlc','rrc','rl','rr','sla','sra','swap','srl'][Y]+' '+R[Z],2)
        return (['','bit','res','set'][X]+f' {Y},{R[Z]}',2)
    T={0x00:('nop',1),0x08:(f'ld [${w:04x}],sp',3),0x10:('stop',2),0x18:(f'jr ${rel:04x}',2),
       0x02:('ld [bc],a',1),0x12:('ld [de],a',1),0x22:('ld [hli],a',1),0x32:('ld [hld],a',1),
       0x0a:('ld a,[bc]',1),0x1a:('ld a,[de]',1),0x2a:('ld a,[hli]',1),0x3a:('ld a,[hld]',1),
       0x07:('rlca',1),0x0f:('rrca',1),0x17:('rla',1),0x1f:('rra',1),0x27:('daa',1),0x2f:('cpl',1),0x37:('scf',1),0x3f:('ccf',1),
       0x76:('halt',1),0xc9:('ret',1),0xd9:('reti',1),0xe9:('jp hl',1),0xf9:('ld sp,hl',1),0xf3:('di',1),0xfb:('ei',1),
       0xc3:(f'jp ${w:04x}',3),0xcd:(f'call ${w:04x}',3),0xe0:(f'ldh [$ff{b1:02x}],a',2),0xf0:(f'ldh a,[$ff{b1:02x}]',2),
       0xe2:('ld [c],a',1),0xf2:('ld a,[c]',1),0xea:(f'ld [${w:04x}],a',3),0xfa:(f'ld a,[${w:04x}]',3),
       0xe8:(f'add sp,{b1}',2),0xf8:(f'ld hl,sp+{b1}',2)}
    if o in T: return T[o]
    if x==0:
        if z==0 and o>=0x20: return (f'jr {CC[y-4]},${rel:04x}',2)
        if z==1: return ((f'ld {RP[y>>1]},${w:04x}',3) if not y&1 else (f'add hl,{RP[y>>1]}',1))
        if z==3: return (('inc ' if not y&1 else 'dec ')+RP[y>>1],1)
        if z==4: return ('inc '+R[y],1)
        if z==5: return ('dec '+R[y],1)
        if z==6: return (f'ld {R[y]},${b1:02x}',2)
    if x==1: return (f'ld {R[y]},{R[z]}',1)
    if x==2: return (ALU[y]+R[z],1)
    if z==0 and y<4: return ('ret '+CC[y],1)
    if z==1 and not y&1: return ('pop '+RP2[y>>1],1)
    if z==2 and y<4: return (f'jp {CC[y]},${w:04x}',3)
    if z==4 and y<4: return (f'call {CC[y]},${w:04x}',3)
    if z==5 and not y&1: return ('push '+RP2[y>>1],1)
    if z==6: return (ALU[y]+f'${b1:02x}',2)
    if z==7: return (f'rst ${y*8:02x}',1)
    return (f'db ${o:02x}',1)
def dis(rom,off,n,org=None):
    if org is None: org=off if off<0x4000 else 0x4000+(off&0x3fff)
    out=[];p=off;a=org
    while p<off+n:
        t,l=ins(rom[p:p+3],a)
        out.append(f'{p:05x} {a:04x}: {rom[p:p+l].hex():8s} {t}');p+=l;a+=l
    return '\n'.join(out)
def addr(bank,a): return a if a<0x4000 else bank*0x4000+(a-0x4000)
