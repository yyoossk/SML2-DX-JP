# ---- Fix 5: file-select clear count glitch (ring the goal bell -> bonus game -> reset raises the count).
#      The count ($A2C5) is raised when the goal is reached, but the level's clear flag is only set later on
#      the map. The bonus game saves in between, so a reset there keeps the raised count without the clear.
#      Bonus-game saves now store the count without the pending +1 (same condition as the +1 at $3558).
BONUS_SAVE = 0x3980   # free space (bank 0, zero-filled by DX)
assert rom[BONUS_SAVE:BONUS_SAVE + 34] == bytes(34)
code = ('fa7da2' 'cb7f' '2018'          # ld a,[$a27d]; bit 7,a; jr nz,.plain   (level already cleared)
        'fab4a2' 'a7' '2012'            # ld a,[$a2b4]; and a;  jr nz,.plain     (no +1 was done)
        'fac5a2' 'f5' 'd601' '27' 'eac5a2'   # ld a,[$a2c5]; push af; sub 1; daa; ld [$a2c5],a
        'cd3429' 'f1' 'eac5a2' 'c9'     # call save; pop af; ld [$a2c5],a; ret
        'c33429')                       # .plain: jp save
b = bytes.fromhex(code); assert len(b) == 34, len(b)
put(BONUS_SAVE, b)
put(0x6070d, 'cd' + le(BONUS_SAVE).hex(), expect='cd3429')
put(0x60eab, 'cd' + le(BONUS_SAVE).hex(), expect='cd3429')
# ---- Fix 6: carrying an item into another level (touch a power-up / bell on the frame you pause, then exit).
#      The picked-up item waits in $A26C until the next frame; pausing and exiting leaves it there, and the next
#      level gives it to Mario. Clear $A26C when a level starts (same hook as fix 2, A = 0 here).
LVL_INIT = 0x39a2
assert rom[LVL_INIT:LVL_INIT + 10] == bytes(10)
put(LVL_INIT, 'ea6ea2' 'ea21a2' 'ea6ca2' 'c9')     # ld [$a26e],a; ld [$a221],a; ld [$a26c],a; ret
put(0x496, 'cd' + le(LVL_INIT).hex(), expect='cdbd3f')
