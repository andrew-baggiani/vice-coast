"""Turns the chosen takes into the sound banks the game loads: site/js/sfx/<bank>.js
usage: python3 pack.py [sound ...]        (no names = everything; writes report.json next to this file)
one   = one hit: trimmed to its start, rumble filtered, levelled, faded
cut   = every separate hit in the take becomes its own variation (footsteps, bounces)
loop  = seamless loop: the end is cross-faded into the start at the best matching point. A little extra is kept on both sides, because MP3 adds a short gap;
        the game loops between .12 s and .12 s + period, which is seamless wherever the gap falls
Every pick is written as <source name>:<first letters of the ElevenLabs generation id>, and two can be layered (see one)"""
import os, sys, glob, json, base64, subprocess, tempfile, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
from check import load
here = os.path.dirname(os.path.abspath(__file__)); SND = os.environ.get('SND', '/home/claude/snd'); OUT = here + '/../../site/js/sfx/'; SR = 44100; PAD = .12
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9))
B = {}  # bank -> {name: (kind, picks, options)}
def S(bank, name, kind, picks, **o): B.setdefault(bank, {})[name] = (kind, picks.split() if picks else [], o)
# ---- guns, hits and bangs
S('guns', 'pistol', 'one', 'pistol:kYa51 pistol:90kgq pistol:s8CNx pistol:wD3Qf pistol:KFTxD', len=1.0, hp=45, lvl=-12)
S('guns', 'smg', 'one', 'smg:b3rt2 smg:vDX13 smg:igG5T smg:ZlXnN smg:0qlea', len=.42, hp=70, lvl=-12)
S('guns', 'shotgun', 'one', 'shotgun:a3koq shotgun:BNA96 shotgun:Y67kQ shotgun:ycJ5O', len=1.5, hp=38, lvl=-11)
S('guns', 'launch', 'one', 'launcher:8lu2n launcher:fZnoi launcher:6oDNu', len=1.0, hp=40, lvl=-12)
S('guns', 'pump', 'one', 'pump:eYz3c pump:1nKaW', len=1.0, hp=120, lvl=-20)
S('guns', 'reload', 'one', 'reload:1OWge reload:h7YrH', len=1.1, hp=120, lvl=-20)
S('guns', 'dry', 'one', 'dry:IXqbd dry:SQ1rd', len=.3, hp=150, lvl=-20)
S('guns', 'draw', 'one', 'draw:gxZbf draw:fCpdm', len=.6, hp=150, lvl=-20)
S('guns', 'shell', 'one', 'shell:Jzo8M shell:ZJmv0', len=.9, hp=500, lvl=-22)
S('guns', 'ric', 'one', 'hit_stone:T6bmx hit_stone:gWMv8 hit_stone:YfKVW', len=.9, hp=90, lvl=-16)
S('guns', 'clank', 'one', 'hit_metal:QlLxy hit_metal:mueuF hit_metal:7QPWB', len=.6, hp=90, lvl=-15)
S('guns', 'pop', 'one', 'boomlet:MHPN0 boomlet:yeDKH boomlet:29Af4', len=1.5, hp=36, lvl=-11, bite=6)
S('guns', 'splat', 'one', 'waterballoon:UMowM+slime:QE2RI@.05*.9 melon:pUwZy+plops:WhNhJ@.05*.9 slime:QE2RI+slime:z11KI@0*.8 melon:pUwZy+slime:QE2RI@.05*.9 melon:pUwZy+slime:IyAqd@.05*.9 melon:zKWMV+plops:WhNhJ@.05*.9', len=1.4, hp=60, lvl=-14)
S('guns', 'goo', 'cut', 'plops:WhNhJ slime:kXEiv mud:immOY', n=6, min=.16, len=.34, hp=90, lvl=-18)
S('guns', 'squeak', 'one', 'squeak:koZAO squeak:qM9VT', len=.34, hp=250, lvl=-19)
S('guns', 'boom', 'one', 'boom:629uI boom:i4zRV boom:RDZkG boom:7I9T5', len=3.4, hp=30, lvl=-10, bite=6)
S('guns', 'boomfar', 'one', 'boom_far:* boom_far:*2', len=3.2, hp=30, lvl=-14, bite=5)
S('guns', 'debris', 'one', 'debris:bKevB debris:qC45v debris:1DdbV', len=2.2, hp=140, lvl=-20)
# ---- cars
S('cars', 'crash1', 'one', 'crash_light:5xndg crash_light:qhgar crash_light:uijLS crash_light:gVekc', len=1.1, hp=50, lvl=-14)
S('cars', 'crash2', 'one', 'crash_med:ElQVN crash_med:Adtqb crash_med:fUwJ5 crash_med:6vZgC', len=1.6, hp=40, lvl=-12)
S('cars', 'crash3', 'one', 'crash_heavy:gcyW9 crash_heavy:Rwjo3 crash_heavy:7Wjyw crash_heavy:jjCty', len=2.6, hp=36, lvl=-11)
S('cars', 'glass', 'one', 'glass:54c9W glass:OQ5JW glass:*3', len=1.6, hp=160, lvl=-16)
S('cars', 'blowout', 'one', 'blowout:6Ss1W blowout:o7TXW', len=1.6, hp=45, lvl=-13)
S('cars', 'land', 'one', 'car_land:i91Ie car_land:1UQsI car_land:2FS23', len=.9, hp=45, lvl=-14)
S('cars', 'body', 'one', 'bodyhit:pwI7f bodyhit:VM5HX bodyhit:IcuBr', len=.6, hp=45, lvl=-14)
S('cars', 'can', 'one', 'hit_metal:MGcal+can:PAPhE@.09*.45 hit_metal:QlLxy+can:TIR8k@.09*.45 hit_metal:QlLxy+can:Y413D@.09*.45 hit_metal:MGcal+can:TIR8k@.16*.6', len=1.7, hp=120, lvl=-17)
S('cars', 'planks', 'one', 'fence:5BliT fence:aNCih crate:EeeVE', len=1.2, hp=70, lvl=-14)
S('cars', 'sign', 'one', 'signpost:7yCqx signpost:gkZ5P', len=1.2, hp=150, lvl=-17)
S('cars', 'crack', 'one', 'tree_crack:4WMgY tree_crack:MNoij', len=.9, hp=60, lvl=-13)
S('cars', 'timber', 'one', 'tree_fall:Xj8BT tree_fall:pIn2c tree_fall:Q914o', len=2.0, hp=40, lvl=-14)
S('cars', 'gush', 'one', 'hydrant:cYpsp', len=2.0, hp=90, lvl=-18)
S('cars', 'exhaust', 'one', 'shift:MsOvX shift:BfJUe+boomlet:29Af4@.12*.4 shift:BfJUe+blowout:o7TXW@.12*.4', len=.9, hp=50, lvl=-15)
S('cars', 'caropen', 'one', 'cardoor_open:W8dym cardoor_open:XcyR7', len=.9, hp=70, lvl=-19)
S('cars', 'carshut', 'one', 'cardoor_close:hW4Dh cardoor_close:ltA7e cardoor_close:FKYe7', len=.7, hp=45, lvl=-16)
S('cars', 'start', 'one', 'start_v8:7fmqF start_v8:ULBk8', len=2.4, hp=45, lvl=-17)
S('cars', 'startmoto', 'one', 'start_moto:whoxU', len=1.8, hp=60, lvl=-18)
S('cars', 'cone', 'one', 'cone:zXQT3 cone:VEZW9', len=.7, hp=90, lvl=-18)
S('cars', 'caralarm', 'one', 'caralarm:SYjgb', len=2.5, hp=200, lvl=-19)
S('cars', 'horn', 'one', 'horn:P5Vp3 horn:zqSyq', len=1.0, hp=150, lvl=-17)
S('cars', 'horntruck', 'one', 'horn_truck:shl44 horn_truck:AL7CP', len=1.1, hp=90, lvl=-16)
S('cars', 'hornmoto', 'one', 'horn_moto:bqaPR horn_moto:4sk0a', len=.6, hp=250, lvl=-18)
S('cars', 'hornboat', 'one', 'horn_boat:JsEO8 horn_boat:xuyTt', len=1.3, hp=90, lvl=-16)
S('cars', 'nitro', 'one', 'nitro:8ViWG nitro:H5lEw', len=1.7, hp=60, lvl=-15)
S('cars', 'passby', 'one', 'passby:yLpAh passby:JLSUu passby:vqfVR', len=1.8, hp=70, lvl=-17, soft=1)
S('cars', 'whoosh', 'one', 'whoosh:YDWsP whoosh:dYJ1k', len=1.1, hp=60, lvl=-19, soft=1)
S('cars', 'hop', 'one', 'hop:yaHEp hop:tHcxw', len=.9, hp=120, lvl=-20)
S('cars', 'plunge', 'one', 'car_splash:ZhknS car_splash:llzB3', len=2.8, hp=45, lvl=-13)
# ---- moving about
S('moves', 'stone', 'cut', 'steps_stone:eXfyV steps_run:9wmmx', n=9, min=.2, len=.24, hp=90, lvl=-24)
S('moves', 'sand', 'cut', 'steps_sand:M6kZk steps_sand:bS2zf', n=7, min=.32, len=.36, hp=110, lvl=-24)
S('moves', 'wood', 'cut', 'steps_wood:VcHjg steps_wood:Pb2G6', n=8, min=.3, len=.28, hp=70, lvl=-23)
S('moves', 'grass', 'cut', 'steps_grass:DPI8c steps_grass:M8oJr', n=7, min=.32, len=.38, hp=140, lvl=-25)
S('moves', 'puddle', 'cut', 'steps_water:1gXSt steps_water:Bvf2c', n=7, min=.32, len=.45, hp=110, lvl=-22)
S('moves', 'swim', 'cut', 'swim:0NOsR swim:RIEPT', n=4, min=.7, len=1.0, hp=90, lvl=-20, soft=1)
S('moves', 'footland', 'one', 'foot_land:uXNso foot_land:mc4q3 foot_land:waKyX', len=.45, hp=55, lvl=-18)
S('moves', 'cloth', 'cut', 'cloth:XtlK2 cloth:26uA5', n=4, min=.35, len=.4, hp=200, lvl=-26, soft=1)
S('moves', 'scuff', 'one', 'foot_slide:rCHLu foot_slide:d5r24', len=.75, hp=200, lvl=-23, soft=1)
S('moves', 'punch', 'cut', 'punch:UehVz punch:0bIVJ punch:1u8Yp slap:JmstF', n=5, min=.4, len=.42, hp=45, lvl=-14)
S('moves', 'swing', 'one', 'swing:* swing:*2 swing:*3', len=.5, hp=120, lvl=-21, soft=1)
S('moves', 'splash', 'one', 'splash:E55W3 splash:HEVI9 splash:oyxOp', len=1.7, hp=70, lvl=-15)
S('moves', 'plop', 'one', 'plop:cvg1y plop:oBbHe', len=.5, hp=120, lvl=-19)
S('moves', 'chute', 'one', 'chute:oDOSD+chute:k92nK@.12*.7 chute:HmjOl+cloth:XtlK2@.25*.9', len=1.3, hp=50, lvl=-16, soft=1)
S('moves', 'boing', 'one', 'boing:F7HHW boing:VXQ77', len=.9, hp=80, lvl=-18)
S('moves', 'chomp', 'one', 'chomp:GefrR', len=.7, hp=80, lvl=-16)
# ---- people and animals
S('people', 'screamf', 'one', 'scream_f:31Cps scream_f:TFTaq scream_f:MXcVh scream_f1:njIua scream_f1:0muKq', len=1.5, hp=180, lvl=-19)
S('people', 'screamm', 'one', 'scream_m:MjtAb scream_m:qq55X scream_m:BC8DN scream_m1:GNsMA scream_m1:jp21H', len=1.4, hp=110, lvl=-18)
S('people', 'heym', 'one', 'hey_m:Ylriq hey_m:pYk9y hey_m:MgHM7 hey_m:K9Hdp', len=1.5, hp=110, lvl=-19)
S('people', 'heyf', 'one', 'hey_f:8veUy hey_f:MY0ia hey_f:2Y4p3 hey_f:xNc68', len=1.2, hp=180, lvl=-19)
S('people', 'talkm', 'one', 'talk_m:tbwav talk_m:RgqBP talk_m:F1K72', len=2.1, hp=110, lvl=-24, soft=1)
S('people', 'talkf', 'one', 'talk_f:LncQu talk_f:P7ToK talk_f:Ii4m2', len=2.1, hp=180, lvl=-24, soft=1)
S('people', 'ugh', 'one', 'ugh:IiZhm ugh:uGu0x', len=.8, hp=110, lvl=-19)
S('people', 'effort', 'one', 'effort:XMQrB effort:e91Qj', len=.6, hp=110, lvl=-23)
S('people', 'laughf', 'one', 'laugh_f:93cHR laugh_f:fgNvg', len=1.4, hp=180, lvl=-22)
S('people', 'laughm', 'one', 'laugh_m:HIsx9 laugh_m:O3BsM', len=1.4, hp=110, lvl=-22)
S('people', 'grumblem', 'one', 'grumble_m:QX8kv grumble_m:EbBhV', len=1.7, hp=110, lvl=-22)
S('people', 'grumblef', 'one', 'grumble_f:iyBaW grumble_f:qj1JN', len=1.2, hp=180, lvl=-22)
S('people', 'gasp', 'one', 'gasp:V3eIa gasp:ESMyo', len=1.4, hp=150, lvl=-20)
S('people', 'panic', 'one', 'panic:ecutQ panic:hQbFg', len=3.2, hp=150, lvl=-20, out=.9)
S('people', 'cheer', 'one', 'cheer:sNDFQ cheer:yOZsw', len=3.4, hp=120, lvl=-20, out=1.0)
S('people', 'whistle', 'one', 'whistle:AOvGY', len=1.2, hp=500, lvl=-22)
S('people', 'bite', 'one', 'bite:kmrDA', len=1.0, hp=120, lvl=-21)
S('people', 'drink', 'one', 'drink:Ft4M7', len=1.6, hp=100, lvl=-22)
S('people', 'growl', 'one', 'growl:qCF2J growl:Ux3KG', len=1.8, hp=45, lvl=-17)
S('people', 'flamingo', 'one', 'flamingo:2Ryk7 flamingo:XdPjM', len=1.3, hp=200, lvl=-22)
S('people', 'gull', 'one', 'gull:kqy9e gull:DSvS9', len=2.0, hp=400, lvl=-23)
# ---- doors, shops and gadgets
S('places', 'dooropen', 'one', 'door_open:9LHsT door_open:CPEyY', len=1.1, hp=90, lvl=-22)
S('places', 'doorshut', 'one', 'door_close:BpzXI door_close:sGvh5', len=.8, hp=55, lvl=-19)
S('places', 'slidedoor', 'one', 'slidedoor:IMZte', len=1.6, hp=80, lvl=-23)
S('places', 'shopbell', 'one', 'shopbell:Z8wvr shopbell:VOhB6', len=1.0, hp=600, lvl=-25)
S('places', 'shutter', 'one', 'shutter:QQbL0 shutter:rbAld', len=2.2, hp=70, lvl=-19)
S('places', 'steeldoor', 'one', 'steeldoor:xbqua', len=1.9, hp=60, lvl=-19)
S('places', 'lift', 'one', 'lift:W3mFh', len=1.3, hp=300, lvl=-23)
S('places', 'crate', 'one', 'crate:SXg7m crate:EeeVE', len=1.1, hp=80, lvl=-17)
S('places', 'wrench', 'one', 'wrench:Yhsjf wrench:Q1ZUz', len=1.5, hp=100, lvl=-19)
S('places', 'spray', 'one', 'spray:3NQ7z spray:A3qlg', len=1.7, hp=400, lvl=-23, soft=1)
S('places', 'till', 'one', 'till:cSfBq', len=1.0, hp=200, lvl=-19)
S('places', 'coins', 'one', 'coins:BY1OL coins:uGlRh', len=.8, hp=500, lvl=-21)
S('places', 'cash', 'one', 'cash:9GCoJ cash:8aLBs', len=.8, hp=300, lvl=-24, soft=1)
S('places', 'buzz', 'one', 'buzz:P54NJ', len=1.6, hp=60, lvl=-23)
S('places', 'tune', 'one', 'tune:GZdvM tune:NKuBp', len=1.1, hp=200, lvl=-24, soft=1)
S('places', 'camera', 'one', 'camera:ml8um camera:Lccoe', len=.4, hp=200, lvl=-21)
S('places', 'ball', 'cut', 'ball:TavRg ball:inRyL', n=4, min=.35, len=.42, hp=50, lvl=-17)
S('places', 'rim', 'one', 'rim:Hd344 rim:asmUF', len=.8, hp=80, lvl=-18)
S('places', 'swish', 'one', 'swing:5poIO+cloth:XtlK2@.08*.8 swing:ImHeu+swish:JdAgZ@.08*.8', len=.5, hp=450, lvl=-21, soft=1)
S('places', 'cast', 'one', 'cast:lutY9', len=.9, hp=120, lvl=-20, soft=1)
S('places', 'reel', 'one', 'reel:lKY2X reel:N6ikw', len=1.4, hp=250, lvl=-24)
S('places', 'vault', 'one', 'vault:qn62p vault:hfkRK', len=3.0, hp=40, lvl=-15)
S('places', 'dial', 'cut', 'dial:LlQ07 dial:Kx68W', n=5, min=.14, len=.15, hp=300, lvl=-23)
S('places', 'gumpop', 'one', 'gum_pop:97B2u gum_pop:H057j', len=.25, hp=150, lvl=-18)
S('places', 'gumstick', 'cut', 'gum_stick:oaeA4 gum_stick:sin9o', n=4, min=.2, len=.3, hp=100, lvl=-18)
S('places', 'zap', 'one', 'magnet_throw:Yccmm magnet_throw:A1MKF magnet_throw:Fl25C', len=1.2, hp=45, lvl=-14)
S('places', 'grab', 'one', 'magnet_on:MYuNb', len=1.2, hp=45, lvl=-14)
S('places', 'ping', 'one', 'ping:Qcl1L', len=.9, hp=250, lvl=-21)
S('places', 'beep', 'one', 'beep:GVQKI', len=.22, hp=250, lvl=-22)
S('places', 'click', 'one', 'click:1yvhr click:YWyoE', len=.12, hp=300, lvl=-24)
S('places', 'arcade', 'one', 'arcade:py2iz arcade:ifgKk', len=1.4, hp=200, lvl=-22)
S('places', 'gameover', 'one', 'gameover:b399W', len=1.6, hp=120, lvl=-22)
S('places', 'squelch', 'one', 'squelch:xJ2Ss squelch:OQwJM', len=1.3, hp=300, lvl=-24)
S('places', 'win', 'one', 'win:* win:*2', len=3.0, hp=90, lvl=-20, out=.5)
S('places', 'fail', 'one', 'fail:*', len=3.6, hp=80, lvl=-20, out=.4)
S('places', 'thunder', 'one', 'thunder:* thunder:*2', len=4.8, hp=28, lvl=-12, out=1.4)
S('places', 'thunderfar', 'one', 'thunder_far:*', len=4.6, hp=28, lvl=-16, out=1.4)
# ---- engines: idle, middle, high. The game slides between them by revs, using the measured pitch
# f = how often it fires, in Hz, read off the spectrum (a V8 at 650 rpm fires 43 times a second, a four-cylinder 22 times)
for k, L in {'v8': (('idle:dw7HC', 43.5), ('mid:1ERvA', 79.3), ('high:M6Hbq', 142), ('high:AVAKT', 230)), 'i4': (('idle:OSNn1', 23.3), ('mid:ZWhJB', 67.5), ('high:a2Fbv', 133)), 'diesel': (('idle:Q6H31', 40.3), ('high:K6QfH', 69), ('high:Lhh9o', 141)),
             'moto': (('idle:IPSqz', 35.4), ('mid:MBhvA', 100), ('high:Muv7E', 152)), 'boat': (('idle:t6zy6', 39), ('mid:U2lGB', 72.3), ('high:X7aoR', 141))}.items():
    for i, (g, f) in enumerate(L): S('engines', f'{k}{i}', 'loop', f'{k}_{g}', per=3.2, hp=32 if f < 60 else 45, lvl=-17, f=f, br=56, bite=5 if k in ('boat', 'moto') or f < 60 else 2)
