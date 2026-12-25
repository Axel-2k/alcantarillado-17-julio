# Barrio de la 17 de Julio a escala: calles © colaboradores de OpenStreetMap (ODbL), relieve SRTM; casas generadas.
import bpy,math,random,sys
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely import affinity
A=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
random.seed(17); K=.597; O=(512,592)
P=lambda l:[((x-O[0])*K,-(y-O[1])*K) for x,y in l]
AV=P([(67,674),(140,688),(195,684),(275,663),(375,632),(440,615),(512,592),(572,582),(605,588),(660,607),(720,626),(770,632),(850,632),(1040,626)])
def suave(l,n=3):
    for _ in range(n):
        q=[l[0]]
        for a,b in zip(l,l[1:]): q+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        l=q+[l[-1]]
    return l
R=[('av',LineString(suave(AV)),5.6),
 ('cisneN',LineString(suave(P([(512,592),(487,457),(463,380),(469,290)]))),3.6),
 ('cisneS',LineString(suave(P([(512,592),(530,680),(546,726),(564,776)]))),3.6),
 ('a',LineString(P([(577,588),(586,660)])),2.6),
 ('feb',LineString(suave(P([(80,545),(185,545),(262,534),(312,514),(368,486),(487,457),(540,451),(606,455)]))),3.4),
 ('roldN',LineString(P([(375,632),(312,514),(270,440)])),3.4),('roldS',LineString(P([(368,634),(400,750),(420,808)])),3.2),
 ('ago',LineString(P([(275,663),(243,540)])),3.2),
 ('ponce',LineString(suave(P([(200,793),(260,772),(400,750),(470,718),(538,703)]))),3.2),
 ('ram',LineString(P([(546,726),(598,712),(612,744)])),2.6),('igu',LineString(P([(907,630),(907,543)])),2.8)]
X0,X1,Y0,Y1=-152,92,-100,72
BL=box(X0,Y0,X1,Y1)
# relieve
lat=[.0246,.0238,.0231,.0223,.0213,.0200];lon=[-78.8945,-78.8925,-78.8905]
Z=[[1064,1053,1076],[1068,1066,1076],[1078,1078,1083],[1072,1069,1069],[1057,1010,1006],[1000,930,930]]
gy=[(a-.0230509)*110574 for a in lat];gx=[(b+78.8925188)*111320 for b in lon]
def cr(t): return t*t*(3-2*t)
def terreno(x,y):
    i=max(0,min(len(gy)-2,next((k for k in range(len(gy)-1) if y>=gy[k+1]),len(gy)-2)));v=min(1,max(0,(gy[i]-y)/(gy[i]-gy[i+1])))
    j=0 if x<gx[1] else 1;u=min(1,max(0,(x-gx[j])/(gx[j+1]-gx[j])))
    u=cr(u);v=v if i>2 else cr(v)
    return (Z[i][j]*(1-u)+Z[i][j+1]*u)*(1-v)+(Z[i+1][j]*(1-u)+Z[i+1][j+1]*u)*v-1078
av=R[0][1]
def alt(x,y):
    z=terreno(x,y);p=Point(x,y);d=av.distance(p)
    q=av.interpolate(av.project(p));za=terreno(q.x,q.y)
    t=min(1,max(0,(d-9)/26));return za*(1-cr(t))+z*cr(t)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def lin(h): return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
