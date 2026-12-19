import sys; sys.argv=['x']
exec(open('selfie.py').read().split('# ---- check renders')[0].replace("json.dump(J","0 and json.dump(J"))
for n in ('upper_arm.R','forearm.R','hand.R','thumb.R','upper_arm.L','hand.L','head','spine'):
    i=B[n]; _,Ws=pose('thumb',1.0); print(n, PAR[i], [round(v,2) for v in head(W0[i])], [round(v,2) for v in head(Ws[i])])
print(desc(B['upper_arm.R']))
