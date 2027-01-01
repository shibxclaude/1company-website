// 公用画面库：由第 1 集样片的绘图函数整理而来，加上按旁白对时的工具。
const W=1920,H=1080,FPS=30,DUR=EP.dur,cv=document.getElementById('c');let g=cv.getContext('2d',{alpha:false});
const FONT='"Noto Sans CJK SC","HarmonyOS Sans SC",sans-serif',TAU=Math.PI*2;
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, mix=(a,b,p)=>a+(b-a)*p;
const sm=(t,a,b)=>{const p=cl((t-a)/(b-a));return p*p*(3-2*p)};
const io=(t,a,b)=>{const p=cl((t-a)/(b-a));return p<.5?8*p*p*p*p:1-Math.pow(-2*p+2,4)/2};
const out=(t,a,b)=>1-Math.pow(1-cl((t-a)/(b-a)),3);
const win=(t,a,b,i=.5,o=.5)=>Math.min(sm(t,a,a+i),1-sm(t,b-o,b));
const R=(i,s=0)=>{const x=Math.sin(i*127.1+s*311.7)*43758.5453;return x-Math.floor(x)};
const rgb=(c,a=1)=>`rgba(${c[0]|0},${c[1]|0},${c[2]|0},${a})`, cm=(a,b,p)=>a.map((v,i)=>mix(v,b[i],p));
const AMB=[255,180,90],CYA=[70,226,214],GRN=[112,230,146],BLU=[84,148,255],WRM=[255,233,207],ICE=[190,220,255];
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const spr={};
function glow(x,y,r,c,a=1){if(a<=.003||r<.3)return;const q=c.map(v=>Math.round(v/8)*8),k=q.join();let s=spr[k];
 if(!s){s=spr[k]=mk(64,64);const z=s.getContext('2d'),d=z.createRadialGradient(32,32,0,32,32,32);
  d.addColorStop(0,rgb(q,1));d.addColorStop(.18,rgb(q,.55));d.addColorStop(.45,rgb(q,.14));d.addColorStop(1,rgb(q,0));z.fillStyle=d;z.fillRect(0,0,64,64)}
 g.globalAlpha=cl(a);g.drawImage(s,x-r,y-r,2*r,2*r);g.globalAlpha=1}
const add=f=>{g.save();g.globalCompositeOperation='lighter';f();g.restore()};
function ln(x1,y1,x2,y2,w,c,a=1){if(a<=0)return;g.strokeStyle=rgb(c,cl(a));g.lineWidth=w;g.lineCap='round';g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke()}
function ring(x,y,r,w,c,a=1){if(a<=0||r<=0)return;g.strokeStyle=rgb(c,cl(a));g.lineWidth=w;g.beginPath();g.arc(x,y,r,0,TAU);g.stroke()}
function txt(s,x,y,z,a=1,c=[245,248,255],al='center',sp=0,wt=400){if(a<=0)return;g.save();g.globalAlpha=cl(a);g.font=`${wt} ${z}px ${FONT}`;g.letterSpacing=sp+'px';g.textAlign=al;g.textBaseline='middle';g.fillStyle=rgb(c);g.fillText(s,x+(al=='center'?sp/2:0),y);g.restore()}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function bg(c1,c2){const d=g.createRadialGradient(960,540,60,960,540,1150);d.addColorStop(0,rgb(c1));d.addColorStop(1,rgb(c2));g.fillStyle=d;g.fillRect(0,0,W,H)}
const NIGHT=[3,6,14];
/* 金属线：P 为自左到右的点列，w 粗细。明暗反光沿线缓缓流动，高光每 2.6 秒自左向右扫过；tip=1 时最前端带亮点 */
function metal(P,w,t,a=1,tip=0){if(a<=0||P.length<2)return;const x0=P[0][0],x1=P[P.length-1][0];if(x1-x0<1)return;
 const pl=(dy,lw,st)=>{g.strokeStyle=st;g.lineWidth=lw;g.lineCap='round';g.lineJoin='round';g.beginPath();for(const[x,y]of P)g.lineTo(x,y+dy);g.stroke()};
 const M=[[112,74,34],[226,166,84],[255,240,206],[198,136,62],[126,92,56],[236,196,132]],L=Math.max(0,x0),Z=Math.min(W,x1);
 const gr=(k,f)=>{const q=g.createLinearGradient(0,0,W,0);for(let i=0;i<=32;i++){const u=i/32*9-t*.55,m=((u%6)+6)%6,j=Math.floor(m),c=cm(M[j],M[(j+1)%6],sm(m-j,0,1)).map(v=>cl(v*k,0,255));q.addColorStop(i/32,rgb(c,f*a))}return q};
 add(()=>{for(let i=1;i<=14;i++)pl(0,w*(1+i*.55),rgb([255,186,100],.03*(1-i/15)*a))});
 pl(0,w,gr(.42,1));pl(-w*.08,w*.7,gr(.95,1));pl(-w*.2,w*.2,rgb([255,250,236],.8*a));pl(w*.34,Math.max(1,w*.12),rgb([150,186,230],.35*a));
 const sx=mix(L-260,Z+260,(t/2.6)%1),q=g.createLinearGradient(sx-230,0,sx+230,0);q.addColorStop(0,rgb([255,255,255],0));q.addColorStop(.5,rgb([255,253,244],a));q.addColorStop(1,rgb([255,255,255],0));
 add(()=>{pl(0,w*.9,q);const y=P.reduce((b,p)=>Math.abs(p[0]-sx)<Math.abs(b[0]-sx)?p:b)[1];if(sx>L&&sx<Z){const r=Math.min(300,(Z-L)*.3),k=Math.min(1,(sx-L)/r,(Z-sx)/r);g.save();g.translate(sx,y);g.scale(1,.16);glow(0,0,r,[255,226,170],.75*a*k);g.restore()}
  if(tip>0){const e=P[P.length-1];glow(e[0],e[1],190,[255,206,130],.9*tip*a);glow(e[0],e[1],46,[255,255,255],tip*a);g.save();g.translate(e[0],e[1]);g.scale(1,.05);glow(0,0,420,[255,240,210],.9*tip*a);g.restore()}})}

