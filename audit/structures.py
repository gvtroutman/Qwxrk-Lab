from measure import *
controls={}
for family in range(3):
 for count in (3,5,7):
  for twist in (0,.9):
   params=[8,family,count,.145,.62,.42,twist,0,.055]
   mesh=g.surface(params,84)
   if mesh and g.manifold(*mesh) is not None:
    controls[f'{g.FAMILIES[family]} n{count} twist{twist}']=features(mesh)
(D/'structures.json').write_text(json.dumps(controls))
print(len(controls))
