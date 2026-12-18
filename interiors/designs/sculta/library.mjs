// Furniture library modelled in Sculta. Each piece: origin at floor centre, front facing -Y, metres, Z up.
// Material names are slots that the Blender designer re-skins per scheme.
import {loadSculta} from 'sculta-3d'
import {writeFileSync,mkdirSync} from 'node:fs'
import {dirname,join} from 'node:path'
import {fileURLToPath} from 'node:url'
const out=join(dirname(fileURLToPath(import.meta.url)),'..','furniture')
mkdirSync(out,{recursive:true})

const M={
 wood:'mat("Wood",color=(0.62,0.46,0.3),roughness=0.55)',
 fabric:'mat("Fabric",color=(0.86,0.82,0.76),roughness=0.95)',
 accent:'mat("Accent",color=(0.42,0.5,0.38),roughness=0.9)',
 leather:'mat("Leather",color=(0.48,0.27,0.15),roughness=0.6)',
 metal:'mat("Metal",color=(0.08,0.08,0.09),metallic=0.8,roughness=0.4)',
 brass:'mat("Brass",color=(0.78,0.6,0.32),metallic=1,roughness=0.3)',
 stone:'mat("Stone",color=(0.85,0.8,0.72),roughness=0.4)',
 ceramic:'mat("Ceramic",color=(0.9,0.88,0.84),roughness=0.35)',
 terracotta:'mat("Terracotta",color=(0.66,0.36,0.24),roughness=0.85)',
 shade:'mat("Shade",color=(0.98,0.94,0.86),roughness=0.9,emissive=(1,0.82,0.6))',
 glow:'mat("Glow",color=(1,0.85,0.65),emissive=(1,0.8,0.55))',
 screen:'mat("Screen",color=(0.05,0.07,0.09),roughness=0.2)',
 white:'mat("White",color=(0.92,0.91,0.88),roughness=0.4)',
 soil:'mat("Soil",color=(0.12,0.09,0.07),roughness=1)',
}
const P={
task_chair:`
base = radial(box(0.32,0.045,0.035,at=(0.16,0,0.07)),5) | ${M.metal}
casters = sphere(0.028,segs=12,at=[(0.3*cos(a*1.2566),0.3*sin(a*1.2566),0.03) for a in range(5)]) | ${M.metal}
column = cyl(0.026,0.36,segs=16,z0=0.07) | ${M.metal}
seat = box(0.5,0.48,0.09,z0=0.43) | bevel(all,0.035,segs=3) | ${M.fabric}
back = box(0.46,0.06,0.48,at=(0,0.24,0.8)) | bevel(all,0.027,segs=3) | ${M.fabric}
spine = box(0.05,0.03,0.36,at=(0,0.27,0.56)) | ${M.metal}
arms = box(0.04,0.26,0.025,at=[(-0.25,-0.02,0.68),(0.25,-0.02,0.68)]) | bevel(all,0.01) | ${M.metal}
armposts = box(0.025,0.025,0.2,at=[(-0.25,0.05,0.58),(0.25,0.05,0.58)]) | ${M.metal}`,
meeting_chair:`
legs = cyl(0.016,0.44,segs=10,z0=0,at=[(-0.2,-0.19,0),(0.2,-0.19,0),(-0.2,0.19,0),(0.2,0.19,0)]) | ${M.wood}
seat = box(0.5,0.47,0.08,z0=0.43) | bevel(all,0.03,segs=3) | ${M.fabric}
backrest = box(0.48,0.06,0.32,at=(0,0.22,0.74)) | bevel(all,0.027,segs=3) | ${M.fabric}
posts = box(0.025,0.025,0.3,at=[(-0.2,0.2,0.6),(0.2,0.2,0.6)]) | ${M.wood}`,
lounge_chair:`
base = box(0.8,0.78,0.26,z0=0.08) | bevel(all,0.06,segs=3) | ${M.fabric}
cushion = box(0.6,0.62,0.14,at=(0,-0.04,0.4)) | bevel(all,0.06,segs=4) | ${M.fabric}
back = box(0.8,0.2,0.46,at=(0,0.3,0.55)) | bevel(all,0.09,segs=4) | ${M.fabric}
arms = box(0.16,0.7,0.32,at=[(-0.33,0.02,0.48),(0.33,0.02,0.48)]) | bevel(all,0.07,segs=4) | ${M.fabric}
feet = cyl(0.03,0.08,segs=12,z0=0,at=[(-0.34,-0.32,0),(0.34,-0.32,0),(-0.34,0.32,0),(0.34,0.32,0)]) | ${M.wood}`,
sofa:`
plinth = box(2.2,0.92,0.22,z0=0.1) | bevel(all,0.04,segs=3) | ${M.fabric}
seats = box(0.66,0.66,0.16,at=[(-0.68,-0.08,0.4),(0,-0.08,0.4),(0.68,-0.08,0.4)]) | bevel(all,0.06,segs=4) | ${M.fabric}
backs = box(0.68,0.22,0.42,at=[(-0.68,0.3,0.62),(0,0.3,0.62),(0.68,0.3,0.62)]) | bevel(all,0.08,segs=4) | ${M.fabric}
backframe = box(2.2,0.14,0.42,at=(0,0.39,0.5)) | bevel(all,0.04,segs=3) | ${M.fabric}
arms = box(0.2,0.92,0.42,at=[(-1.0,0,0.5),(1.0,0,0.5)]) | bevel(all,0.07,segs=4) | ${M.fabric}
pillows = box(0.42,0.14,0.4,at=[(-0.78,0.16,0.68),(0.8,0.16,0.68)]) | bevel(all,0.07,segs=4) | rot(-12,0,0) | ${M.accent}
feet = box(0.06,0.06,0.1,z0=0,at=[(-1.02,-0.38,0),(1.02,-0.38,0),(-1.02,0.38,0),(1.02,0.38,0)]) | ${M.wood}`,
coffee_table:`
top = cyl(0.5,0.05,segs=64,z0=0.36) | bevel(top_rim,0.015,segs=2) | ${M.stone}
foot = cyl(0.22,0.36,segs=48,z0=0) | bevel(top_rim,0.02) | ${M.wood}`,
side_table:`
top = cyl(0.24,0.035,segs=48,z0=0.52) | ${M.stone}
leg = cyl(0.025,0.52,segs=16,z0=0) | ${M.brass}
foot = cyl(0.17,0.02,segs=48,z0=0) | ${M.brass}`,
desk:`
top = box(1.4,0.7,0.035,z0=0.715) | bevel(all,0.008,segs=2) | ${M.wood}
frame = box(0.05,0.62,0.05,at=[(-0.64,0,0.025),(0.64,0,0.025)]) | ${M.metal}
legs = box(0.05,0.05,0.67,z0=0.03,at=[(-0.64,-0.28,0),(-0.64,0.28,0),(0.64,-0.28,0),(0.64,0.28,0)]) | ${M.metal}
rail = box(1.24,0.025,0.07,at=(0,0.3,0.66)) | ${M.metal}
screen = box(1.36,0.025,0.34,at=(0,0.345,0.92)) | bevel(all,0.01) | ${M.accent}`,
exec_desk:`
top = box(1.9,0.85,0.045,z0=0.72) | bevel(all,0.012,segs=2) | ${M.wood}
pedestal = box(0.46,0.75,0.69,at=(0.68,0.02,0.345)) | bevel(vertical,0.01) | ${M.wood}
drawers = box(0.42,0.01,0.2,at=[(0.68,-0.36,0.55),(0.68,-0.36,0.31)]) | ${M.metal}
legs = box(0.05,0.75,0.72,at=(-0.86,0.02,0.36)) | ${M.metal}
modesty = box(1.3,0.03,0.4,at=(-0.15,0.36,0.5)) | ${M.wood}`,
meeting_table:`
top = box(2.6,1.1,0.05,z0=0.72) | bevel(vertical,0.45,segs=8) | bevel(top_rim,0.01) | ${M.wood}
pedestals = box(0.12,0.7,0.7,z0=0.02,at=[(-0.8,0,0),(0.8,0,0)]) | bevel(vertical,0.04,segs=3) | ${M.wood}
feet = box(0.16,0.86,0.04,z0=0,at=[(-0.8,0,0),(0.8,0,0)]) | bevel(all,0.01) | ${M.metal}`,
round_table:`
top = cyl(0.6,0.045,segs=64,z0=0.72) | bevel(top_rim,0.01) | ${M.wood}
stem = cyl(0.06,0.7,segs=24,z0=0.02) | ${M.metal}
foot = cyl(0.3,0.03,segs=48,z0=0) | bevel(top_rim,0.01) | ${M.metal}`,
communal_table:`
top = box(3.6,1.0,0.05,z0=0.72) | bevel(all,0.01,segs=2) | ${M.wood}
trestles = box(0.06,0.86,0.06,at=[(-1.5,0,0.69),(1.5,0,0.69),(-1.5,0,0.03),(1.5,0,0.03)]) | ${M.metal}
uprights = box(0.06,0.06,0.66,z0=0.03,at=[(-1.5,-0.38,0),(-1.5,0.38,0),(1.5,-0.38,0),(1.5,0.38,0)]) | ${M.metal}
spine = box(3.0,0.05,0.05,at=(0,0,0.62)) | ${M.metal}`,
bench:`
seat = box(1.6,0.38,0.06,z0=0.42) | bevel(all,0.012,segs=2) | ${M.wood}
legs = box(0.05,0.34,0.42,z0=0,at=[(-0.7,0,0),(0.7,0,0)]) | ${M.metal}`,
stool:`
seat = cyl(0.19,0.05,segs=40,z0=0.6) | bevel(top_rim,0.02,segs=2) | ${M.wood}
legs = cyl(0.014,0.6,segs=10,z0=0,at=[(0.15*cos(a*2.094),0.15*sin(a*2.094),0) for a in range(3)]) | ${M.metal}
ring = torus(0.15,0.008,segs=40,rings=8,at=(0,0,0.24)) | ${M.metal}`,
pouf:`
body = cyl(0.3,0.4,segs=48,z0=0.01) | bevel(top_rim,0.08,segs=4) | bevel(bottom_rim,0.06,segs=3) | ${M.accent}`,
bookcase:`
sides = box(0.03,0.36,2.0,z0=0,at=[(-0.6,0,0),(0.6,0,0)]) | ${M.wood}
shelves = box(1.17,0.34,0.025,at=[(0,0,0.05+i*0.39) for i in range(6)]) | ${M.wood}
back = box(1.2,0.015,2.0,at=(0,0.17,1.0)) | ${M.wood}`,
credenza:`
body = box(1.8,0.46,0.6,z0=0.12) | bevel(all,0.012,segs=2) | ${M.wood}
flutes = cyl(0.018,0.56,segs=10,z0=0.14,at=[(-0.86+i*0.048,-0.228,0) for i in range(36)]) | ${M.wood}
legs = box(0.035,0.035,0.12,z0=0,at=[(-0.85,-0.18,0),(0.85,-0.18,0),(-0.85,0.18,0),(0.85,0.18,0)]) | ${M.metal}`,
reception_desk:`
body = box(2.4,0.75,1.05,z0=0.02) | bevel(vertical,0.32,segs=8) | ${M.stone}
flutes = cyl(0.03,0.96,segs=12,z0=0.05,at=[(-1.0+i*0.065,-0.37,0) for i in range(31)]) | ${M.wood}
top = box(2.5,0.8,0.04,z0=1.07) | bevel(vertical,0.34,segs=8) | ${M.stone}
work = box(2.1,0.5,0.03,at=(0,0.16,0.74)) | ${M.wood}
plinth = box(2.3,0.65,0.04,z0=0) | ${M.metal}`,
floor_lamp:`
foot = cyl(0.16,0.025,segs=40,z0=0) | ${M.brass}
pole = cyl(0.012,1.45,segs=12,z0=0.02) | ${M.brass}
shade = cone(0.24,0.2,0.3,segs=48,z0=1.38) | shell(0.006) | ${M.shade}
bulb = sphere(0.05,segs=16,at=(0,0,1.48)) | ${M.glow}`,
arc_lamp:`
base = box(0.3,0.3,0.12,z0=0) | bevel(all,0.02,segs=2) | ${M.stone}
arc = arc_tube(center=(0.75,0,0.12),rx=0.75,rz=1.85,start=180,end=55,r=0.014) | ${M.metal}
shade = revolve([(0.01,0.2),(0.08,0.19),(0.16,0.12),(0.2,0),(0.19,0),(0.15,0.11),(0.075,0.18),(0.01,0.19)],segs=48) | move(1.13,0,1.42) | ${M.metal}
bulb = sphere(0.06,segs=16,at=(1.13,0,1.6)) | ${M.glow}`,
table_lamp:`
foot = revolve([(0,0),(0.08,0),(0.09,0.02),(0.05,0.12),(0.03,0.32),(0,0.32)],segs=40) | ${M.ceramic}
shade = revolve([(0.03,0.3),(0.17,0.32),(0.2,0.42),(0,0.46)],segs=48) | ${M.shade}`,
pendant_dome:`
cord = cyl(0.004,0.9,segs=6,z0=0.3) | ${M.metal}
dome = revolve([(0.02,0.3),(0.06,0.3),(0.17,0.2),(0.24,0.05),(0.25,0),(0.235,0),(0.225,0.045),(0.16,0.18),(0.05,0.285),(0.02,0.285)],segs=48) | ${M.brass}
bulb = sphere(0.05,segs=16,at=(0,0,0.08)) | ${M.glow}`,
pendant_globe:`
cord = cyl(0.004,0.9,segs=6,z0=0.38) | ${M.metal}
globe = sphere(0.2,segs=40,rings=20,at=(0,0,0.2)) | ${M.shade}
cap = cyl(0.04,0.04,segs=20,z0=0.38) | ${M.brass}`,
pendant_linear:`
cords = cyl(0.003,0.7,segs=6,z0=0.06,at=[(-0.6,0,0),(0.6,0,0)]) | ${M.metal}
body = box(1.6,0.07,0.06,z0=0) | bevel(all,0.012,segs=2) | ${M.metal}
diffuser = box(1.55,0.05,0.008,z0=-0.004) | ${M.glow}`,
monitor:`
stand = box(0.2,0.16,0.012,z0=0) | bevel(all,0.004) | ${M.metal}
neck = box(0.04,0.02,0.24,at=(0,0.05,0.13)) | ${M.metal}
panel = box(0.6,0.02,0.36,at=(0,0.03,0.38)) | bevel(all,0.004) | ${M.metal}
display = box(0.58,0.004,0.33,at=(0,0.019,0.385)) | ${M.screen}`,
laptop:`
base = box(0.32,0.22,0.014,z0=0) | bevel(all,0.004) | ${M.white}
lid = box(0.32,0.012,0.22,at=(0,0.13,0.11)) | rot(-12,0,0) | bevel(all,0.004) | ${M.white}
display = box(0.3,0.002,0.19,at=(0,0.122,0.112)) | rot(-12,0,0) | ${M.screen}`,
pot_large:`
pot = revolve([(0,0),(0.17,0),(0.2,0.04),(0.23,0.42),(0.215,0.42),(0.19,0.06),(0,0.06)],segs=48) | ${M.terracotta}
soil = cyl(0.21,0.02,segs=32,z0=0.37) | ${M.soil}`,
pot_ribbed:`
pot = cyl(0.19,0.48,segs=24,z0=0) | ${M.ceramic}
ribs = cyl(0.016,0.46,segs=8,z0=0.01,at=[(0.19*cos(a*0.2618),0.19*sin(a*0.2618),0) for a in range(24)]) | ${M.ceramic}
soil = cyl(0.18,0.02,segs=24,z0=0.45) | ${M.soil}`,
pot_small:`
pot = revolve([(0,0),(0.07,0),(0.09,0.14),(0.085,0.14),(0.065,0.012),(0,0.012)],segs=32) | ${M.ceramic}
soil = cyl(0.083,0.01,segs=24,z0=0.12) | ${M.soil}`,
vase:`
body = revolve([(0,0),(0.06,0),(0.1,0.08),(0.09,0.2),(0.04,0.28),(0.045,0.32),(0.04,0.32),(0.035,0.29),(0.085,0.2),(0.095,0.08),(0.055,0.006),(0,0.006)],segs=40) | ${M.ceramic}`,
bowl:`
body = revolve([(0,0),(0.06,0),(0.15,0.07),(0.145,0.072),(0.058,0.008),(0,0.008)],segs=40) | ${M.terracotta}`,
sculpture:`
plinth = box(0.12,0.12,0.04,z0=0) | ${M.stone}
form = torus(0.09,0.03,segs=40,rings=16) | rot(90,0,0) | move(0,0,0.16) | ${M.brass}`,
wc:`
bowl = revolve([(0,0),(0.16,0),(0.2,0.2),(0.19,0.4),(0,0.4)],segs=40) | scale(1,1.3,1) | move(0,-0.05,0) | ${M.white}
seat = cyl(0.19,0.02,segs=40,z0=0.4) | scale(1,1.25,1) | move(0,-0.05,0) | ${M.white}
cistern = box(0.38,0.18,0.42,at=(0,0.2,0.62)) | bevel(all,0.03,segs=3) | ${M.white}`,
vanity:`
counter = box(0.9,0.48,0.04,z0=0.82) | ${M.stone}
cabinet = box(0.86,0.46,0.4,z0=0.42) | bevel(all,0.01) | ${M.wood}
basin = revolve([(0,0),(0.16,0),(0.19,0.1),(0.18,0.1),(0.15,0.01),(0,0.01)],segs=40) | scale(1.25,1,1) | move(0,-0.02,0.86) | ${M.ceramic}
tap = tube([(0,0.17,0.86),(0,0.17,1.02),(0,0.08,1.02)],r=0.012) | ${M.brass}
mirror = cyl(0.33,0.02,segs=64,axis=y,at=(0,0.235,1.55)) | ${M.brass}`,
coffee_machine:`
body = box(0.3,0.36,0.4,z0=0) | bevel(all,0.02,segs=2) | ${M.metal}
front = box(0.26,0.01,0.18,at=(0,-0.18,0.28)) | ${M.brass}
cup = cyl(0.035,0.07,segs=20,z0=0.04,at=(0,-0.12,0)) | ${M.ceramic}`,
}
const engine=await loadSculta()
for(const [name,code] of Object.entries(P)){
 const s=engine.createSession()
 let obs
 try{obs=s.eval(code.trim(),{strict:false})}catch(e){console.error(name,String(e.message).slice(0,200));process.exitCode=1;s.free();continue}
 if(!obs.ok&&!obs.parts){console.error(name,obs.error);process.exitCode=1;s.free();continue}
 const bad=(obs.warnings||[]).filter(w=>!/invalid solid|overlapping/.test(w))
 if(obs.error){console.error(name,obs.error);process.exitCode=1}
 writeFileSync(join(out,name+'.glb'),s.exportSceneBytes('glb'))
 if(process.argv.includes('--preview'))writeFileSync(join(out,name+'.png'),s.exportViewPngBytes({scene:true,size:320,view:'iso',labels:false}))
 const tris=Object.values(obs.parts||{}).reduce((n,p)=>n+p.tris,0)
 console.log(name.padEnd(16),String(tris).padStart(6),'tris',bad.length?bad.join(' | ').slice(0,160):'')
 s.free()
}