/* A/B 一条线、一个圆 → 开关 → 无数开关 */
const HIT=[5.0,5.75,6.2];
function ballY(t){const y0=494;if(t<4.1)return -900;if(t<HIT[0])return y0-620*(1-Math.pow((t-4.1)/.9,2));
 for(const[a,b,h]of[[5,5.75,120],[5.75,6.2,34]])if(t<b){const p=(t-a)/(b-a);return y0-h*4*p*(1-p)}return y0}
const FL=[[22,1],[23.5,0],[25,1],[26.5,0],[28,1],[29.5,0]];
function knob(t){let v=0;for(const[a,s]of FL)v=mix(v,s,io(t,a-.18,a+.12));return v}
function toggle(cx,cy,k,s,a,lit){const w=430*s,h=170*s,r=62*s,x=cx+mix(-1,1,k)*130*s,c=cm([88,112,160],AMB,k);
 g.lineWidth=Math.max(1,5*s);g.strokeStyle=rgb(c,a);rr(cx-w/2,cy-h/2,w,h,h/2);g.fillStyle=rgb(c,.05*a+.13*k*a);g.fill();g.stroke();
 ring(x,cy,r,Math.max(1,9*s),cm([170,190,225],[255,226,180],k),a);if(k>.02)add(()=>glow(x,cy,r*4.4,AMB,.5*k*a*lit))}
function sceneA(t){const k=knob(t);bg(cm([10,16,32],[46,32,20],k*.9*sm(t,14,16)),NIGHT);
 const draw=io(t,.8,3.4),con=io(t,9.9,11.2),tog=io(t,14,15.6);
 let d=0;for(const h of HIT)if(t>h)d+=(h==5?26:h<6?10:4)*Math.exp(-(t-h)*4.2)*Math.sin((t-h)*24);
 if(t<15.8){const L=mix(360,770,con),Q=mix(1560,930,con),x2=mix(L,Q,draw),y=540,a=1-sm(t,14.4,15.3);
  const cx=mix(960,1075,con),cy=mix(ballY(t),540,con),rad=mix(46,74,con);
  const P=[];for(let i=0;i<=80;i++){const x=mix(L,x2,i/80),q=(x-960)/600;P.push([x,y+d*Math.exp(-q*q*7)*(1-con)])}
  if(draw>0)metal(P,mix(11,15,con),t,a,sm(t,.8,1)*(1-sm(t,3.1,3.6)));
  add(()=>{
   for(let i=0;i<46;i++){const u=t-HIT[0];if(u>0&&u<1.6){const v=60+R(i)*330,an=-Math.PI*R(i,2);glow(960+Math.cos(an)*v*u,540+Math.sin(an)*v*u+190*u*u,5,WRM,(1-u/1.6)*.9)}}
   glow(cx,cy,rad*3.6,AMB,.34*a);ring(cx,cy,rad,mix(8,12,con),[255,226,180],a)})}
 if(tog>0&&t<30.8){toggle(960,540,k,mix(.6,1,tog),tog,1);
  FL.forEach(([a],i)=>{const e=i%2?a+1.6:a+3.1,s=['有','没有','开','关','是','不是'][i];if(t>a-.1&&t<e){const p=win(t,a-.05,e,.22,.25);
   txt(s,i%2?640:1280,540,92,p*(i%2||t<a+1.45?1:.28),i%2?[170,190,225]:[255,232,196],i%2?'right':'left')}})}
 if(t>=30.8){const z=Math.exp(mix(0,-2.95,io(t,30.8,34.3))),sx=560*z,sy=230*z,nx=Math.ceil(1000/sx)+1,ny=Math.ceil(560/sy)+1,f=1-sm(t,34.2,35.2);
  if(z>.16){for(let j=-ny;j<=ny;j++)for(let i=-nx;i<=nx;i++){const id=i*131+j*977,b=!i&&!j?0:(Math.sin(t*(1.5+R(id)*3)+R(id,3)*9)>0?1:0);toggle(960+i*sx,540+j*sy,b,z,f*(i||j?sm(t,30.8,31.6):1),z>.4?1:0)}}
  else add(()=>{for(let j=-ny;j<=ny;j++)for(let i=-nx;i<=nx;i++){const id=i*131+j*977,b=Math.sin(t*(1.5+R(id)*3)+R(id,3)*9)>0;const x=960+i*sx,y=540+j*sy;
    g.fillStyle=rgb(b?AMB:[60,82,130],f*(b?.95:.6));g.fillRect(x-215*z,y-60*z,430*z,120*z)}})}}

