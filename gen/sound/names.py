"""Builds list.json: which prompt belongs to which sound. Names are in the order the prompts were sent; several prompts can share one sound.
usage: python3 names.py <saved result of creative_get_flow or creative_add_flow_list_node> [...]"""
import json, sys, os
N = {'short sounds': 'smg hit_stone hit_metal dry pump draw slime squeak gum_stick punch swing bodyhit foot_land cloth foot_slide roll cardoor_open cardoor_close shift car_land horn horn_truck horn_moto ball swish rim camera plop chomp flamingo coins bite dial click ping beep boing gum_pop scream_f1 scream_m1 hey_m hey_f ugh effort laugh_f laugh_m door_open door_close shell',
 'medium sounds': 'pistol shotgun launcher reload slime melon crash_light crash_med glass blowout can fence tree_crack hop nitro passby magnet_on magnet_throw chute splash squelch slidedoor shopbell shutter steeldoor lift crate wrench spray till buzz tune cast reel horn_boat gull growl scream_f scream_m gasp start_v8 start_moto ladder grumble_m grumble_f coconut signpost hydrant',
 'long sounds': 'boom boom_far crash_heavy debris tree_fall car_splash vault cheer win fail panic thunder thunder_far steps_stone steps_run steps_sand steps_wood steps_grass steps_water swim',
 'machine loops': 'v8_idle v8_mid v8_high i4_idle i4_mid i4_high diesel_idle diesel_mid diesel_high moto_idle moto_mid moto_high boat_idle boat_high rotor skid skid_dirt spray_road scrape fire siren_wail siren_yelp alarm magnet_hum afterburner propeller tyres windrush spray_boat shop',
 'ambience loops': 'amb_sea amb_city amb_night amb_birds amb_swamp amb_rain amb_crowd amb_marina',
 'set A': 'smg pistol shotgun hit_stone hit_metal dry pump reload slime punch swing cardoor_open cardoor_close horn ball camera click door_open glass',
 'set B': 'launcher draw bodyhit foot_land cloth foot_slide gum_stick squeak boing gum_pop shell rim swish plop chomp flamingo coins bite dial',
 'set C': 'shift car_land horn_truck horn_boat crash_light crash_med blowout can fence tree_crack hop nitro passby magnet_on magnet_throw chute splash signpost hydrant',
 'set D': 'squelch slidedoor shopbell shutter steeldoor lift crate wrench spray till buzz tune cast gull growl ladder door_close ping beep',
 'set E': 'scream_f scream_m scream_f1 scream_m1 hey_m hey_f ugh effort laugh_f laugh_m gasp grumble_m grumble_f whistle drink whoa reel horn_moto click',
 'set F': 'melon waterballoon pumpkin slime mud boomlet cartoon confetti plops rip',
 'set G': 'boom boom_far crash_heavy debris tree_fall car_splash vault cheer win fail panic thunder steps_run steps_sand steps_wood steps_grass steps_water swim start_v8',
 'set H': 'v8_idle v8_mid v8_high i4_idle i4_mid i4_high diesel_idle diesel_mid diesel_high moto_idle moto_mid moto_high boat_idle boat_high rotor',
 'set J': 'can ladder crate hit_stone hit_metal gum_pop cast blowout ball rim swish tree_fall foot_slide coins car_land dial shutter gasp camera',
 'set K': 'melon slime slime mud balloon mortar punch slap hey_m hey_f whoa grumble_m grumble_f drink buzz till wrench chute pump',
 'set L': 'alarm scrape skid_dirt spray_boat windrush amb_swamp spray_road skid fire amb_city amb_crowd tyres',
 'set M': 'pistol shotgun smg hit_stone launcher can ladder tree_fall buzz nitro passby chute magnet_on magnet_throw shift gull growl gasp punch',
 'set N': 'crash_light crash_med crash_heavy glass melon slime slime boomlet shell bodyhit splash cardoor_close cash whoosh signpost fence crash_light bush thunder',
 'set O': 'alarm scrape skid_dirt boat_mid rotor i4_idle diesel_high amb_sea amb_birds amb_rain magnet_hum afterburner',
 'set P': 'talk_m talk_m talk_f talk_f hi_m hi_f hey_m hey_f scream_f scream_m caralarm arcade gameover tree_fall can cone bikebell start_moto',
 'set Q': 'can can can shift rim swish buzz coins cash crash_light crash_light bush tree_fall hit_stone slime slime melon foot_slide drink',
 'set R': 'scrape scrape skid_dirt shop',
 'set S': 'rifle rifle hitbody hitbody pin clink gundrop gundrop shellin stick launcher boom magreload bodyfall',
 'set I': 'skid skid_dirt spray_road scrape fire siren_wail siren_yelp alarm magnet_hum afterburner propeller tyres windrush spray_boat shop'}
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); o = here + '/list.json'; L = json.load(open(o)) if os.path.exists(o) else {}
    for f in sys.argv[1:]:
        s = open(f).read(); d = json.loads(s[s.index('{'):])
        for q in d.get('nodes', []) + d.get('created_nodes', []):
            if not q.get('asset') or not q['asset'].get('inline_array'): continue
            k = q['label'].split(' - ')[-1].split(' (')[0]
            if k not in N: print('no names for', q['label']); continue
            it = [x['inline_text'] for x in q['asset']['inline_array']]; nm = N[k].split(); assert len(it) == len(nm), (k, len(it), len(nm))
            for n, p in zip(nm, it): L[p] = [n, k.split()[-1] if k.startswith('set') else k.split()[0]]
    json.dump(L, open(o, 'w'), indent=0, ensure_ascii=False); print(len(L), 'prompts for', len({v[0] for v in L.values()}), 'sounds')