S('engines', 'rotor', 'loop', 'rotor:Gh3km', per=5, hp=32, lvl=-16, br=64, bite=5)
S('engines', 'propeller', 'loop', 'propeller:YH7Wk', per=4, hp=36, lvl=-18, br=56)
S('engines', 'skid', 'loop', 'skid:QraAh', per=3.6, hp=250, lvl=-18, br=64)
S('engines', 'gravel', 'loop', 'skid_dirt:Fqz3l', per=3.6, hp=120, lvl=-19, br=56)
S('engines', 'wetroad', 'loop', 'spray_road:ODwxC', per=3.6, hp=250, lvl=-20, br=48)
S('engines', 'road', 'loop', 'tyres:X8jXj', per=4, hp=45, lvl=-20, br=48)
S('engines', 'scrape', 'loop', 'scrape:kBjvs', per=3, hp=200, lvl=-19, br=64)
S('engines', 'fire', 'loop', 'fire:BOew8', per=5, hp=50, lvl=-20, br=56)
S('engines', 'jet', 'loop', 'afterburner:rZHDV', per=3, hp=50, lvl=-18, br=56)
S('engines', 'hum', 'loop', 'magnet_hum:mQl3J', per=2.4, hp=45, lvl=-20, br=48)
S('engines', 'boatspray', 'loop', 'spray_boat:v5hSl', per=4, hp=250, lvl=-21, br=48)
S('engines', 'sirenwail', 'loop', 'siren_wail:jcBsf', per=5.2, seek=2.4, x=.06, hp=250, lvl=-18, br=56)
S('engines', 'sirenyelp', 'loop', 'siren_yelp:7EhE0', per=3, seek=1.4, x=.05, hp=250, lvl=-18, br=56)
S('engines', 'alarm', 'loop', 'alarm:2Wwfv', per=2.6, seek=1, x=.08, hp=300, lvl=-22, br=56)
S('engines', 'windrush', 'loop', 'windrush:9gELp', per=5, hp=70, lvl=-20, br=48)
# ---- places heard all the time
for n, src, per, l in (('sea', 'amb_sea:kpusg', 12.5, -21), ('city', 'amb_city:AjeoR', 8.6, -22), ('night', 'amb_night:7tKuq', 12, -24), ('birds', 'amb_birds:PPiN6', 12, -25), ('swamp', 'amb_swamp:YXyn8', 8.6, -23), ('rain', 'amb_rain:hO7Xi', 10, -21), ('crowd', 'amb_crowd:ugO18', 12, -25), ('shop', 'shop:PVb1N', 5, -28), ('marina', 'amb_marina:XINUj', 12, -25)):
    S('air', n, 'loop', src, per=per, hp=60 if n in ('sea', 'city', 'shop') else 150, lvl=l, br=48, x=1.2)

