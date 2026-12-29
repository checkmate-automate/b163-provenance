# Launch timing of the April 1998 binary sessions (Anthropic's recovered halved-clock initialisations x2).
# Under a point-counting cost model rising with field size the four sessions cannot have run sequentially,
# so they overlapped in time. The irregular intervals say nothing about whether a person or a script launched them.
import datetime,sys
S=[('B-233',892826658,155),('B-283',892826864,32),('B-409',892827018,60),('B-571',892827128,73)]
gaps=[S[i+1][1]-S[i][1] for i in range(3)]
per=[g/S[i][2] for i,g in enumerate(gaps)]            # seconds per candidate if each session ran to completion before the next launch
print('curve   launch UTC  gap-to-next  accepted-candidate  s/candidate-if-sequential')
for i,(n,t,c) in enumerate(S):
    print('%-6s  %s   %6s       #%-4d          %s'%(n,datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime('%H:%M:%S'),gaps[i] if i<3 else '-',c,('%.2f'%per[i]) if i<3 else '-'))
cost=lambda m:(m/233)**4
print('relative point-counting cost (m^4, 233=1):',' '.join('%d:%.1f'%(m,cost(m)) for m in (163,233,283,409,571)))
# Assertions behind the conclusion
assert gaps==[206,154,110], gaps
assert per[2]<per[1], 'sequential model would need 409-bit candidates cheaper than 283-bit ones'   # 1.83 < 4.81
assert per[2]/per[0] < cost(409)/cost(233), 'sequential model gives 409/233 cost ratio %.2f, model needs >= %.1f'%(per[2]/per[0],cost(409)/cost(233))
# No later launch timestamp exists, so nothing can be said about the time available to the B-571 session.
print('ASSERTIONS HOLD: sequential execution excluded under the m^4 model; sessions overlapped')