M={}
def mat(n,h,r=.8,met=0,ruido=0,esc=3,onda=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met
    if ruido:
        t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=esc;t.inputs['Detail'].default_value=6
        g=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(g.outputs['Object'],t.inputs['Vector'])
        mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';c=lin(h);mx.inputs[6].default_value=tuple(v*(1-ruido) for v in c[:3])+(1,);mx.inputs[7].default_value=tuple(min(1,v*(1+ruido*.6)) for v in c[:3])+(1,)
        nt.links.new(t.outputs['Fac'],mx.inputs[0]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    M[n]=[m,[],[]];return m
for n,h in dict(blanco='e9e6dd',crema='ddcfae',durazno='cf9a72',celeste='9fb8c4',rosa='c4767c',lima='86ad52',verdecl='a9bf98',gris='a3a19b',bloque='8d8a83',amarillo='d8c088').items(): mat('p_'+n,h,.85,0,.16,.35)
mat('p_ladrillo','9a4b36',.9,0,.25,1.2)
mat('zoc_vino','5a2428');mat('zoc_verde','1f5a3c');mat('zoc_cafe','4d3226')
mat('piedra','b3aca0',.9,0,.4,4);mat('zinc','b4b8b9',.38,.7,.25,.5);mat('zincv','8f8e8b',.55,.5,.3,.6);mat('oxido','7a5043',.75,.2,.4,.6);mat('oxido2','5f3c33',.8,.1,.4,.6);mat('techoclaro','d9dcdc',.5,.2,.15,.5)
mat('asfalto','55575a',.88,0,.16,.6);mat('acera','8e8b84',.9,0,.15,1.5);mat('bordillo','e4e2da',.8);mat('bordam','d6a81e',.7)
mat('pasto','4c6b2f',.95,0,.35,.12);mat('tierra','5e4431',.95,0,.3,.25);mat('patio','7b7a6b',.95,0,.25,.4)
mat('vidrio','1c262c',.12,.1);mat('cort_verde','2a5b41',.5,.3);mat('cort_gris','6f7476',.45,.5);mat('madera','6b4128',.7);mat('hierro','17181a',.6);mat('local','211c19',.8);mat('poste','a9a69e',.85);mat('cable','101010',.7)
for n,h in dict(f_am='e8b21c',f_ve='2f9b57',f_az='1f4fb0',let_rojo='b5262b',let_verde='2e7a45',let_azul='24499c',let_negro='1b1a1a',let_cr='e6dfcd').items(): mat(n,h,.6)
mat('hoja1','2f5a26',.8,0,.35,.6);mat('hoja2','44702f',.8,0,.35,.6);mat('hoja3','244a24',.85,0,.35,.6);mat('tronco','5a4634',.9)
def caras(m,vs,fs):
    v=M[m][1];b=len(v);v+=vs;M[m][2].extend([tuple(i+b for i in f) for f in fs])
class C: # caja local: origen, ejes u (frente) y n (hacia la calle)
    def __init__(s,o,u): s.o=o;s.u=u;s.n=(u[1],-u[0])
    def p(s,a,b,z): return (s.o[0]+s.u[0]*a+s.n[0]*b,s.o[1]+s.u[1]*a+s.n[1]*b,z)
    def caja(s,m,a0,a1,b0,b1,z0,z1):
        vs=[s.p(a,b,z) for z in(z0,z1) for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))]
        caras(m,vs,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def techo(s,m,a0,a1,b0,b1,z0,z1,g=.12): # agua inclinada del fondo (b0) al frente (b1), con ondas
        n=max(4,int((a1-a0)/.45));vs=[];fs=[]
        for i in range(n*2+1):
            a=a0+(a1-a0)*i/(n*2);h=.05 if i%2 else 0
            vs+=[s.p(a,b0,z0+h),s.p(a,b1,z1+h)]
        for i in range(n*2): fs.append((2*i,2*i+2,2*i+3,2*i+1))
        caras(m,vs,fs);s2=[s.p(a0,b0,z0-g),s.p(a1,b0,z0-g),s.p(a1,b1,z1-g),s.p(a0,b1,z1-g)];caras(m,s2,[(0,1,2,3)])
vias=unary_union([l.buffer(w) for _,l,w in R]);aceras=unary_union([l.buffer(w+(2.1 if n=='av' else 1.3),cap_style=2) for n,l,w in R])
ocupado=[aceras.buffer(.1)];casas=[]
PAR=['blanco']*7+['crema']*5+['gris']*2+['bloque']*3+['ladrillo']*2+['durazno','celeste','verdecl','amarillo']
def casa(c,fw,fd,pisos,zb,zf,esq=False,boncha=False,col=None,zoc=None,ter=None,techo=None,balc=None,let=None):
    p='p_'+('blanco' if boncha else col or random.choice(PAR));h=2.95;H=zf+h*pisos
    base=min(zb,zf)-1.5
    c.caja(p,0,fw,-fd,0,base,H)
    zo=zoc or random.choice(['zoc_vino','zoc_verde','zoc_cafe']);c.caja(zo,-.03,fw+.03,-fd*.995,.05,base,zf+.95)
    # planta baja: locales
    n=max(1,round(fw/3.1));w=fw/n
    for i in range(n):
        a=i*w+.35;b=(i+1)*w-.35;r=random.random()
        if boncha: c.caja('vidrio',a,b,0,.09,zf+.5,zf+2.4)
        elif r<.42: c.caja(random.choice(['cort_verde','cort_gris','cort_gris']),a,b,0,.09,zf+.05,zf+2.45)
        elif r<.72:
            c.caja('local',a,b,0,.07,zf+.05,zf+2.4);c.caja(random.choice(['madera','let_cr','bordam']),a+.2,b-.4,.07,.6,zf+.1,zf+.75)
        else: c.caja('madera',a,a+1,0,.09,zf+.05,zf+2.2);c.caja('vidrio',a+1.3,b,0,.09,zf+1,zf+2.2)
    if boncha:
        for i in range(n+1): a=min(fw-.5,i*w-.05 if i else 0);c.caja('piedra',a,a+.5,0,.14,zf,zf+2.6)
        c.caja('let_negro',fw*.36,fw*.8,.1,.34,zf+2.55,zf+3.75);c.caja('let_cr',fw*.41,fw*.63,.34,.37,zf+2.95,zf+3.4);c.caja('bordam',fw*.65,fw*.76,.34,.37,zf+2.85,zf+3.5)
    elif let: c.caja(let,.5,fw-.5,.08,.3,zf+2.5,zf+3.3)
    elif random.random()<.45: c.caja(random.choice(['let_rojo','let_verde','let_azul','let_negro','let_cr','let_cr']),.4,fw*random.uniform(.5,.95),.08,.28,zf+2.5,zf+3.15)
    for k in range(1,pisos):
        z=zf+h*k;bal=random.random()<.62 if balc is None else balc
        if bal:
            c.caja(p,0,fw,0,1.05,z-.16,z)
            c.caja('hierro',0,fw,1,1.04,z+.95,z+1.0);c.caja('hierro',0,fw,1,1.04,z+.1,z+.14)
            q=max(6,int(fw/.45))
            for i in range(q+1): c.caja('hierro',fw*i/q-.018,fw*i/q+.018,1,1.035,z,z+1)
            for i in range(random.randint(0,3)): a=random.uniform(.4,fw-.4);c.caja('hoja2',a-.22,a+.22,.72,1.12,z+.25,z+.85)
        for i in range(n):
            a=i*w+.55;b=(i+1)*w-.55
            if bal and i==n//2: c.caja('madera',a,min(b,a+1),0,.06,z+.02,z+2.2)
            else:
                c.caja('p_blanco',a-.1,b+.1,0,.05,z+.85,z+2.25);c.caja('vidrio',a,b,.05,.08,z+.95,z+2.15)
                for q in range(1,4): c.caja('hierro',a+(b-a)*q/4-.015,a+(b-a)*q/4+.015,.08,.11,z+.95,z+2.15)
    # atrás: ventanas
    for k in range(pisos):
        for i in range(n):
            if random.random()<.6: c.caja('vidrio',i*w+.8,(i+1)*w-.9,-fd-.05,-fd,zf+h*k+1,zf+h*k+2)
    T=random.choice(['zinc','zinc','zinc','zincv','zincv','zincv','zincv','oxido','oxido2','techoclaro','techoclaro'])
    T=techo or T;r=random.random()
    if ter is not None: r=.1 if ter else .6
    if boncha: T='zincv'
    if boncha or r<.38: # terraza con cubierta sobre columnas
        for a0,a1,b0,b1 in((0,fw,-.15,0),(0,fw,-fd,-fd+.15),(0,.15,-fd,0),(fw-.15,fw,-fd,0)): c.caja(p,a0,a1,b0,b1,H,H+.9)
        for i in range(n+1):
            a=min(fw-.3,max(0,fw*i/n-.15))
            for b in(-fd,-fd/2,-.3): c.caja('p_bloque',a,a+.28,b,b+.28,H,H+2.35)
        c.techo(T,-.5,fw+.5,-fd-.6,1.5,H+2.95,H+2.35)
    elif r<.8: c.techo(T,-.25,fw+.25,-fd-.4,.95,H+random.uniform(.9,1.6),H+.25)
    else:
        z=H+fd*.16;c.techo(T,-.25,fw+.25,-fd/2,.8,z,H+.15);c.techo(T,-.25,fw+.25,-fd/2,-fd-.6,z,H+.15)
    if random.random()<.25: c.caja('cable',fw*.3,fw*.3+1,-fd*.7,-fd*.7+1,H+1.6,H+2.7)
def hilera(nm,l,w,lado,prob,fmin,fmax,dmin,dmax,ps,d0=0,d1=None):
    ac=2.1 if nm=='av' else 1.3;s=d0;L=d1 or l.length
    while s<L-4:
        fw=random.uniform(fmin,fmax);a=l.interpolate(s);b=l.interpolate(min(s+fw,l.length));dx,dy=b.x-a.x,b.y-a.y;m=math.hypot(dx,dy)
        if m<4: break
        u=(dx/m,dy/m)
        if lado<0: u=(-u[0],-u[1]);a,b=b,a
        # n apunta a la calle: con u hacia adelante el lote queda a la izquierda
        c=C((a.x-(u[1])*(w+ac+.05),a.y+(u[0])*(w+ac+.05)),u);ok=False
        for fd in(random.uniform(dmin,dmax),dmin*.85,dmin*.6):
            q=Polygon([c.p(x,y,0)[:2] for x,y in((0.02,0),(m-.02,0),(m-.02,-fd),(.02,-fd))])
            if BL.buffer(-3).contains(q) and not any(o.intersects(q) and o.intersection(q).area>q.area*.09 for o in ocupado): ok=True;break
        bon=nm=='av' and lado>0 and False
        if ok and random.random()<prob:
            e=q.centroid;f=c.p(m/2,0,0);k=c.p(m/2,-fd,0)
            zf=min(alt(*c.p(0,.3,0)[:2]),alt(*c.p(m,.3,0)[:2]))+.12
            bo=False
            casa(c,m,fd,3 if bo else random.choice(ps),alt(*k[:2]),zf,boncha=bo);ocupado.append(q);casas.append(q)
        s+=fw+(.0 if random.random()<.85 else random.uniform(1,4))
# --- lugares reconocibles, puestos a mano ---
def libre(q): return not any(o.intersects(q) and o.intersection(q).area>q.area*.09 for o in ocupado)
def fila(lado,s,sentido,lista):
    l,w=R[0][1],R[0][2]
    for fw,fd,op in lista:
        a,b=(s,s+fw) if sentido>0 else (s-fw,s)
        s=b if sentido>0 else a
        if a<1 or b>l.length-1: break
        if op is None: continue
        p,q2=l.interpolate(a),l.interpolate(b);dx,dy=q2.x-p.x,q2.y-p.y;m=math.hypot(dx,dy);u=(dx/m,dy/m)
        if lado<0: u=(-u[0],-u[1]);p=q2
        c=C((p.x-u[1]*(w+2.15),p.y+u[0]*(w+2.15)),u)
        for f in(fd,fd*.75,fd*.55):
            q=Polygon([c.p(x,y,0)[:2] for x,y in((.02,0),(m-.02,0),(m-.02,-f),(.02,-f))])
            if BL.buffer(-2.5).contains(q) and libre(q): break
        else: continue
        zf=min(alt(*c.p(0,.3,0)[:2]),alt(*c.p(m,.3,0)[:2]))+.12;zb=alt(*c.p(m/2,-f,0)[:2])
        if op.get('templo'): templo(c,m,f,zb,zf)
        else: casa(c,m,f,op.pop('p',2),zb,zf,**op)
        ocupado.append(q);casas.append(q)
def templo(c,m,f,zb,zf):
    zf+=.9;b=min(zb,zf)-2
    c.caja('p_blanco',0,m,-f,0,b,zf+3.6);c.caja('zoc_verde',-.03,m+.03,-f,.04,b,zf+.9)
    caras('p_blanco',[c.p(0,0,zf+3.6),c.p(m,0,zf+3.6),c.p(m/2,0,zf+7),c.p(0,-f,zf+3.6),c.p(m,-f,zf+3.6),c.p(m/2,-f,zf+7)],[(0,1,2),(4,3,5)])
    for a,d in((-.4,m/2),(m+.4,m/2)): caras('zincv',[c.p(a,.4,zf+3.5),c.p(d,.4,zf+7.25),c.p(d,-f-.4,zf+7.25),c.p(a,-f-.4,zf+3.5)],[(0,1,2,3)])
    c.caja('madera',m/2-.95,m/2+.95,0,.12,zf,zf+2.8);c.caja('let_azul',m*.22,m*.78,.02,.2,zf+3.6,zf+5.2)
    for a in(1.1,m-2.0): c.caja('vidrio',a,a+.9,0,.08,zf+1.1,zf+2.8)
    for i in range(5): c.caja('acera',m*.15,m*.85,0,1.7-.34*i,zf-1.2+.24*i-.24,zf-1.2+.24*i)
D0=R[0][1].project(Point(0,0));G=lambda **k:k
fila(-1,D0-5.2,-1,[(18,15,G(boncha=True,p=2,balc=True)),(14,11,G(p=1,col='crema',zoc='zoc_verde',ter=False,techo='oxido')),(11,14,G(p=3,col='bloque',ter=False,techo='zincv',balc=True)),(9,14,G(p=3,col='rosa',balc=True,ter=True)),(10,14,G(p=3,col='blanco',balc=True,let='let_azul')),(9,13,G(p=2,col='crema'))])
fila(1,D0-5,-1,[(9,12,G(p=2,col='durazno',techo='zincv')),(9,12,G(p=2,col='gris',let='let_rojo',techo='zincv',ter=False)),(19,14,G(p=2,col='crema',zoc='zoc_vino',balc=True,ter=False,techo='zincv',let=None)),(8,13,G(p=3,col='blanco',zoc='zoc_vino')),(12,14,G(p=2,col='ladrillo',ter=True,techo='zincv',let='let_azul')),(9,12,G(p=1,col='amarillo')),(9,14,G(p=3,col='gris',ter=True)),(9,15,G(p=4,col='rosa',balc=False,let='let_azul')),(10,14,G(p=3,col='blanco'))])
fila(1,D0+5,1,[(9,13,G(p=3,col='celeste',ter=True)),(8,12,G(p=2,col='durazno',techo='zincv')),(12,16,G(p=3,col='bloque',ter=False,techo='zincv')),(17,14,G(p=1,col='lima',ter=False,techo='zincv')),(12,14,G(p=2,col='blanco',techo='techoclaro')),(11,14,G(p=2,col='crema',techo='techoclaro'))])
fila(-1,D0+5.2,1,[(7.5,7,G(p=1,col='ladrillo',ter=False,techo='zincv')),(9,15,G(p=1,col='bloque',ter=False,techo='oxido2',let='let_cr')),(1,3,None),(11,16,G(templo=1)),(10,3,None),(9,13,G(p=2,col='blanco')),(9,13,G(p=2,col='gris',techo='zinc'))])
def nave(cx,cy,ancho,largo,ang,h,techo,col,arco=.18,abierta=False,torre=False):
    a=math.radians(ang);u=(math.cos(a),math.sin(a));c=C((cx-u[0]*ancho/2+(-u[1])*-largo/2,cy-u[1]*ancho/2+u[0]*-largo/2),u)
    q=Polygon([c.p(x,y,0)[:2] for x,y in((0,0),(ancho,0),(ancho,-largo),(0,-largo))]);z=max(alt(*p[:2]) for p in q.exterior.coords)+.1;b=min(alt(*p[:2]) for p in q.exterior.coords)-2
    if abierta:
        c.caja('patio',0,ancho,-largo,0,b,z)
        for i in range(7):
            for x in(.3,ancho-.7): y=-largo*i/6+(.4 if i==6 else -.4 if i==0 else 0);c.caja('poste',x,x+.4,y-.2,y+.2,z,z+h)
    else: c.caja(col,0,ancho,-largo,0,b,z+h)
    n=14;v=[]
    for i in range(n+1):
        t=i/n;zz=z+h+(math.sin(math.pi*t)*ancho*arco if arco>0 else (1-abs(2*t-1))*ancho*-arco)
        v+=[c.p(-.5+(ancho+1)*t,.6,zz),c.p(-.5+(ancho+1)*t,-largo-.6,zz)]
    caras(techo,v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)])
    if not abierta: caras(col,[v[2*i] for i in range(n+1)]+[v[2*i+1] for i in range(n+1)],[tuple(range(n+1)),tuple(range(2*n+1,n,-1))])
    if torre: c.caja('p_blanco',ancho/2-2,ancho/2+2,-.2,3.6,b,z+h+7);c.caja('oxido',ancho/2-2.3,ancho/2+2.3,-.5,3.9,z+h+7,z+h+7.5);c.caja('madera',ancho/2-1,ancho/2+1,3.6,3.7,z,z+3)
    ocupado.append(q.buffer(.4));casas.append(q)