score = json.load(open(SND + '/score.json'))
same = lambda x: x.lower().translate(str.maketrans('l1o', 'ii0'))  # l, I and 1 look alike
def find(p):
    n, g = p.split(':')
    if g[0] == '*': L = sorted((k for k, q in score.items() if q['n'] == n), key=lambda k: -score[k]['match']); return SND + '/raw/' + L[int(g[1:] or 1) - 1]
    L = [f for f in glob.glob(f'{SND}/raw/{n}.*.mp3') if same(os.path.basename(f).split('.')[2]).startswith(same(g))]
    if len(L) != 1: raise SystemExit(f'{p}: {len(L)} matching files; takes: ' + ' '.join(os.path.basename(f).split('.')[2][:5] for f in glob.glob(f'{SND}/raw/{n}.*.mp3')))
    return L[0]
def hp(a, o): # rumble out, and with bite= some extra edge above 800 Hz, so that a bang still sounds big on a phone
    a = sosfiltfilt(butter(2, o['hp'], 'high', fs=SR, output='sos'), a); return a + (10 ** (o['bite'] / 20) - 1) * sosfiltfilt(butter(1, 800, 'high', fs=SR, output='sos'), a) if o.get('bite') else a
def env(a, ms=10): h = int(SR * ms / 1000); n = len(a) // h; return np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)
def loud(a): # the loudest tenth of a second, weighted towards what ears notice
    w = sosfilt(butter(1, 180, 'high', fs=SR, output='sos'), a); w = w + .6 * sosfilt(butter(1, 1500, 'high', fs=SR, output='sos'), a); h = SR // 40; n = max(4, len(w) // h); w = np.pad(w, (0, max(0, n * h - len(w)))); e = (w[:n * h].reshape(n, h) ** 2).mean(1); return db(np.sqrt(np.convolve(e, np.ones(4) / 4, 'valid').max() if len(e) > 4 else e.max()))