/* C 数据粒子：信、照片、轨道、窗口 */
const N=3000,seg=(a,b,u)=>[mix(a[0],b[0],u),mix(a[1],b[1],u)];
const poly=(P,u)=>{const n=P.length-1,k=Math.min(n-1,Math.floor(u*n));return seg(P[k],P[k+1],u*n-k)};
const S={
 env(i){const u=R(i,1),r=R(i,2);let p;if(r<.42)p=poly([[-1,-.62],[1,-.62],[1,.62],[-1,.62],[-1,-.62]],u);else if(r<.64)p=poly([[-1,-.62],[0,.12],[1,-.62]],u);else if(r<.76)p=u<.5?seg([-1,.62],[-.28,-.08],u*2):seg([1,.62],[.28,-.08],u*2-1);else p=[u*2-1,R(i,3)*1.24-.62];return[p[0]*1.05,p[1]*.95,(R(i,4)-.5)*.1]},
 pho(i){const u=R(i,1),r=R(i,2);let p;if(r<.3)p=poly([[-1,-.68],[1,-.68],[1,.68],[-1,.68],[-1,-.68]],u);else if(r<.42){const a=u*TAU,q=Math.sqrt(R(i,3))*.15;p=[.5+Math.cos(a)*q,-.34+Math.sin(a)*q]}else{const x=u*1.9-.95,h=Math.max(.62-Math.abs(x+.35)*1.05,.42-Math.abs(x-.42)*.8,.06);p=[x,.62-R(i,3)**.6*h*1.15]}return[p[0],p[1],(R(i,4)-.5)*.1]},
 orb(i){const r=R(i,2);if(r<.62){const z=R(i,1)*2-1,a=R(i,3)*TAU,q=Math.sqrt(1-z*z)*.46;return[Math.cos(a)*q,z*.46,Math.sin(a)*q]}const a=R(i,1)*TAU,e=r<.95?0:.02;return[Math.cos(a)*1.12,Math.sin(a)*.3+(R(i,5)-.5)*.012+e,Math.sin(a)*1.05]},
 que(i){const r=R(i,2),u=R(i,1);if(r<.34){const w=[[.52,-.62],[1.12,-.62],[1.12,.2],[.52,.2],[.52,-.62]];const p=r<.22?poly(w,u):r<.28?seg([.82,-.62],[.82,.2],u):seg([.42,.24],[1.22,.24],u);return[p[0],p[1],0]}
  if(r<.42)return[u*2.5-1.25,.66,(R(i,3)-.5)*.3];const k=Math.floor(R(i,3)*8),x=.28-k*.2,h=.86+R(k,9)*.2,a=u*TAU,b=R(i,4);
  if(b<.3){const q=Math.sqrt(R(i,5))*.055;return[x+Math.cos(a)*q,.64-.72*h+Math.sin(a)*q,0]}const v=R(i,5),wd=v<.12?.045+v*.25:.072-v*.012;return[x+(u*2-1)*wd,.64-.61*h+v*.61*h,0]}};
const PT=[['env',36.2,42],['pho',42,46.7],['orb',46.7,51.2],['que',51.2,57.6]];
let one,zero;function bits(){one=mk(32,32);zero=mk(32,32);for(const[c,f]of[[one,z=>{z.moveTo(16,6);z.lineTo(16,26)}],[zero,z=>z.arc(16,16,8,0,TAU)]]){const z=c.getContext('2d');z.strokeStyle='#fff';z.lineWidth=4;z.lineCap='round';z.shadowColor='#fff';z.shadowBlur=4;z.beginPath();f(z);z.stroke()}}
const tint={};function tb(k,c){const id=k+c.join();if(!tint[id]){const s=tint[id]=mk(32,32),z=s.getContext('2d');z.drawImage(k?one:zero,0,0);z.globalCompositeOperation='source-in';z.fillStyle=rgb(c);z.fillRect(0,0,32,32)}return tint[id]}
function sceneC(t,al){const yaw=Math.sin((t-34)*.27)*.42,cy=Math.cos(yaw),sy=Math.sin(yaw);
 add(()=>{for(let i=0;i<N;i++){const d=R(i,7)*.9;let p=[(R(i,11)-.5)*3.6,(R(i,12)-.5)*2,(R(i,13)-.5)*1.6];
  PT.forEach(([n,a])=>{const e=io(t,a-1.3+d*.8,a+d*.8);if(e>0){let q=S[n](i);if(n=='orb'){const an=t*.5,c=Math.cos(an),s=Math.sin(an);q=[q[0]*c-q[2]*s,q[1],q[0]*s+q[2]*c]}
   const b=Math.sin(e*Math.PI)*.5;p=[mix(p[0],q[0],e)+Math.sin(i)*b,mix(p[1],q[1],e)+Math.cos(i*1.7)*b*.7,mix(p[2],q[2],e)+Math.sin(i*2.3)*b]}});
  const x=p[0]*cy-p[2]*sy,z=p[0]*sy+p[2]*cy,k=1.9/(2.6+z),sz=(9+R(i,8)*9)*k*1.35,warm=R(i,9)<.3;
  g.globalAlpha=cl(al*(.45+.55*Math.sin(t*2+i))*cl(1.25-z*.5)+.12*al);g.drawImage(tb(i%2,warm?AMB:ICE),960+x*560*k-sz/2,540+p[1]*560*k-sz/2,sz,sz)}g.globalAlpha=1;
  if(t>47.4&&t<51){const a=t*1.1,yy=Math.sin(a)*.3,k=1.9/(2.6+Math.sin(a)*1.05);glow(960+Math.cos(a)*1.12*560*k,540+yy*560*k,46,AMB,win(t,47.4,51))}})}

