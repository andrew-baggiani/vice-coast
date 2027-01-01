"""Who comes from the library, and what they do in the game.
role  whose place they take (same lines, voice, temper, places) or a new name; like: whose lines and voice a new one speaks
h     height in metres; base: the bare body whose face shapes they borrow
bare  which parts show skin: hands forearms arms chest shins legs feet neck
lid   0: glasses or a visor, the eyes stay painted; lip 0: a beard hides the mouth
sand  0: not dressed for the beach
pale  how much darker than the face something may be and still be skin (Lab lightness): for clothes in nearly the colour of the skin"""
M = lambda **k: dict(dict(gender=1, age=.5, muscle=.6, weight=.5, height=.5, prop=.8), **k); F = lambda **k: dict(dict(gender=0, age=.5, muscle=.5, weight=.5, height=.5, prop=.8, cup=.5, firm=.6), **k)
CAST = {
 'rodrigo-espinosa': dict(role='suit', h=1.80, base=M(age=.62), lid=0, sand=0),
 'soraya-nassar': dict(role='night', h=1.68, base=F(age=.62), sand=0),
 'dawit-tesfaye': dict(role='bouncer', h=1.88, base=M(age=.62, muscle=.7), sand=0),
 'marek-jankowski': dict(role='worker', h=1.80, base=M(age=.66, weight=.6), sand=0),
 'earl-yazzie': dict(role='grandpa', h=1.75, base=M(age=.8, weight=.6)),
 'jalen-boateng': dict(role='street', h=1.80, base=M(age=.4)),
 'harpreet-gill': dict(role='clerk', h=1.80, base=M(age=.5), bare='hands arms'),
 'tadesse-girma': dict(role='runner', h=1.74, base=M(age=.5, weight=.35), bare='hands arms chest legs'),
 'bryn-griffiths': dict(role='bigman', h=1.84, base=M(age=.62, weight=.75)),
 'clarisse-uwimana': dict(role='office', h=1.72, base=F(age=.45)),
 'ronan-fitzroy': dict(role='jogger', h=1.76, base=F(age=.45, muscle=.8), bare='hands arms chest legs', pale=-17),
 'clarence-washington': dict(role='jazz', like='grandpa', h=1.78, base=M(age=.8), lid=0),
 'samuel-adeyemi': dict(role='fed', like='suit', h=1.86, base=M(age=.55, muscle=.7)),
 'darnell-broadus': dict(role='boxer', gloves=1, like='runner', h=1.86, base=M(age=.5, muscle=.95), bare='hands arms chest legs'),
 'callum-mackinnon': dict(role='fisher', like='bigman', h=1.82, base=M(age=.66, weight=.75)),
 'ibrahima-sarr': dict(role='baller', like='street', h=1.98, base=M(age=.45, muscle=.8), bare='hands arms chest legs'),
 'layla-salameh': dict(role='reporter', like='office', h=1.68, base=F(age=.5), sand=0),
 'desiree-toussaint': dict(role='nurse', like='office', h=1.70, base=F(age=.45), bare='hands arms'),
 'nadine-desir': dict(role='roadcrew', like='night', h=1.70, base=F(age=.5, weight=.65), bare='hands arms', sand=0),
 'noa-ben-david': dict(role='marta', like='jogger', h=1.70, base=F(age=.45, muscle=.7), bare='hands arms'),
 'valeria-mamani': dict(role='chef', like='night', h=1.66, base=F(age=.5), sand=0),
 'brynjar-llewellyn': dict(role='velvet', like='bouncer', h=1.94, base=M(age=.55, weight=.75, muscle=.8), sand=0, metal=1),
 'derrick-tso': dict(role='sheriff', like='cop1', group='cop', town='venice', h=1.80, base=M(age=.66, weight=.6)),
 'theodora-vlahos': dict(role='swat', like='cop2', group='swat', h=1.80, base=F(age=.5, muscle=.7)),
}
