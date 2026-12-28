// What people write on Gullible, the phone feed (gull.js). SAYS: the line under a clip, by what happened. BACK: what others write under it, 'any' fits everything.
// {z} is the part of town, {n} the money, {me} whoever you are. Text only, nothing here is recorded.
const F = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, v.split('|')]));
export const SAYS = F({
  fight: 'one punch and good night|came out for a coffee, stayed for this|he said “make me”. so they did|nobody helped. we were all filming|left hook, right outside {z}|he walked in like a boss and left like a rug',
  boom: 'he was fine and then he was confetti|there is stuffing on my sandwich|do NOT stand near this person|heard a pop, looked up, found a sandal|{z} is usually so quiet|is he okay?? (he is not)',
  jump: 'I thought it was a plane|they did not even slow down|landed it. LANDED IT|who needs a bridge|gravity called in sick at {z}|my car can’t even do speed bumps',
  crash: 'parallel parking is hard ok|found a parking spot. it was a wall|airbags: yes. brakes: no|the car is now a smaller car|heard it from inside the shower|that is NOT what the pole is for',
  sand: 'excuse me this is a BEACH|they drove over my sandcastle. it had a moat|beach parking is getting out of hand|the crabs are unionizing over this|new lifeguard just dropped. runs on gas',
  chase: 'so many police cars and not one turn signal|they waved at me. THEY WAVED|live from {z}, send snacks|blue lights again. must be a weekday|if you are late for work today: it was this',
  mug: 'robbed in front of a smoothie bar|so polite about it too|I gave my statement to four hundred followers|he only had fridge magnets on him',
  till: 'Do you know this person? Our camera does.|Took ${n} and did not even buy gum.|Camera 2. Very flattering angle.|If you recognize them, please do not tag them. They will see it.',
  till2: 'Do you know these two? Our camera does.|Took ${n} and did not even buy gum. Either of them.|Camera 2. They found the good light.|One holds the gun, one holds the bag. Teamwork makes the crime work.',
  two: 'there are TWO of them|they finish each other’s felonies|one of them was not enough apparently',
  selfie: 'look who I met!!|nicest outlaw I ever met|smells like sunscreen and gasoline|mom I am famous by association|asked for a photo, got a photo, still have my wallet',
  dance: 'who invited them. never uninvite them|those moves are from another decade. nobody knows which|the speaker is fine. the dancing is not|been trying to copy this step since lunch|{z} has a floor show now|knees: gone. spirit: enormous',
  volley: 'that ball did nothing to deserve this|we have a ringer at {z}|smashed it so hard the crabs applauded|first to seven, last to leave|I was the referee. nobody asked me to be|playing like there is rent on the line',
  mine: 'good light today|working from home|wish you were here. not you, though|no filter, no permit|another quiet day'
});
export const BACK = F({
  any: 'first|this is my commute|who is filming and why so shaky|I live on that corner|link to the shirt?|not all heroes wear seat belts|my aunt was there. she is fine. she is thrilled|this is why I moved here|this is why I moved away|fake. you can see the strings|can confirm, I was the palm tree|the pelican saw everything|10/10 would watch again from further away|somebody check on the seagull|vertical video. finally, a professional|when is part two|I have watched this forty times and I have a job|respectfully: what|my dog barked at this|my lawyer says I was never here|zoom in on the guy with the ice cream',
  fight: 'terrible form. great result|that was my dentist|he had it coming since the parking thing|I felt that in my chair',
  boom: 'is that STUFFING|I found his hat in my pool|my dog brought home a sleeve|where did the rest of him go|so that’s what was on my balcony',
  jump: 'judges say 9.4|the landing gear is hopes and dreams|I was under that. hello|physics teacher here: no',
  crash: 'that will buff out|have they tried turning the wheel|the wall started it|I have that car. had',
  sand: 'my towel was THERE|lifeguard here: no|sand in the engine is forever|tide took my car once. karma',
  chase: 'let them cook|I pay taxes for this and honestly? worth it|turn left!! oh, they turned left|somebody get them a racing contract',
  mug: 'I would have given them my ex’s number too|cash? in this economy?|he has a family. and shares',
  till: 'that clerk deserves a raise|they wiped their feet on the way in|I was in aisle three. it was very calm|the snacks are overpriced so who is the real thief',
  selfie: 'jealous|blink twice if you need help|you two look great|ask them about the van|your thumb is in it',
  dance: 'my hips hurt from watching this|teach me. slowly|dad? is that you|somebody check on the speaker',
  volley: 'that was out|sign them|the ball wants a lawyer|I lost twenty on this',
  mine: 'icon|posting your own face is brave|turn yourself in|hire a photographer|we know where that is'
});
export const TAGS = 'irl|offline|_real|941|.sandy|.nofilter|.afterdark|_onthecoast|.tanlines|.exe|_official|.wav|_again|88'.split('|');
export const RANKS = [[0, 'Nobody in particular'], [500, 'Known on this street'], [5e3, 'Locally famous'], [5e4, 'Everybody has seen you'], [5e5, 'A statewide problem'], [5e6, 'A legend, unfortunately']];