/* D 礼堂 → 灯海 */
function sceneD(t,al){const rise=io(t,66.8,72.5),camY=mix(1.7,5.4,rise),camZ=mix(-2.3,-4.6,rise),pitch=mix(.46,.40,rise),cp=Math.cos(pitch),sp=Math.sin(pitch),dr=(t-58)*.05;
 const pj=(x,z)=>{const Z=z-camZ,Y=camY,yy=Y*cp-Z*sp,zz=Y*sp+Z*cp;return zz<.2?null:[960+x/zz*1050,mix(560,500,rise)+yy/zz*1050,zz]};
 add(()=>{for(let r=0;r<13;r++)for(let i=0;i<=44;i++){const a=mix(-.92,.92,i/44),q=2.2+r*.42,p=pj(Math.sin(a+dr*.05)*q,Math.cos(a)*q-1.2);if(!p)continue;const id=r*50+i,on=R(id,4)<.3,o=on?sm(t,59+R(id)*5,59.6+R(id)*5):0,s=58/p[2]*.5;
   g.strokeStyle=rgb([70,96,150],.55*al);g.lineWidth=1.4;g.beginPath();g.arc(p[0],p[1],s*1.1,Math.PI,TAU);g.lineTo(p[0]+s*1.1,p[1]+s);g.moveTo(p[0]-s*1.1,p[1]);g.lineTo(p[0]-s*1.1,p[1]+s);g.stroke();
   if(o>0||rise>0){const b=Math.max(o,rise);glow(p[0],p[1]-s*.4,s*3.2,AMB,.85*b*al)}}
  if(rise>0)for(let i=0;i<7000;i++){const z=-2.6+Math.pow(R(i,1),1.7)*55,x=(R(i,2)-.5)*(12+Math.max(0,z)*2.1),q=Math.hypot(x,z-3);if(q<3.2&&z<6.6&&Math.abs(x)<z*.95)continue;const p=pj(x,z);if(!p||p[0]<-20||p[0]>1940||p[1]<110)continue;
   const o=sm(t,67.6+q*.105+R(i,3)*.6,68.4+q*.105+R(i,3)*.6);if(o<=0)continue;const cl1=R(i,4)<.6?AMB:R(i,4)<.85?WRM:CYA;glow(p[0],p[1],Math.max(5,74/p[2]*(.5+R(i,5))),cl1,al*o*(.8+.3*Math.sin(t*2.4+i)))}
  if(rise>.3)for(let i=0;i<60;i++){const u=((t*.35+R(i))%1),x0=(R(i,2)-.5)*26,x1=(R(i,3)-.5)*26,z0=5+R(i,4)*20,z1=5+R(i,5)*20,a=pj(x0,z0),b=pj(x1,z1);if(!a||!b)continue;const h=70+R(i,6)*120,x=mix(a[0],b[0],u),y=mix(a[1],b[1],u)-Math.sin(u*Math.PI)*h;
   g.strokeStyle=rgb(CYA,.13*al*sm(t,71,73));g.lineWidth=1.3;g.beginPath();g.moveTo(a[0],a[1]);g.quadraticCurveTo((a[0]+b[0])/2,(a[1]+b[1])/2-h*2,b[0],b[1]);g.stroke();glow(x,y,9,[220,255,250],.9*al*sm(t,71,73)*Math.sin(u*Math.PI))}})}

