"""Draw the optional Table 4 comparison. Python >=3.9 creates an editable SVG, Inkscape 1.4 exports print files.
The drawing is schematic. Bar widths and labels use unrounded output from the paired runs.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import subprocess, shutil, csv, math
here = Path(__file__).resolve().parent
out = here.parent / "figures"
out.mkdir(exist_ok=True)

def read(name):
    with (here/(name+'.csv')).open(encoding='utf-8',newline='') as f:
        return [r for r in csv.DictReader(f) if (r['scenario'],r['window'])==('main','full')]
means={(r['policy'],r['outcome']):float(r['mean']) for r in read('estimates')}
values=[(means[p,'other_topic_pct'],means[p,'probe_pct']) for p in ('exclude','matched')]
diff=next(r for r in read('differences') if (r['policy'],r['reference'],r['outcome'])==('matched','exclude','probe_pct'))
gap=float(diff['mean'])
assert values[0][0]==values[1][0] and math.isclose(values[1][1]-values[0][1],gap)
assert all(0<=v<=30 for row in values for v in row)
W,H=1120,775
# Palette. Only outlines, text and white paper use neutral colors.
leaf,mist,sun,cream,rose,sky,peach,ice,silver,slate,sand,gold,blush,pink,lake=(
    '#'+v for v in ('C7E4B3','E2F1D9','FDE694','FFF1C9','FBDCE0','99CCFF','F8CDAC',
    'E4F6FC','C4D4DD','899FA5','FFE8BE','F8DF91','FDF0F3','ECC6D6','A8CFE8'))
ink='#182B36';paper='#FFFFFF';none='none'
svg=[]
add=svg.append
add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="130mm" height="{H*130/W:.5f}mm"
  viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc" stroke-linecap="round" stroke-linejoin="round">
<title id="title">Two corrections can yield the same feed and different recommendations elsewhere</title>
<desc id="desc">A viewer wants to keep watching a friend's running videos without treating her views as evidence of an interest in running. In paired simulations, {values[0][0]:.2f}% of feed positions went to unfamiliar authors on the topic under either correction. Mean selection probabilities for a second decision were {values[0][1]:.2f}% under shared exclusion and {values[1][1]:.2f}% under local adjustment. The digest is illustrative.</desc>''')
def group(name,x=0,y=0,k=1):
    add(f'<g id="{name}" transform="translate({x} {y}) scale({k})">')
def end():add('</g>')
def paint(f=none,s=ink,w=2.5):
    return f'fill="{f}" stroke="{s}" stroke-width="{w}"'
def box(x,y,w,h,r=0,f=none,s=ink,b=2.5):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {paint(f,s,b)}/>')
def path(d,f=none,s=ink,b=2.5):
    add(f'<path d="{d}" {paint(f,s,b)}/>')
def line(x,y,xx,yy,s=ink,b=2):
    path(f'M{x} {y} L{xx} {yy}',none,s,b)
def circle(x,y,r,f=none,s=ink,b=2):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" {paint(f,s,b)}/>')
def text(x,y,t,sz=26,bold=False,anchor='middle',serif=False,fill=ink,italic=False):
    font=('Liberation Serif, Times New Roman, serif' if serif else 'Liberation Sans, Arial, sans-serif')
    add(f'<text x="{x}" y="{y}" font-size="{sz}" font-family="{font}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="{fill}" font-style="{"italic" if italic else "normal"}">{escape(t)}</text>')
box(0,0,W,H,0,paper,none)
# Video still. The runner and the viewer represent distinct people.
group("training-video",8,14)
add('<defs><clipPath id="screen"><rect width="294" height="201" rx="17"/></clipPath></defs>')
add('<g clip-path="url(#screen)">')
box(0,0,294,201,0,ice,none)
circle(227,47,30,sun,none)
path('M-6 85 Q29 65 56 81 Q84 46 127 68 C157 92 187 75 206 85 Q261 50 304 68 V157 H-6Z',lake,none)
path('M-3 116 Q35 89 76 95 C114 99 155 115 190 99 Q250 72 302 93 V156 H-5Z',mist,none)
path('M-5 130 Q38 110 77 122 Q144 104 192 124 Q235 99 306 104 V167 H-6Z',leaf,none)
path('M27 45 h63 M35 45 Q34 34 47 34 Q54 12 74 35 Q85 34 84 45Z',paper,none)
path('M252 33 h48 M257 33 Q259 25 268 26 Q275 11 287 25 Q298 23 298 33Z',paper,none)
# Trees and details along the path
for x,y,r,fc in [(24,100,21,leaf),(61,112,14,mist),(275,85,24,leaf),(245,105,13,mist)]:
    path(f'M{x-r} {y} C{x-r} {y-2*r} {x+r} {y-2*r} {x+r} {y} A{r} {r} 0 0 1 {x-r} {y}Z',fc,ink,2)
    path(f'M{x} {y+38} v-46 m0 20 l{.5*r} {-r*.55} m{-r*.5} {r*.12} l{-r*.45} {-r*.45}',none,ink,2)
path('M-8 148 Q93 127 301 138 V200 H-8 Z',sand,ink,2)
path('M-5 166 Q121 141 300 148 M-6 185 Q120 155 300 161',none,paper,3.3)
path('M95 159 Q151 154 212 158 Q159 164 95 159',gold,none)
path('M72 93 h24 M80 102 h12 M61 81 h29',none,ink,2)
# Running form: one leg trailing, opposite knee raised.
group('runner',7,-1)
path('M147 86 L134 105 L124 123 Q121 129 115 128 L82 116 L85 107 L113 112 L126 86Z',peach,ink,2.5)
path('M89 107 L85 120 L75 115 L78 104Z',paper)
path('M80 105 L78 116 L70 116 L64 127 Q59 132 56 128 L65 101 Q70 100 80 105Z',sky)
path('M60 128 L68 104',none,ink,1.7)
path('M150 83 L180 98 Q185 100 186 105 L196 140 L187 143 L171 111 L139 103Z',peach,ink,2.5)
path('M181 133 L194 130 L198 140 L187 144Z',paper)
path('M186 143 L198 138 L204 143 L217 144 Q222 145 221 150 L189 153 Z',sky)
path('M190 149 L217 147',none,ink,1.7)
path('M128 73 Q123 81 120 94 L113 103 L134 112 L144 97 L161 108 L171 91 L148 76 Z',ink,ink,2)
path('M143 85 L162 96',none,ice,2)
# Far arm, hair, neck and head
path('M150 53 L172 68 L187 54 Q192 46 195 53 L200 57 Q202 61 195 64 L178 82 Q174 86 169 82 L143 66Z',peach)
path('M152 27 Q143 10 128 21 Q119 32 107 25 Q109 42 126 39 Q139 36 142 30 L151 35Z',ink,ink,2)
path('M147 45 L152 33 Q150 12 169 16 Q180 18 178 29 L181 35 L177 36 Q178 46 166 44 L163 53Z',peach)
path('M151 37 Q140 27 150 17 Q164 5 178 18 L180 23 Q175 28 165 25 L160 32 Q154 29 157 36Z',ink,ink,2)
circle(173,30,1.5,ink,none)
line(145,22,142,29,pink,3.8)
path('M147 42 L163 48 L157 59 Q162 67 151 72 L146 83 Q132 82 121 75 L138 50Z',pink)
path('M147 52 Q144 48 139 51 L111 59 Q106 61 106 65 L110 86 Q111 92 116 89 L120 87 L118 70 L142 65 Q149 62 147 52Z',peach)
path('M111 78 L118 77',none,ink,3)
end()
box(-3,174,300,32,0,ink,none)
path('M17 180 L17 195 L30 187.5 Z',paper,none)
line(45,188,246,188,slate,3.7);line(45,188,168,188,sun,3.7)
circle(168,188,5.4,sun,none)
path("M262 186 v-5 h6 M282 186 v-5 h-6 M262 190 v5 h6 M282 190 v5 h-6",none,paper,2)
end()
box(0,0,294,201,17,none,ink,3)
end()
# A hypothetical request, with the tail pointing toward the viewer.
group("request",326,21)
path('M30 0 H500 Q531 0 531 31 V65 L548 90 L531 101 V156 Q531 187 500 187 H30 Q0 187 0 156 V31 Q0 0 30 0Z',cream,ink,2.6)
text(266,57,'Keep showing me my friend’s',35,False,serif=True)
text(266,105,'videos. Please don’t count my',35,False,serif=True)
text(266,153,'views as interest in running.',35,False,serif=True)
end()
# Viewer, looking from right to left at a handset.
group('viewer',891,1)
circle(118,118,99,ice,none)
path('M109 210 C64 170 100 132 84 87 C76 46 120 12 158 34 Q177 20 194 38 Q212 53 202 92 Q193 124 211 157 L216 195 L160 210Z',ink,ink,3)
path('M169 43 Q193 49 187 84 Q177 127 197 154 M189 42 Q207 52 195 94',none,slate,2)
path('M154 31 Q166 38 166 49',none,peach,6)
path('M82 87 Q78 41 122 42 Q154 39 158 78 L137 108 L141 139 L118 169 L89 144 L102 132 L102 119 Q87 119 86 108 L84 100 L75 98 Q72 97 74 93Z',peach,ink,3)
path('M103 119 Q115 117 121 111 Q115 124 103 128Z',sand,none)
path('M78 75 Q66 44 97 30 Q142 6 166 49 Q179 87 143 109 L133 92 Q113 83 112 58 Q95 73 78 75',ink,ink,3)
path('M131 89 Q138 77 144 86 Q149 98 134 102',peach,ink,2.8)
circle(137,101,4.4,sun,ink,2)
path('M88 106 Q95 109 100 104 M87 74 Q93 71 99 75',none,ink,2.4)
circle(92,88,2.5,ink,none)
path('M80 83 Q91 77 106 83 Q106 99 93 99 Q82 100 80 83 Z M107 85 L131 87 M79 86 L73 86',none,ink,2.8)
path('M86 54 Q98 40 119 39',none,slate,2)
# Shirt, sleeve and wrist
path('M81 217 L80 174 Q79 148 100 137 L113 155 Q130 147 138 125 L164 135 Q197 144 202 176 L210 217 Z',sky,ink,3)
path('M94 143 Q100 164 114 166 Q136 157 146 129',none,ink,2.4)
path('M21 131 L41 126 Q47 125 48 130 L68 184 L41 190 L18 138 Q16 133 21 131Z',ink,ink,2)
path('M23 135 L42 131 L59 177 L42 182Z',lake,none)
circle(31,139,3.5,ink,none)
path('M76 199 L48 184 Q43 180 41 176 L35 159 Q34 151 43 154 L56 161 L50 150 Q50 144 56 147 L70 157 L76 174 L94 184Z',peach,ink,2.9)
path('M38 163 L50 169 M42 173 L53 178',none,ink,2)
path('M130 175 L113 191 L80 176 L64 204 L88 217 L148 217 Q170 211 177 176',sky,ink,3)
path('M88 181 L72 207 M147 155 Q171 146 178 169',none,ink,2.3)
path('M12 118 L2 107 M26 111 L25 99 M51 111 L58 100',none,ink,3)
end()
# Comparison. Every bar starts at zero and uses the same linear scale.
group('comparison')
line(9,264,239,264,slate,2)
line(W-239,264,W-9,264,slate,2)
text(560,274,'Running videos from unfamiliar coaches',31,True)
def slider():
    group('sliders',11,306)
    box(0,0,54,50,10,cream,ink,2.7)
    for x,y in ((17,13),(35,25),(23,37)):
        line(9,y,45,y,ink,2.3);circle(x,y,4.5,paper,ink,2.4)
    end()
def feed():
    group('feed',380,303)
    box(0,0,48,61,6,ice,ink,2.7)
    box(6,7,36,22,2,lake,ink,2.1)
    path('M19 12 L19 24 L30 18Z',paper,ink,1.6)
    line(7,36,40,36,ink,2.2);line(7,43,30,43,ink,2.2)
    box(6,49,36,6,1.5,sun,ink,1.7)
    end()
def envelope():
    group('digest',762,305)
    path('M0 20 L31 0 L62 20 V56 H0Z',gold,ink,2.6)
    box(8,4,46,44,2,paper,ink,2.3)
    for i in range(3):line(16,14+i*7,(46,46,32)[i],14+i*7,ink,2.1)
    path('M0 20 L31 40 L62 20 V56 H0Z',cream,ink,2.8)
    path('M1 55 L25 36 M61 55 L37 36',none,ink,2)
    end()
slider();feed();envelope()
text(83,327,'Simulation',31,True,'start')
text(83,360,'Correction applied',26,False,'start')
text(444,327,'Main feed',31,True,'start')
text(444,360,'Share of positions',26,False,'start')
text(840,327,'Weekly digest',31,True,'start')
text(840,360,'Selection probability',26,False,'start')
line(8,385,1112,385,ink,2.6)
line(8,512,1112,512,silver,1.8)
# Row labels
for i,(fill,edge,name,one,two) in enumerate(((mist,leaf,'Shared exclusion','Remove these views','from the topic score.'),(blush,pink,'Local adjustment','Keep the score intact.','Adjust only the feed.'))):
    y=397+125*i
    box(8,y,311,107,5,fill,none)
    box(8,y,9,107,1,edge,none)
    text(31,y+32,name,29,True,'start')
    text(31,y+65,one,25.5,False,'start')
    text(31,y+95,two,25.5,False,'start')
for j,start in enumerate((355,753)):
    group(('feed-share','digest-probability')[j],start,0)
    scale=11.0
    for i in range(4):
        x=i*10*scale
        line(x,400,x,629,silver if i else ink,1.7 if i else 2.6)
        text(x,666,str(i*10)+'%',25)
    for row,fc in enumerate((leaf,pink)):
        y=450+125*row;v=values[row][j];width=v*scale
        box(0,y-29,width,58,0,fc,ink,2.5)
        text(width/2,y+10,f'{v:.2f}%',28,True)
    end()
line(8,688,1112,688,ink,2.4)
text(14,726,'Difference',29,True,'start')
text(14,757,'Local minus shared',25,False,'start')
box(328,701,391,63,9,ice,none)
box(734,701,378,63,9,cream,none)
text(523,742,f'{values[1][0]-values[0][0]:.2f} percentage points',27,True)
text(923,742,f'+{gap:.2f} percentage points',27,True)
end()
add('</svg>')
file=out/'Table4_comparison.svg'
file.write_text('\n'.join(svg)+'\n',encoding='utf-8')
print(file)
# Inkscape embeds font subsets in the PDF. The EPS contains paths.
if shutil.which("inkscape"):
    for ext,args in [('pdf',[]),('png',['--export-dpi=600']),('eps',['--export-text-to-path'])]:
        dst=file.with_suffix('.'+ext)
        subprocess.run(['inkscape',str(file),'--export-area-page',f'--export-filename={dst}']+args,check=True)
else:
    print("Inkscape unavailable. Only the SVG was saved.")