nave(70,-76,25,33,2,6.5,'techoclaro','p_gris',.13,abierta=True)          # cancha techada
nave(-127,8,18,42,15,6.5,'oxido','p_blanco',-.27,torre=False)             # iglesia matriz
nave(-60,42,10,28,15,3.4,'oxido','p_crema',-.2)                            # galpón de teja
nave(-104,-62,34,30,14,7,'techoclaro','p_blanco',.03)                      # supermercado
nave(25,-47,18,24,8,4,'oxido2','p_bloque',-.16)                            # taller
for nm,l,w in R:
    if nm=='av':
        for la in(1,-1): hilera(nm,l,w,la,.97,6.5,10.5,10,16,[2,2,2,3,3])
for nm,l,w in R:
    if nm!='av':
        for la in(1,-1): hilera(nm,l,w,la,.86 if nm in('cisneN','cisneS','feb','roldN','ponce') else .7,6.5,10,8,13,[1,2,2,2,3])
for _ in range(2600):
    x=random.uniform(X0+8,X1-8);y=random.uniform(Y0+8,Y1-8);pt=Point(x,y)
    if (x>42 and y>20) or y<-78 or (x>30 and y<-34) or (-70<x<-22 and -72<y<-30): continue
    if -95<x<-4 and y>12 and random.random()<.93: continue
    nm,l,w=min(R,key=lambda t:t[1].distance(pt));dd=l.distance(pt)
    if dd>42: continue
    e=l.project(pt);p=l.interpolate(e);q2=l.interpolate(min(l.length,e+1));p2=l.interpolate(max(0,min(l.length,e+1)-1));k=math.hypot(q2.x-p2.x,q2.y-p2.y) or 1;u=((q2.x-p2.x)/k,(q2.y-p2.y)/k)
    if (x-p.x)*-u[1]+(y-p.y)*u[0]<0: u=(-u[0],-u[1])
    m=random.uniform(6,10);fd=random.uniform(6.5,10);c=C((x-u[0]*m/2,y-u[1]*m/2),u)
    q=Polygon([c.p(a,b,0)[:2] for a,b in((0,0),(m,0),(m,-fd),(0,-fd))])
    if not BL.buffer(-3).contains(q) or any(o.intersects(q) and o.intersection(q).area>1.2 for o in ocupado): continue
    f=q.centroid;casa(c,m,fd,random.choice([1,1,2,2,3]),alt(*c.p(m/2,-fd,0)[:2]),alt(*c.p(m/2,0,0)[:2])+.1);ocupado.append(q);casas.append(q)