/* E 一个圆的六次变身 */
const E0=80,EL=6.3,CE=[AMB,[255,206,130],CYA,GRN,BLU,WRM],LB=['算盘','纸带','联网','感知','汇流','智能'];
const F=[
 (t,u)=>{for(let d=2;d>=0;d--)for(let i=-6;i<=6;i++){if(d&&i%2)continue;const s=[1,.6,.4][d],x=960+i*170*(d?1.25*s:1)+(u-3)*[0,5,8][d],a=[1,.35,.18][d];ln(x,60,x,1020,5*s,[120,84,46],a);
   const V=k=>Math.floor(R(i*3+d*50,k)*5.99),U=k=>R(i*5+d*50,k)<.5?0:1,k1=io(u,.9+R(i,31)*1.6,1.2+R(i,31)*1.6),k2=io(u,3.3+R(i,32)*1.6,3.6+R(i,32)*1.6),mid=!d&&!i;
   for(let j=0;j<7;j++){const lo=j-2,on=k=>j<2?(U(k)>j?1:0):(mid?(lo<1?1:0):(lo<V(k)?1:0)),e=mix(mix(on(1),on(2),k1),on(3),k2);let y=j<2?378-j*74-(1-e)*62:492+lo*74+(1-e)*64+(mid?48:0);if(d)y=540+(y-540)*(s*.6+.4)+d*9;
    const w=72*s,h=35*s,q=g.createRadialGradient(x-w*.3,y-h*.5,2,x,y,w);q.addColorStop(0,rgb([255,214,150],a));q.addColorStop(.35,rgb([196,112,44],a));q.addColorStop(1,rgb([48,20,8],a));g.fillStyle=q;g.beginPath();g.ellipse(x,y,w,h,0,0,TAU);g.fill()}}
  g.fillStyle='rgba(66,38,18,.96)';g.fillRect(0,420,W,34);g.fillStyle='rgba(255,196,120,.35)';g.fillRect(0,420,W,2)},
 (t,u)=>{g.save();g.translate(960,540);g.rotate(-.09);const off=(u*150)%92;for(const[y,s,a]of[[-330,.55,.35],[330,.55,.35],[0,1,1]]){const h=330*s;g.fillStyle=`rgba(${92*a+16|0},${68*a+11|0},${38*a+7|0},1)`;g.fillRect(-1200,y-h/2,2400,h);g.fillStyle=rgb([255,220,160],.25*a);g.fillRect(-1200,y-h/2,2400,2);
   for(let i=-14;i<=14;i++)for(let k=0;k<5;k++){const id=i-Math.floor(u*150/92),on=R(id*7+k,s*10)>.45,x=i*92*s+off*s,yy=y+(k-2)*60*s;if(s==1&&Math.hypot(x,yy)<88)continue;if(on){g.fillStyle=rgb([255,238,200],.95*a);g.beginPath();g.arc(x,yy,19*s,0,TAU);g.fill();if(a==1)add(()=>{glow(x,yy,66,AMB,.36)})}}}g.restore();
  add(()=>{for(let i=0;i<7;i++){const x=960+(i-3)*250+Math.sin(u*.6+i)*50,q=g.createLinearGradient(x,540,x+160,1080);q.addColorStop(0,rgb(AMB,.13));q.addColorStop(1,rgb(AMB,0));g.fillStyle=q;g.beginPath();g.moveTo(x-14,540);g.lineTo(x+14,540);g.lineTo(x+290,1080);g.lineTo(x+60,1080);g.fill()}})},
 (t,u)=>add(()=>{for(let i=0;i<150;i++){const a=R(i)*TAU,q=.6+R(i,1)*1.7,c=R(i,5)<.2?ICE:CYA;const P=z=>{const k=1/z;return[960+Math.cos(a+z*.05)*q*520*k,540+Math.sin(a+z*.05)*q*430*k]};const f=P(9),n=P(.5);ln(f[0],f[1],n[0],n[1],1,c,.13);
   const h=9-((u*4.6*(.6+R(i,2))+R(i,3)*9)%8.6),b=P(h),e=P(h+.55+R(i,4)*.7);ln(b[0],b[1],e[0],e[1],Math.min(7,2.6/h+1),c,.85*cl((9-h)/3));glow(b[0],b[1],16/h+5,[225,255,250],.8*cl((9-h)/3))}}),
 (t,u)=>{for(let i=0;i<9;i++){const w=210+i*78,h=150+i*62,a=sm(u,.3+i*.16,1+i*.16);g.strokeStyle=rgb(cm(GRN,[210,255,215],R(i)),.85*a);g.lineWidth=7;rr(960-w/2,540-h/2,w,h,30+i*4);g.setLineDash([(w+h)*2*a,9999]);g.stroke()}g.setLineDash([]);
  ln(960,540,1065,540,6,GRN,1);g.fillStyle='rgba(10,30,18,1)';rr(884,464,152,152,16);g.fill();g.strokeStyle=rgb(GRN);g.lineWidth=4;g.stroke();for(let i=0;i<6;i++)for(const s of[-1,1]){ln(960+s*78,484+i*22,960+s*96,484+i*22,4,GRN,.8)}
  add(()=>{for(let i=0;i<7;i++){const p=((u*.42+i/7)%1);ring(960,540,120+p*1080,3+5*(1-p),GRN,(1-p)*.5*sm(u,1.4,2.2))}for(let i=0;i<26;i++){const a=R(i)*TAU,d=430+R(i,1)*520,x=960+Math.cos(a)*d,y=540+Math.sin(a)*d*.62,p=((u*.42)%(1/7))*7,h=Math.abs(((d-120)/1080*7-p)%1);glow(x,y,26,GRN,.25+.75*Math.exp(-h*7)*sm(u,1.6,2.4));ring(x,y,7,2,[220,255,225],.8)}})},
 (t,u)=>{add(()=>{for(let j=0;j<46;j++)for(let i=-48;i<=48;i++){const z=1.1+j*.17,x=i*.13*(1+j*.012),q=Math.hypot(x,(z-3.2)*1.0);let h=.05*Math.sin(x*2+t)*Math.cos(z*2-t*.8);for(const[a,A]of[[1.0,.34],[3.1,.26]]){const w=(u-a)*1.75-q;if(u>a&&w>0)h+=A*Math.sin(w*7)*Math.exp(-w*1.3)*Math.exp(-q*.35)}
   const k=1/z,X=960+x*k*1000,Y=365+(1.72-h)*k*560*1.02;if(X<0||X>W)continue;glow(X,Y-70,Math.max(6,19*k)*(1+cl(h*5,0,1.4)),h>.05?[205,232,255]:BLU,cl(.62+h*4,.3,1)*cl(1.3-j*.016))}});},
 (t,u)=>{const n=74,P=[];for(let i=0;i<n;i++){const z=i?R(i,1)*2-1:0,a=R(i,2)*TAU+u*.22,q=i?(.55+R(i,3)*.65):0,s=Math.sqrt(1-z*z)*q,x=Math.cos(a)*s*1.6,y=z*q*.85,d=Math.sin(a)*s,k=2.4/(2.6+d);P.push([960+x*470*k,540+y*470*k,k])}
  add(()=>{for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){const d=Math.hypot(P[i][0]-P[j][0],P[i][1]-P[j][1]);if(d>(i?175:400)||(!i&&j%3))continue;const o=sm(u,.2+R(i*n+j)*1.6,.9+R(i*n+j)*1.6);ln(P[i][0],P[i][1],mix(P[i][0],P[j][0],o),mix(P[i][1],P[j][1],o),1.4,cm(BLU,WRM,R(i,6)),.42*o);const p=(u*.8+R(i*n+j,3))%1;if(R(i,j)>.5)glow(mix(P[i][0],P[j][0],p),mix(P[i][1],P[j][1],p),11,WRM,o*Math.sin(p*Math.PI))}
   for(let i=1;i<n;i++){const b=.5+.5*Math.sin(u*3+i*1.9);glow(P[i][0],P[i][1],34*P[i][2],cm(BLU,WRM,R(i,6)),.4+.5*b);ring(P[i][0],P[i][1],6*P[i][2],2,[235,242,255],.9)}})}];