def limit(a, top=.89): # soft ceiling that keeps the punch of a bang
    e = np.abs(a); 
    if e.max() <= top: return a
    k = int(SR * .0015); from scipy.ndimage import maximum_filter1d, uniform_filter1d
    g = np.minimum(1, top / np.maximum(maximum_filter1d(e, 2 * k + 1), 1e-9)); r = np.empty_like(g); c = 1.; rel = np.exp(-1 / (SR * .05))
    for i in range(len(g)): c = g[i] if g[i] < c else 1 - (1 - c) * rel if c < g[i] else c; r[i] = min(c, g[i])
    return np.clip(a * uniform_filter1d(r, k), -top, top)
def level(a, l): return limit(a * 10 ** (min(30, l - loud(a)) / 20))
def ends(a, o): # trim to the first real sound, fade the end
    e = env(a, 5); d = db(e); pk = d.max(); s = np.argmax(d > pk - (38 if o.get('soft') else 26)); s = max(0, int(s * SR * .005) - int(SR * (.03 if o.get('soft') else .004))); a = a[s:s + int(SR * (o['len'] + .05))]
    d = db(env(a, 10)); live = np.where(d > d.max() - 46)[0]; n = min(len(a), int((live[-1] + 2) * SR * .01), int(SR * o['len'])); a = a[:n].copy(); f = int(SR * min(o.get('out', .12 if n > SR * .5 else .05), n / SR * .5)); a[-f:] *= np.linspace(1, 0, f) ** 1.6; q = int(SR * (.012 if o.get('soft') else .0012)); a[:q] *= np.linspace(0, 1, q); return a