# suelo
def malla(n,poly,m,dz,paso=2.2):
    x0,y0,x1,y1=poly.bounds
    nx=int((x1-x0)/paso)+1;ny=int((y1-y0)/paso)+1
    return
N=150;Mx=int(N*(Y1-Y0)/(X1-X0));vs=[];fs={'pasto':[],'patio':[]}
uni=unary_union([c.buffer(3.2) for c in casas])
for j in range(Mx+1):
    for i in range(N+1):
        x=X0+(X1-X0)*i/N;y=Y0+(Y1-Y0)*j/Mx;vs.append((x,y,alt(x,y)-.12))
for j in range(Mx):
    for i in range(N):
        a=j*(N+1)+i;f=(a,a+1,a+N+2,a+N+1);x=X0+(X1-X0)*(i+.5)/N;y=Y0+(Y1-Y0)*(j+.5)/Mx
        fs['patio' if uni.contains(Point(x,y)) else 'pasto'].append(f)
for k in fs: caras(k,list(vs),fs[k])
BASE=min(v[2] for v in vs)-7
bor=[]
for (xa,ya,xb,yb) in((X0,Y0,X1,Y0),(X1,Y0,X1,Y1),(X1,Y1,X0,Y1),(X0,Y1,X0,Y0)):
    q=[(xa+(xb-xa)*t/80,ya+(yb-ya)*t/80) for t in range(81)]
    caras('tierra',[(x,y,alt(x,y)-.12) for x,y in q]+[(x,y,BASE) for x,y in q],[(t,t+1,t+82,t+81) for t in range(80)])