function sceneE(t){const e=t-E0;let n=cl(Math.floor(e/EL),0,5);bg(cm(CE[n],NIGHT,.88),NIGHT);
 for(const i of[n,n+1]){const u=e-i*EL;if(i>5||u<-.55)continue;const inn=out(u,-.55,.5),ex=i<5?cl((u-(EL-.75))/.75):0,z=mix(.55,1,inn)*(1+.035*Math.max(0,u))*Math.pow(9,ex*ex*ex),a=sm(u,-.55,.2)*(1-sm(ex,.45,1))*(i==5?1-sm(t,117,118.3):1);if(a<=.004)continue;
  const L=layer;const m=g;L.g.setTransform(1,0,0,1,0,0);L.g.globalCompositeOperation='source-over';L.g.fillStyle='#000';L.g.fillRect(0,0,W,H);L.g.translate(960,540);L.g.scale(z,z);L.g.translate(-960,-540);g=L.g;F[i](t,Math.max(0,u));g=m;g.save();g.globalAlpha=a;g.globalCompositeOperation='lighter';g.drawImage(L.c,0,0);g.restore()}
 const p=(e%EL)/EL,c=cm(CE[n],CE[Math.min(5,n+1)],sm(p,.9,1)),pu=1+.05*Math.sin(t*4);add(()=>{glow(960,540,210*pu,c,.5);ring(960,540,46,9,cm(c,[255,255,255],.55),1)});
}
let layer;

/* F 一零 */
function sceneF(t){const a=sm(t,117.6,118.6),e=1-sm(t,131.3,132.3);bg([9,20,44],NIGHT);const d=io(t,122.3,123.7),lg=io(t,126.6,127.9);
 add(()=>{for(let i=0;i<130;i++){const p=(t*.03*(1+R(i,3))+R(i,1))%1;glow(R(i)*W,H*(1-p),2.5+R(i,2)*5,BLU,.5*Math.sin(p*Math.PI)*a*e)}});
 const m=a*(1-lg),cx=mix(960,1085,d);add(()=>{glow(cx,540,mix(210,300,d),CYA,.34*m);ring(cx,540,mix(46,78,d),mix(9,13,d),[215,240,255],m*1);if(d>0){const x=mix(960,760,d);for(const[w,q]of[[34,.08],[13,1]])ln(x,540,x+170*d,540,w,[215,240,255],m*q*d)}});
 if(lg>0){add(()=>{glow(960,490,760,[90,150,235],.34*lg*e);glow(960,490,330,[235,244,255],.55*lg*e)});g.globalAlpha=lg*e;const w=430*mix(.92,1,lg),h=w*.657;g.drawImage(logo,960-w/2,480-h/2,w,h);g.globalAlpha=1;txt('北京一零科技有限公司',960,735,40,sm(t,127.7,128.6)*e,[232,241,255],'center',8)}}

