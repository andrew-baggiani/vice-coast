// What you see while the town loads: pictures shot in the game (tools/art.mjs) and a line worth knowing. A plain script on purpose: it runs before anything else has arrived.
(function () {
  var n = /town=(\w+)/, t; try { t = (n.exec(location.search) || n.exec(location.hash) || [])[1] || localStorage.getItem('vicecoast_town'); } catch (e) { } if (!t) t = (n.exec(window.name || '') || [])[1];
  var V = t == 'venice', tall = innerHeight > innerWidth ? '_p' : '', L = (V ? ['pier', 'pair', 'chase'] : ['guns', 'pair', 'chase']), box = document.getElementById('art'), tip = document.getElementById('tip'), now = null, i = 0, over = 0;
  document.getElementById('place').textContent = V ? 'Venice, Florida' : 'Last Resort, Florida';
  var T = ['Every door in town opens. Go on, try one.', 'Small crimes only count if somebody sees them and gets to finish the call.', 'Somebody always films it. The clip lands on your phone.', 'Pulled over? Saying sorry works more often than you think.', 'Hold Drift through a corner, then let go for a boost.', 'Playing as Cal or Wren? The other one is a call away: the face under the map.', 'People remember how you treated them, and say so the next time you meet.', 'In trouble? A garage paints your car in a new colour, and the police stop looking for it.', 'Cars can hop. Use it on whatever you cannot drive around.', 'Going down is not the end. You wake up in the park, a little poorer.'];
  if (V) T.unshift('A tall boat opens the drawbridge. The bridge makes a fine ramp.', 'There are shark teeth in the sand along the water.');
  var say = function (k) { tip.textContent = T[k % T.length]; }, k = Math.random() * T.length | 0; say(k);
  var show = function () { if (over) return; var m = new Image(); m.alt = ''; m.decoding = 'async'; if (!i) m.fetchPriority = 'high'; m.onload = function () { if (over) return; box.appendChild(m); m.className = i % 2 ? 'b' : 'a'; void m.offsetWidth; m.style.opacity = 1; var o = now; now = m; i++; if (o) setTimeout(function () { o.remove(); }, 1600); setTimeout(show, 6500); }; m.src = 'tex/title/' + L[i % L.length] + tall + '.webp'; };
  show(); var tm = setInterval(function () { say(++k); }, 5200);
  window.artOff = function () { over = 1; clearInterval(tm); tip.hidden = true; box.style.opacity = 0; setTimeout(function () { box.remove(); }, 1400); };
})();
