import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
export function mount(host:HTMLElement){
 const renderer=new T.WebGLRenderer({antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(35,1,.1,70);
 scene.background=new T.Color(0xdce8e3);
 const controls=new OrbitControls(camera,renderer.domElement);
 controls.enablePan=false;controls.enableZoom=false;controls.maxPolarAngle=1.65;
 const get=(id:string)=>document.getElementById(id)!;
 const ground=get('suelo') as HTMLInputElement;
 const layers=new T.Group();scene.add(layers);
 function box(w:number,h:number,d:number,x:number,y:number,z:number,color:number,parent:T.Object3D=scene){
 const mesh=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color,roughness:.75}));
 mesh.position.set(x,y,z);parent.add(mesh);return mesh}
 const light=new T.DirectionalLight(0xfff2ce,2.4);light.position.set(4,9,4);scene.add(light,new T.HemisphereLight(0xffffff,0xa6a090,1.8));
 box(8,.34,5,0,-.19,0,0x343e43);
 box(8,.45,5,0,-.58,0,0xae9070,layers);box(8,2.1,5,0,-1.85,0,0x79563d,layers);
 for(const z of [-2,2])box(8,.23,1,0,.1,z,0xd9d5c8);
 for(let i=-3;i<=3;i+=2)box(1,.018,.06,i,0,0,0xffda78);
 for(const x of [-2.8,-.9,1.05]){
 box(1.5,1.45,.92,x,.94,-2,0xf4e6cb);box(1.65,.12,1,x,1.7,-2,0x486656);
 for(const dx of [-.4,.4])box(.4,.5,.05,x+dx,1.03,-1.52,0x436673)}
 for(const x of [2.65,3.5]){box(.11,1,.11,x,.68,-2,0x745037);const tree=new T.Mesh(new T.IcosahedronGeometry(.57,1),new T.MeshStandardMaterial({color:0x417459}));tree.position.set(x,1.38,-2);scene.add(tree)}
 box(1.65,.06,.67,1,.02,1.1,0x15262b);
 for(let i=0;i<12;i++)box(.063,.07,.68,.24+i*.137,.066,1.1,0x97a2a1);
 box(1.45,1.93,.95,1,-.98,2.12,0x555c5a);
 box(1.17,1.5,.08,1,-1.14,2.61,0x202f32);
 const pipe=new T.Mesh(new T.CylinderGeometry(.43,.43,8,32,1,true,Math.PI/2,Math.PI),new T.MeshStandardMaterial({color:0x9daaa6,side:T.DoubleSide}));
 pipe.rotation.z=Math.PI/2;scene.add(pipe);pipe.position.set(0,-2,2.52);
 const stream=box(8,.1,.27,0,-2.17,2.82,0x47c9db);
 const inlet=box(.32,1.48,.07,1,-1.14,2.7,0x47c9db);
 const water=box(1,.05,1,0,.12,.84,0x4fb3ca);water.material.transparent=true;water.material.opacity=.69;water.material.roughness=.15;
 const litter=Array.from({length:25},(_,i)=>box(.19,.08,.14,.28+(i%8)*.2,.15, .88+Math.floor(i/8)*.16, i%2?0xa88646:0x6a782f));
 const drops=new T.InstancedMesh(new T.BoxGeometry(.015,.19,.015),new T.MeshBasicMaterial({color:0x6197b2}),240);scene.add(drops);
 const mat=new T.Matrix4();
 let paused=matchMedia('(prefers-reduced-motion: reduce)').matches,visible=true,frame=0,last=0;
 function draw(){renderer.render(scene,camera)}
 function tick(t:number){frame=0;if(!visible||paused)return;
 if(t-last>32){last=t;for(let i=0;i<drops.count;i++)drops.setMatrixAt(i,mat.makeTranslation((i*1.67)%8-4,4-((i*.371+t*.004)%4),(i*1.13)%3-1.5));drops.instanceMatrix.needsUpdate=true;draw()}
 frame=requestAnimationFrame(tick)}
 function run(){cancelAnimationFrame(frame);tick(performance.now());get('pausa-modelo').textContent=paused?'Animar':'Pausar'}
 function reset(){camera.position.set(5,4.6,14);controls.target.set(0,-.5,0);controls.update();ground.checked=layers.visible=true;draw()}
 controls.addEventListener('change',draw);get('modelo').addEventListener('resetview',reset);
 ground.onchange=()=>{layers.visible=ground.checked;draw()};
 get('girar').onclick=()=>{camera.position.applyAxisAngle(new T.Vector3(0,1,0),.5);controls.update()};
 for(const [id,k] of [['zoom',.84],['menos',1.19]] as const)get(id).onclick=()=>{camera.position.setLength(T.MathUtils.clamp(camera.position.length()*k,7,24));controls.update()};
 get('pausa-modelo').onclick=()=>{paused=!paused;run()};
 reset();host.replaceChildren(renderer.domElement);get('orbita').hidden=false;
 new ResizeObserver(()=>{renderer.setSize(host.clientWidth,host.clientHeight,false);camera.aspect=host.clientWidth/host.clientHeight;camera.updateProjectionMatrix();draw()}).observe(host);
 new IntersectionObserver(([e])=>{visible=e.isIntersecting;run()}).observe(host);
 return (rain:number,block:number,depth:number,flow:number)=>{
 drops.count=paused?0:Math.round(rain*240);water.visible=rain>0;water.scale.set(1.9+depth*5,.6+depth*5,.69+depth*1.8);
 litter.forEach((m,i)=>m.visible=i<block*25);stream.scale.y=flow*4;inlet.scale.x=flow*3;stream.visible=inlet.visible=flow>0;draw()}
}