def cinta(m,l,o0,o1,z,paso=1.5,z1=None):
    n=int(l.length/paso);v=[]
    for i in range(n+1):
        p=l.interpolate(l.length*i/n);q=l.interpolate(min(l.length,l.length*i/n+.2));r=l.interpolate(max(0,l.length*i/n-.2));dx,dy=q.x-r.x,q.y-r.y;k=math.hypot(dx,dy) or 1;nx,ny=-dy/k,dx/k
        zz=alt(p.x,p.y)
        for o in(o0,o1): v.append((p.x+nx*o,p.y+ny*o,zz+z))
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n) if BL.contains(Point(v[2*i][:2])) and BL.contains(Point(v[2*i+3][:2]))]
    caras(m,v,f)
for nm,l,w in R:
    ac=2.1 if nm=='av' else 1.3
    dentro=[g for n2,g,_ in R if n2!=nm]
    otras=unary_union([l2.buffer(w2) for n2,l2,w2 in R if n2!=nm])
    cinta('asfalto',l,-w,w,.06 if nm=='av' else .04)
    for sg in(1,-1):
        for m,a,b,z in(('acera',w,w+ac+.3,.16),('bordillo',w-.02,w+.32,.2)):
            tr=l.parallel_offset(w+ac/2,'left' if sg>0 else 'right').difference(otras)
            ls=l.difference(otras)
            for g in(ls.geoms if hasattr(ls,'geoms') else [ls]):
                if g.length>3: cinta(m,g,sg*a,sg*b,z)