/* G/H 海、船、日出、片名 */
function sceneG(t){const s=sm(t,134,154),hz=590,k0=sm(t,131.6,133.2),top=cm([4,8,20],[24,40,84],s),low=cm([10,20,44],[232,128,70],s);let q=g.createLinearGradient(0,100,0,hz);q.addColorStop(0,rgb(top));q.addColorStop(.62,rgb(cm(top,[126,74,92],s*.75)));q.addColorStop(1,rgb(low));g.fillStyle=q;g.fillRect(0,0,W,hz+4);
 const sy=mix(hz+105,512,out(t,137,162)),sx=1180,sr=84;add(()=>{for(let i=0;i<130;i++)glow(R(i)*W,120+R(i,1)*400,1.6+R(i,2)*2.6,ICE,(1-s)*(.3+.6*R(i,3)))});
 g.save();g.beginPath();g.rect(0,0,W,hz);g.clip();add(()=>{glow(sx,sy,900,[255,140,70],.5*s);glow(sx,sy,330,[255,190,120],.75*sm(t,137,146))});g.fillStyle=rgb([255,236,204],sm(t,137,142));g.beginPath();g.arc(sx,sy,sr,0,TAU);g.fill();g.restore();
 for(let j=0;j<64;j++){const p=j/63,z=Math.pow(p,1.9),y=hz+z*500,A=1+z*30,b=cm(cm([5,10,24],[40,38,62],s),[3,8,20],p);g.fillStyle=rgb(b);g.beginPath();g.moveTo(0,H);const Y=x=>y+A*(.6*Math.sin(x*(.021-.016*p)+t*1.0+j*1.7)+.4*Math.sin(x*(.05-.041*p)-t*1.5+j*2.9));for(let x=0;x<=W;x+=24)g.lineTo(x,Y(x));g.lineTo(W,H);g.fill();
  add(()=>{for(let i=0;i<30;i++){const id=j*40+i,sp=30+z*330,x=sx+(R(id)-.5)*2*sp+Math.sin(t*.8+id)*12,f=Math.pow(cl(Math.sin(t*(1.4+R(id,2)*2)+id)),3),w=(5+z*64)*(.4+R(id,3));if(f>.03)ln(x-w/2,Y(x),x+w/2,Y(x),1.2+z*3,[255,196,128],f*s*.85)}
   for(let i=0;i<7;i++){const id=j*9+i+7000,x=R(id)*W,f=Math.pow(cl(Math.sin(t*.9+id)),4);ln(x-(10+z*60)/2,Y(x),x+(10+z*60)/2,Y(x),1,ICE,f*.3)}});
  if(j==17){const bx=mix(560,905,cl((t-132)/36)),by=Y(bx)+5,sc=1.12,ro=Math.sin(t*1.1)*.035,op=io(t,139.5,143.5);g.save();g.translate(bx,by);g.rotate(ro);g.scale(sc,sc);g.fillStyle='rgb(5,9,20)';g.beginPath();g.moveTo(-46,-13);g.quadraticCurveTo(0,-6,54,-17);g.quadraticCurveTo(38,6,20,7);g.lineTo(-30,7);g.quadraticCurveTo(-42,2,-46,-13);g.fill();g.strokeStyle=rgb(ICE,.5*(1-s)+.12);g.lineWidth=1.6;g.beginPath();g.moveTo(-46,-13);g.quadraticCurveTo(0,-6,54,-17);g.stroke();ln(0,-12,0,-150,2.6,cm([70,86,124],[14,20,38],s),1);add(()=>{glow(-22,-24,70,AMB,.75*(1-s*.8));glow(-22,-24,12,WRM,1-s*.5)});
   const f=op*(1+.05*Math.sin(t*1.7)),sg=g.createLinearGradient(0,0,80,0);sg.addColorStop(0,rgb(cm([44,60,100],[206,150,116],s)));sg.addColorStop(1,rgb(cm([84,110,165],[255,222,178],s)));g.fillStyle=sg;if(op>.01){g.beginPath();g.moveTo(3,-146);g.quadraticCurveTo(76*f,-84,58*f+3,-26);g.lineTo(3,-24);g.fill();g.globalAlpha=.8;g.beginPath();g.moveTo(-3,-132);g.quadraticCurveTo(-26*f,-74,-40*f-3,-24);g.lineTo(-3,-26);g.fill()}g.restore()}}
 if(k0<1){add(()=>ln(960-960*k0,hz,960+960*k0,hz,3,ICE,(1-sm(t,133,134))));g.fillStyle=rgb([2,4,10],1-k0);g.fillRect(0,0,W,hz-3);g.fillRect(0,hz+3,W,H)}
 const T=sm(t,152,154),z=io(t,150.8,152.8);if(z>0){g.fillStyle=rgb([4,8,22],.36*T);g.fillRect(0,0,W,H);
  const y=mix(hz,262,z),hw=mix(960,82,z);if(t<153.4)add(()=>ln(660-hw+300*(1-z),y,660+hw+300*(1-z),y,mix(3,13,z),[255,240,218],(1-sm(t,152.8,153.3))*sm(t,150.8,151.3)));
  txt('一',660,262,180,sm(t,152.7,153.2),[255,246,230]);txt('与',960,262,112,sm(t,153.1,154.1),[255,246,230]);txt('零',1260,262,180,sm(t,153.6,154.6),[255,246,230]);txt('中国数字时代与一家科技公司的航程',960,394,36,sm(t,155,156.2),[255,240,222],'center',9)}}
/* —— 按旁白对时 —— */
const ROWS=EP.scenes.flatMap(s=>s.say);
function Q(s,k=0){let n=0;for(const[a,b,x]of ROWS){const i=x.indexOf(s);if(i>=0&&n++==k)return a+(b-a)*i/x.length}throw Error('旁白里找不到：'+s)}
const CAP=[];for(const[a,b,x]of ROWS){const p=[];for(const c of x.match(/[^，；：。？！]+[，；：。？！”》]*/g)||[x]){const l=p.length-1;if(l>=0&&(p[l]+c).length<=17)p[l]+=c;else p.push(c)}let n=0;for(const c of p){const s=a+(b-a)*n/x.length;n+=c.length;CAP.push([s-.08,a+(b-a)*n/x.length+(n>=x.length?.3:0),c.replace(/[，；]$/,'')])}}
CAP.forEach((c,i)=>{const q=CAP[i+1];if(q&&c[1]>q[0])c[1]=q[0]});                 // 前一条先退完，后一条再进，不叠字
const SPLIT=location.search.includes('nocap');
function layerOf(){const c=mk(W,H);return{c,g:c.getContext('2d',{alpha:false})}}
let L2;
function on(L,f){const m=g;L.g.setTransform(1,0,0,1,0,0);L.g.globalAlpha=1;L.g.globalCompositeOperation='source-over';L.g.setLineDash([]);L.g.fillStyle='#000';L.g.fillRect(0,0,W,H);g=L.g;f();g=m}
/* shots：[[起点, 画法(t, 已过秒数, 本镜时长)], …]，镜头间 .7 秒叠化 */
function shots(t,end,S,x=.7){S.sort((a,b)=>a[0]-b[0]);let i=0;while(i<S.length-1&&t>=S[i+1][0])i++;const go=k=>{g.save();S[k][1](t,t-S[k][0],(S[k+1]?S[k+1][0]:end)-S[k][0]);g.restore();g.setLineDash([]);g.globalAlpha=1;g.globalCompositeOperation='source-over'};
 const u=t-S[i][0];if(i&&u<x){go(i-1);on(L2,()=>go(i));g.globalAlpha=sm(u,0,x);g.drawImage(L2.c,0,0);g.globalAlpha=1}else go(i)}
