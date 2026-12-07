from replay import replay, replay_odd, ycells
ke = open('kill.e').read().strip()
ok1 = replay(ke + '0', 'kill round 125 collapse (even check)')
ok1b = replay_odd(ke + '1', 'kill round 125 collapse, other letter')
ok1c = replay_odd(ke[:193] + '1', 'kill j=193 legality collapse, the legal letter')
fd = [l.split() for l in open('fib.digits')]
j = max(int(p[0]) for p in fd if p[2] == '1')
ok2 = replay_odd(open('fib.e').read()[:j+1], 'fib late forced 1')
td = [l.split() for l in open('tm.digits')]
j = max(int(p[0]) for p in td if p[2] == '1')
ok3 = replay_odd(open('tm.e').read()[:j+1], 'tm late forced 1')
print('all replays confirm:', ok1 and ok1b and ok1c and ok2 and ok3)