# líneas de tráfico
for d in range(4,int(av.length)-4,9):
    g=LineString([av.interpolate(d),av.interpolate(d+3)])
    cinta('bordam',g,-.09,.09,.075,1)
# rejillas
cr0=Point(0,0)
def rejilla(x,y,u):
    c=C((x,y),u);z=alt(x,y);c.caja('hierro',-1.3,1.3,-.55,.55,z+.02,z+.1)
    for i in range(9): a=-1.2+i*.3;c.caja('poste',a-.03,a+.03,-.5,.5,z+.1,z+.13)
for d,sg in((av.project(Point(-14,-4)),-1),(av.project(Point(22,3)),-1),(av.project(Point(-60,-20)),1),(av.project(Point(90,-22)),-1)):
    p=av.interpolate(d);q=av.interpolate(d+1);u=(q.x-p.x,q.y-p.y);rejilla(p.x-u[1]*sg*4.7,p.y+u[0]*sg*4.7,u)
# postes y cables
def poste(x,y):
    z=alt(x,y);c=C((x,y),(1,0))
    for m,a,b in(('f_az',0,.9),('f_ve',.9,1.3),('f_am',1.3,1.9),('poste',1.9,9.6)): c.caja(m,-.15,.15,-.15,.15,z+a,z+b)
    c.caja('poste',-1,1,-.06,.06,z+9,z+9.14);return(x,y,z+9.1)