const cam=(z,x=960,y=540,r=0)=>{g.translate(960,540);g.scale(z,z);if(r)g.rotate(r);g.translate(-x,-y)};
const box=(x,y,w,h,r,c,a=1,lw=3,fill=0)=>{if(a<=0)return;rr(x,y,w,h,r);if(fill){g.fillStyle=rgb(c,fill*a);g.fill()}g.strokeStyle=rgb(c,cl(a));g.lineWidth=lw;g.stroke()};
const path=(P,w,c,a=1,p=1)=>{if(a<=0||p<=0)return;g.strokeStyle=rgb(c,cl(a));g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();const n=(P.length-1)*p;P.forEach(([x,y],i)=>{if(i<=n)i?g.lineTo(x,y):g.moveTo(x,y);else if(i-1<n){const q=P[i-1],u=n-i+1;g.lineTo(mix(q[0],x,u),mix(q[1],y,u))}});g.stroke()};
const man=(x,y,s,c,a=1,w=3)=>{ring(x,y-s*1.45,s*.42,w,c,a);if(a>0){g.strokeStyle=rgb(c,cl(a));g.lineWidth=w;g.beginPath();g.arc(x,y,s*.85,Math.PI,TAU);g.stroke()}};
const dust=(t,c,n=70,a=.5)=>add(()=>{for(let i=0;i<n;i++){const p=(t*.02*(1+R(i,3))+R(i,1))%1;glow(R(i)*W,H*(1-p),2+R(i,2)*5,c,a*Math.sin(p*Math.PI))}});
const lamp=(x,y,r,k,c=AMB,a=1)=>{if(k>.01)add(()=>{glow(x,y,r*4.2,c,.55*k*a);glow(x,y,r*1.5,[255,240,210],.8*k*a)});ring(x,y,r,Math.max(2,r*.07),cm([92,104,136],[255,226,180],k),a);path([[x-r*.3,y+r*.25],[x-r*.16,y-r*.2],[x,y+r*.12],[x+r*.16,y-r*.2],[x+r*.3,y+r*.25]],Math.max(1.5,r*.05),cm([92,104,136],[255,246,226],k),a)};
let noise,small,sg;
function film(draw,ready0){const logo2=window.logo;
 function prep(){bits();layer=layerOf();L2=layerOf();small=mk(320,180);sg=small.getContext('2d',{alpha:false});noise=mk(512,512);const z=noise.getContext('2d'),d=z.createImageData(512,512);let s=7;for(let i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;const v=(s>>16)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=12}z.putImageData(d,0,0)}
 function frame(f,n){const t=f/FPS;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.setLineDash([]);g.fillStyle='#000';g.fillRect(0,0,W,H);
  let k=EP.scenes.findIndex(s=>t<s.b);if(k<0)k=EP.scenes.length-1;const S=EP.scenes[k];g.save();const fx=draw[k](t,t-S.a,S)||{};g.restore();g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.setLineDash([]);
  sg.filter='blur(5px)';sg.drawImage(cv,0,0,320,180);sg.filter='none';g.save();g.globalCompositeOperation='lighter';g.globalAlpha=fx.bloom??.36;g.drawImage(small,0,0,W,H);g.restore();
  const v=g.createRadialGradient(960,540,520,960,540,1180);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.6)');g.fillStyle=v;g.fillRect(0,0,W,H);
  g.save();g.globalCompositeOperation='overlay';const ox=-(R(n,1)*512|0),oy=-(R(n,2)*512|0);for(let y=oy;y<H;y+=512)for(let x=ox;x<W;x+=512)g.drawImage(noise,x,y);g.restore();
  const fd=Math.max(1-sm(t,S.a,S.a+.9),sm(t,S.b-.9,S.b));if(fd>0){g.fillStyle=`rgba(0,0,0,${fd})`;g.fillRect(0,0,W,H)}
  g.fillStyle='#000';g.fillRect(0,0,W,138);g.fillRect(0,942,W,138);
  const near=CAP.some(([a,b,c])=>a<S.a+6.5&&b>S.a+.8&&150+S.name.length*36+36>960-c.length*22.5);txt(S.name,150,near?966:1008,near?26:30,win(t,S.a+.8,S.a+6.5,.6,.6)*(k?1:0),cm(AMB,[255,255,255],.45),'left',6);
  if(S.note)txt('情景再现',1790,1008,26,win(t,Math.max(S.a+.8,8.6),S.b-.8,.6,.6)*(CAP.some(([a,b,s])=>s.length>33&&t>a-.3&&t<b+.3)?0:1),[150,160,180],'right',4);if(t<9)txt('AI 配音　图形演示',1790,1008,26,win(t,1,8.5,.6,.6),[150,160,180],'right',4);
  {const e=win(t,DUR-7,DUR-.6,.6,.6);txt('旁白与采访由 AI 合成',150,992,22,e,[150,160,180],'left',3);txt('音乐 Nihilore · CC BY 4.0',150,1026,20,e,[150,160,180],'left',1)}
  for(const[a,b,s]of CAP)if(t>a-.1&&t<b+.1)txt(s,960,1008,42,win(t,a,b,.12,.12),[240,244,250],'center',3)}
 const ready=Promise.all([logo.decode(),document.fonts.ready]).then(prep);
 if(new URLSearchParams(location.search).get('cinetic')==='render')window.cinetic={canvas:cv,fps:FPS,frames:DUR*FPS,cuts:[],ready,draw:frame};
 else ready.then(()=>{const o=(+new URLSearchParams(location.search).get('t')||0)*1000,s=performance.now()-o;(function p(){const f=((performance.now()-s)/1000*FPS)%(DUR*FPS);frame(f,f|0);requestAnimationFrame(p)})()})}
const logo=new Image();logo.src='logo.svg';