def cuts(a, o): # separate hits
    e = db(np.convolve(env(a, 5), np.ones(4) / 4, 'same')); top = e.max(); L = []; m = int(o['min'] / .005); i = 0
    while i < len(e):
        w = e[i:i + m]
        if e[i] > top - 17 and e[i] >= e[max(0, i - m // 2):i + m // 2 + 1].max(): L.append(i); i += m // 2
        i += 1
    R = []
    for j, p in enumerate(L):
        lo = max(0, p - int(.12 / .005), (L[j - 1] + p) // 2 if j else 0); s = p
        while s > lo and e[s] > e[p] - 24: s -= 1
        nx = L[j + 1] if j + 1 < len(L) else len(e); t = min(int((s * .005 + o['len']) * SR), len(a), int((nx * .005 - .05) * SR)); b = a[int(s * .005 * SR):t].copy()
        if len(b) < SR * .06: continue
        f = int(min(len(b) * .45, SR * .09)); b[-f:] *= np.linspace(1, 0, f) ** 1.5; q = int(SR * (.02 if o.get('soft') else .0015)); b[:q] *= np.linspace(0, 1, q); R.append((e[p], b))
    return R
def seam(a, per, seek): # for sirens and bells: the place and length where the sound comes round to the same note again
    h = int(SR * .01); n = 2048; w = np.hanning(n); F = np.array([np.abs(np.fft.rfft(a[i:i + n] * w))[8:300] for i in range(0, len(a) - n, h)]); F = np.log(F + 1e-3); F -= F.mean(1, keepdims=True); F /= np.linalg.norm(F, axis=1, keepdims=True); best = (-9, 0, 0); k = 8
    for st in range(k, len(F) - int((per - seek) * 100) - k, 4):
        for P in range(int((per - seek) * 100), int((per + seek) * 100)):
            if st + P + k >= len(F): break
            q = float((F[st - k:st + k] * F[st + P - k:st + P + k]).sum() / (2 * k)) + .004 * P / 100
            if q > best[0]: best = (q, st * h, P * h)
    return best
def loop(a, o): # returns pad + one exact period + pad
    X = int(SR * o.get('x', .3)); P = int(SR * o['per']); room = len(a) - X; P = min(P, room - int(SR * .3)); best = (-9, 0, P); ref = resample_poly(a, 1, 4); r4 = SR // 4; x = X // 4; tr = [0]
    if o.get('seek'): q, st0, P = seam(a, o['per'], o['seek']); tr = [st0]
    for st in (tr if o.get('seek') else np.linspace(0, max(0, room - P - int(SR * .25)), 7).astype(int)): # try a few places, keep the one whose ends fit best
        h = ref[st // 4:st // 4 + x]; sp = .004 if o.get('seek') else .2; lo = (st + P) // 4 - int(r4 * sp); w = ref[lo:lo + x + int(r4 * sp * 2)]
        if len(w) < x + 8: continue
        c = np.correlate(w, h, 'valid'); en = np.sqrt(np.convolve(w ** 2, np.ones(x), 'valid') * (h ** 2).sum() + 1e-12); q = c / en; k = int(q.argmax()); e = db(env(a[st:st + P], 250)); s = q[k] - .02 * e.std() - .02 * abs(e[:len(e) // 2].mean() - e[len(e) // 2:].mean())
        if s > best[0]: best = (s, st, (lo + k) * 4 - st, float(q[k]))
    _, st, P, cor = best; seg = lambda i, n: a[i:i + n]; f = 40; c0 = seg(st, X); L = [(float((c0 * seg(st + P + d, X)).sum()), d) for d in range(-f, f + 1) if st + P + d + X <= len(a)]; P += max(L)[1]
    t = np.linspace(0, 1, X); u, v = np.cos(t * np.pi / 2), np.sin(t * np.pi / 2); c = max(0, cor); g = np.sqrt(u * u + v * v + 2 * c * u * v); b = a[st:st + P].copy(); b[:X] = (a[st + P:st + P + X] * u + b[:X] * v) / g; m = int(PAD * SR); return np.concatenate([b[-m:], b, b[:m]]), P / SR, cor
def enc(a, br=0, q=5):
    with tempfile.TemporaryDirectory() as d:
        (np.clip(a, -1, 1) * 32767).astype('<i2').tofile(d + '/a.raw'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', d + '/a.raw', *(['-b:a', f'{br}k', '-ar', '32000'] if br and br < 60 else ['-b:a', '64k'] if br else ['-q:a', str(q)]), d + '/a.mp3'], check=True); return open(d + '/a.mp3', 'rb').read()
def one(p, o): # a+b@.09*.45 = take b laid over take a, .09 s later, at 45% of its level: a clean hit plus the ring or slop that follows sounds truer than either alone
    x = 0
    for r in p.split('+'):
        q, _, t = r.partition('@'); d, k = map(float, t.split('*')) if t else (0, 1); b = ends(hp(load(find(q)), o), {**o, 'len': o['len'] - d}); b = b / np.abs(b).max() * k if '+' in p else b; b = np.pad(b, (int(d * SR), 0)); n = max(len(b), np.size(x)); x = np.pad(np.atleast_1d(x), (0, n - np.size(x))) + np.pad(b, (0, n - len(b)))
    return x
if __name__ == '__main__':
    only = sys.argv[1:]; os.makedirs(OUT, exist_ok=True); rp = here + '/report.json'; rep = json.load(open(rp)) if only and os.path.exists(rp) else {}; keep = SND + '/final'; os.makedirs(keep, exist_ok=True); tot = 0
    for bank, D in B.items():
        out = {}; f = OUT + bank + '.js'
        if only and os.path.exists(f): s = open(f).read(); out = json.loads(s[s.index('{'):s.rindex('}') + 1])
        for n, (kind, picks, o) in D.items():
            if only and n not in only: continue
            for q in glob.glob(f'{keep}/{n}.*'): os.remove(q)
            V = []; info = {'kind': kind, 'from': ['+'.join(os.path.basename(find(q.split('@')[0]))[:-4] for q in p.split('+')) for p in picks]}
            if kind == 'cut': 
                C = sorted((c for p in picks for c in cuts(hp(load(find(p)), o), o)), key=lambda c: -c[0]); V = [c[1] for c in C[:o['n']]]
            elif kind == 'one': V = [one(p, o) for p in picks]
            else:
                b, per, cor = loop(hp(load(find(picks[0])), o), o); V = [b]; info.update(period=round(per, 5), fit=round(cor, 2))
                if o.get('f'): info['hz'] = o['f']
            V = [level(v, o['lvl']) for v in V]; M = [enc(v, o.get('br', 0), 5 if bank in ('guns', 'cars') else 6) for v in V]; info.update(takes=len(V), secs=round(sum(map(len, V)) / SR, 2), kb=round(sum(map(len, M)) / 1024, 1), loud=[round(float(loud(v)), 1) for v in V], peak=[round(float(db(np.abs(v).max())), 1) for v in V]); rep[n] = {'bank': bank, **info}
            for i, m in enumerate(M): open(f'{keep}/{n}.{i}.mp3', 'wb').write(m)
            out[n] = [base64.b64encode(m).decode() for m in M] if kind != 'loop' else {'p': info['period'], **({'hz': info['hz']} if 'hz' in info else {}), 'd': base64.b64encode(M[0]).decode()}
        out = {n: out[n] for n in D if n in out}; open(f, 'w').write('// recorded with ElevenLabs, packed by gen/sound/pack.py\nexport default ' + json.dumps(out, separators=(',', ':')) + ';\n'); z = os.path.getsize(f); tot += z; print(bank, len(out), 'sounds', z // 1024, 'KB', flush=True)
    json.dump(rep, open(rp, 'w'), indent=0); print('total', tot // 1024, 'KB,', sum(r['takes'] for r in rep.values()), 'recordings,', round(sum(r['secs'] for r in rep.values())), 's')