def cable(a,b,f=.6):
    n=10
    for i in range(n):
        q=[]
        for t in(i/n,(i+1)/n): q.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-f*4*t*(1-t)))
        (x,y,z),(x2,y2,z2)=q;r=.035;caras('cable',[(x,y,z-r),(x,y,z+r),(x2,y2,z2+r),(x2,y2,z2-r),(x+r,y+r,z),(x-r,y-r,z),(x2-r,y2-r,z2),(x2+r,y2+r,z2)],[(0,1,2,3),(4,5,6,7)])
for nm,l,w in R[:3]+R[4:6]:
    pr={}
    for sg in((1,-1) if nm=='av' else (1,)):
        ant=None;d=6 if sg>0 else 20
        while d<l.length:
            p=l.interpolate(d);q=l.interpolate(min(l.length,d+.5));k=math.hypot(q.x-p.x,q.y-p.y) or 1;x=p.x-(q.y-p.y)/k*sg*(w+.75);y=p.y+(q.x-p.x)/k*sg*(w+.75)
            if BL.buffer(-2).contains(Point(x,y)) and not any(l2.distance(Point(x,y))<w2+.3 for n2,l2,w2 in R if n2!=nm):
                t=poste(x,y)
                if ant and math.dist(ant,t)<45:
                    for dx,dz in((-.9,0),(0,0),(.9,0),(0,-1.2),(0,-1.5)): cable((ant[0]+dx,ant[1],ant[2]+dz),(t[0]+dx,t[1],t[2]+dz))
                ant=t;pr.setdefault(sg,[]).append(t)
            d+=28
    if len(pr)==2:
        for a,b in zip(pr[1],pr[-1]):
            if math.dist(a,b)<40: cable(a,b,.4)
