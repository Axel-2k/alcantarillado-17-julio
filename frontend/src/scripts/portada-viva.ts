// La foto de portada cobra vida: corren las nubes y la neblina, se mecen los árboles
// y los cerros se desplazan con profundidad. Sin WebGL queda la foto fija.
// portada-capas.webp: rojo = cielo, verde = cercanía, azul = neblina de la foto.
const ANCHO = 2302, ALTO = 1303;
const VERT = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
const FRAG = `precision highp float;
uniform sampler2D foto,capas;uniform vec2 tam;uniform float t,fuerza;
const float A=${(ANCHO / ALTO).toFixed(5)};
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float nube(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+vec2(17.1,9.2);a*=.5;}return s/.9375;}
void main(){
  vec2 v=vec2(gl_FragCoord.x,tam.y-gl_FragCoord.y)/tam;
  float r=tam.x/tam.y;
  vec2 p=r>A?vec2(v.x,(v.y-.5)*A/r+.5):vec2((v.x-.5)*r/A+.5,v.y);
  float d=texture2D(capas,p).g;
  // Cámara: avanza y se mece; lo cercano se mueve más que lo lejano.
  float z=1.+fuerza*(.03+.03*(.5-.5*cos(t*.13))*(.35+d));
  vec2 q=(p-.5)/z+.5+fuerza*vec2(sin(t*.16)*.013,sin(t*.11)*.005)*(d-.35);
  vec3 c=texture2D(capas,q).rgb;
  // Copas de los árboles.
  float cerca=smoothstep(.55,.8,c.g)*(1.-c.b);
  q+=fuerza*cerca*.0011*vec2(sin(t*1.1+n(q*vec2(26.,18.))*9.),.5*sin(t*.9+n(q*22.+4.)*9.));
  // Nubes y neblina fluyen en dos fases que se relevan sin salto.
  vec2 vel=vec2(.052,-.004)*c.r+vec2(.034,-.007)*c.b;
  float f=t/13.+n(p*2.5)*.35,f1=fract(f),f2=fract(f+.5);
  vec3 col=mix(texture2D(foto,q-fuerza*vel*(f1-.5)).rgb,texture2D(foto,q-fuerza*vel*(f2-.5)).rgb,abs(2.*f1-1.));
  // Neblina nueva que cruza por detrás del cerro cercano y, más tenue, por delante.
  vec2 w=vec2(q.x*A,q.y);
  float lejos=smoothstep(.12,.26,c.g)*(1.-smoothstep(.42,.62,c.g))*smoothstep(.2,.45,q.y);
  float abajo=smoothstep(.6,.72,c.g)*smoothstep(.45,.7,q.y);
  float n1=smoothstep(.42,.78,nube(w*vec2(2.6,5.)+vec2(-t*.045,t*.012)+nube(w*3.+t*.02)*.7));
  float n2=smoothstep(.5,.85,nube(w*vec2(1.9,4.2)+vec2(-t*.07,-t*.01)+nube(w*2.4-t*.02)*.8+5.));
  col=mix(col,vec3(.74,.65,.55),fuerza*n1*lejos*.55);
  col=mix(col,vec3(.62,.60,.54),fuerza*n2*abajo*.34);
  gl_FragColor=vec4(col,1.);
}`;

function cargar(src: string) {
  return new Promise<HTMLImageElement>((ok, mal) => {
    const i = new Image();
    i.crossOrigin = 'anonymous';
    i.onload = () => ok(i);
    i.onerror = mal;
    i.src = src;
  });
}

export async function portadaViva(marco: HTMLElement) {
  const fija = marco.querySelector('img');
  if (!fija || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const lienzo = document.createElement('canvas');
  lienzo.className = 'portada-viva';
  lienzo.setAttribute('aria-hidden', 'true');
  const gl = lienzo.getContext('webgl', {alpha: false, antialias: false, powerPreference: 'low-power'});
  if (!gl) return;
  const ancho = Math.min(2302, innerWidth > 900 ? 2000 : 1600);
  const [foto, capas] = await Promise.all([
    cargar(fija.src + '?w=' + ancho + '&fm=webp&q=82'), cargar('/turismo/portada-capas.webp'),
  ]);

  const prog = gl.createProgram()!;
  for (const [tipo, codigo] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) {
    const s = gl.createShader(tipo)!;
    gl.shaderSource(s, codigo);
    gl.compileShader(s);
    gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(gl.getAttribLocation(prog, 'a'));
  gl.vertexAttribPointer(gl.getAttribLocation(prog, 'a'), 2, gl.FLOAT, false, 0, 0);
  [foto, capas].forEach((imagen, i) => {
    gl.activeTexture(gl.TEXTURE0 + i);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, imagen);
    for (const eje of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, eje, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  });
  const u = (nombre: string) => gl.getUniformLocation(prog, nombre);
  gl.uniform1i(u('foto'), 0);
  gl.uniform1i(u('capas'), 1);
  const uTam = u('tam'), uT = u('t'), uFuerza = u('fuerza');

  let cuadro = 0, antes = 0, t = 0, visible = false, perdido = false;
  function medir() {
    const escala = Math.min(devicePixelRatio || 1, 1.5);
    lienzo.width = Math.max(1, Math.round(marco.clientWidth * escala));
    lienzo.height = Math.max(1, Math.round(marco.clientHeight * escala));
    gl!.viewport(0, 0, lienzo.width, lienzo.height);
    gl!.uniform2f(uTam, lienzo.width, lienzo.height);
    dibujar();
  }
  function dibujar() {
    // Empieza idéntica a la foto y el movimiento entra poco a poco.
    const x = Math.min(1, t / 4);
    gl!.uniform1f(uT, t);
    gl!.uniform1f(uFuerza, x * x * (3 - 2 * x));
    gl!.drawArrays(gl!.TRIANGLES, 0, 3);
  }
  function paso(ahora: number) {
    cuadro = requestAnimationFrame(paso);
    if (ahora - antes < 30) return;
    t += Math.min(.1, (ahora - antes) / 1000);
    antes = ahora;
    dibujar();
  }
  function revisar() {
    cancelAnimationFrame(cuadro);
    if (visible && !document.hidden && !perdido) cuadro = requestAnimationFrame(paso);
  }
  lienzo.addEventListener('webglcontextlost', () => {perdido = true; lienzo.remove(); revisar()});
  fija.after(lienzo);
  new ResizeObserver(medir).observe(marco);
  new IntersectionObserver(([e]) => {visible = e.isIntersecting; revisar()}).observe(marco);
  document.addEventListener('visibilitychange', revisar);
  requestAnimationFrame(() => lienzo.classList.add('lista'));
}