# árboles
ico=[];
def arbol(x,y,s,m):
    z=alt(x,y);c=C((x,y),(1,0));c.caja('tronco',-.12*s,.12*s,-.12*s,.12*s,z-.3,z+1.9*s)
    for _ in range(random.randint(5,8)):
        cx=x+random.gauss(0,.75*s);cy=y+random.gauss(0,.75*s);cz=z+random.uniform(1.7,3.6)*s;r=random.uniform(.6,1.15)*s
        v=[];f=[];nl,nk=6,9
        for i in range(nl+1):
            for j in range(nk):
                t=math.pi*i/nl;q=2*math.pi*j/nk;rr=r*random.uniform(.8,1.14);v.append((cx+rr*math.sin(t)*math.cos(q),cy+rr*math.sin(t)*math.sin(q),cz+rr*.8*math.cos(t)))
        for i in range(nl):
            for j in range(nk): a=i*nk+j;b=i*nk+(j+1)%nk;f.append((a,b,b+nk,a+nk))
        caras(m,v,f)
lib=unary_union(casas).buffer(1.2).union(aceras.buffer(1))
n=0
for _ in range(9000):
    x=random.uniform(X0+3,X1-3);y=random.uniform(Y0+3,Y1-3)
    if lib.contains(Point(x,y)): continue
    d=min(l.distance(Point(x,y)) for _,l,_ in R)
    bosque=(y<-70 and d>9) or (x>40 and y>20 and d>13) or (-66<x<-24 and -66<y<-28 and d>10) or (x>40 and y<-28)
    if -95<x<-4 and y>12 and random.random()<.12: bosque=True
    if random.random()<(.5 if bosque else .035): arbol(x,y,random.uniform(1.5,2.6) if bosque else random.uniform(.7,1.4),random.choice(['hoja1','hoja2','hoja3']));n+=1
    if n>1050: break
print('casas',len(casas),'arboles',n)
for k,(m,v,f) in M.items():
    if not v: continue
    me=bpy.data.meshes.new(k);me.from_pydata(v,[],f);me.materials.append(m);o=bpy.data.objects.new(k,me);S.collection.objects.link(o)
    if k.startswith('hoja'): me.shade_smooth()
# estudio
me=bpy.data.meshes.new('piso');g=1500;me.from_pydata([(-g,-g,BASE),(g,-g,BASE),(g,g,BASE),(-g,g,BASE)],[],[(0,1,2,3)]);mat('fondo','cdd1cf',.95);me.materials.append(M['fondo'][0]);S.collection.objects.link(bpy.data.objects.new('piso',me))
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.78,.82,.84,1);W.node_tree.nodes['Background'].inputs[1].default_value=.75
from mathutils import Vector
def luz(e,rot,ang):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=math.radians(ang);o=bpy.data.objects.new('s',l);o.rotation_euler=[math.radians(r) for r in rot];S.collection.objects.link(o)
luz(2.6,(42,0,-35),6)
ca=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ca);S.collection.objects.link(co);S.camera=co
az=math.radians(float(A.get('az','215')));el=math.radians(float(A.get('el','38')));D=float(A.get('d','520'));tg=Vector((float(A.get('tx','0')),float(A.get('ty','-8')),-14))
co.location=tg+Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))*D
co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler();ca.lens=float(A.get('lente','55'));ca.clip_end=5000
S.render.engine='CYCLES';S.cycles.samples=int(A.get('spp','16'));S.cycles.use_denoising=True;S.cycles.max_bounces=4
S.view_settings.view_transform='AgX';S.view_settings.exposure=float(A.get('ex','.25'))
S.render.resolution_x=int(A.get('w','960'));S.render.resolution_y=S.render.resolution_x*9//16;S.render.filepath=A.get('out','/home/claude/barrio/b.png')
bpy.ops.render.render(write_still=True)
