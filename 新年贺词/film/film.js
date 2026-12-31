// 北京一零科技有限公司 2027 新年贺词。所有画面由帧号决定，可任意跳帧渲染。
const W=1920,H=1080,FPS=30,DUR=180,cv=document.getElementById('c');let g=cv.getContext('2d',{alpha:false});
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

let one,zero;function bits(){one=mk(32,32);zero=mk(32,32);for(const[c,f]of[[one,z=>{z.moveTo(16,6);z.lineTo(16,26)}],[zero,z=>z.arc(16,16,8,0,TAU)]]){const z=c.getContext('2d');z.strokeStyle='#fff';z.lineWidth=4;z.lineCap='round';z.shadowColor='#fff';z.shadowBlur=4;z.beginPath();f(z);z.stroke()}}
const tint={};function tb(k,c){const id=k+c.join();if(!tint[id]){const s=tint[id]=mk(32,32),z=s.getContext('2d');z.drawImage(k?one:zero,0,0);z.globalCompositeOperation='source-in';z.fillStyle=rgb(c);z.fillRect(0,0,32,32)}return tint[id]}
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
const RED=[214,48,40],GOLD=[255,200,104],DARK=[16,4,8],WINE=[74,12,18];
/* 烟花：全部由起爆时刻推算 */
function fire(t,t0,x,y,c,r=260,n=90){const u=t-t0;if(u<-.9||u>2.6)return;add(()=>{if(u<0){const p=1+u/.9;glow(x,mix(942,y,out(p,0,1)),10,c,.9);return}
 glow(x,y,r*1.5,c,.5*Math.exp(-u*5));for(let i=0;i<n;i++){const z=R(i,t0)*2-1,a=R(i,t0+3)*TAU,q=Math.sqrt(1-z*z)*(.75+.25*R(i,t0+5)),d=r*(1-Math.exp(-u*2.3)),px=x+Math.cos(a)*q*d,py=y+z*d+46*u*u,f=cl(1-u/2.4);
  const d2=r*(1-Math.exp(-Math.max(0,u-.09)*2.3));ln(x+Math.cos(a)*q*d2,y+z*d2+46*Math.max(0,u-.09)**2,px,py,2,c,f*.7);glow(px,py,6+3*R(i),i%4?c:[255,250,235],f*(.6+.4*Math.sin(u*22+i)))}})}
const BL=[];for(let i=0,x=-40;x<1960;i++){const w=60+R(i,40)*95;BL.push([x,w,120+R(i,41)*300,i]);x+=w+5}
function city(t,lit,al=1){for(const L of[0,1])for(const[x,w,h0,i]of BL){const h=L?h0*.72:h0*1.15,X=L?x+30:x,top=942-h;g.fillStyle=rgb(L?[14,8,18]:[24,12,26],al);g.fillRect(X,top,w,h);
  const nx=Math.floor((w-14)/16),ny=Math.floor((h-16)/22);for(let a=0;a<nx;a++)for(let b=0;b<ny;b++){const id=i*997+a*31+b*7+L*5003;if(R(id)<lit*.62){const o=.35+.65*R(id,2);g.fillStyle=rgb(R(id,3)<.8?[255,196,110]:[255,236,200],al*o*(L?.95:.5));g.fillRect(X+9+a*16,top+10+b*22,8,11)}}}}
/* 数字粒子 2026 → 2027 */
let PA,PB;const NP=2600;function sample(s){const c=mk(1200,420),z=c.getContext('2d');z.font='700 400px '+FONT;z.textAlign='center';z.textBaseline='middle';z.fillStyle='#fff';z.fillText(s,600,220);const d=z.getImageData(0,0,1200,420).data,o=[];for(let y=0;y<420;y+=4)for(let x=0;x<1200;x+=4)if(d[(y*1200+x)*4+3]>128)o.push([x-600,y-210]);const r=[];for(let i=0;i<NP;i++)r.push(o[Math.floor(R(i,61)*o.length)]);return r}
function digits(t,al){add(()=>{for(let i=0;i<NP;i++){const d=R(i,62)*.8,e=out(t,.8+d,3+d),m=io(t,6.6+d*.6,8+d*.6),A=PA[i],B=PB[i],bx=Math.sin(m*Math.PI);
  const x=960+mix((R(i,63)-.5)*2600,mix(A[0],B[0],m)+Math.sin(i*2.1)*230*bx,e),y=430+mix((R(i,64)-.5)*1300,mix(A[1],B[1],m)+Math.cos(i*1.3)*170*bx,e),s=11+R(i,65)*8;
  g.globalAlpha=cl(al*e*(.7+.3*Math.sin(t*3+i)));g.drawImage(tb(i%2,cm(ICE,GOLD,m).map(Math.round).map(v=>v&~7)),x-s/2,y-s/2,s,s)}g.globalAlpha=1})}
function warm(a=1){bg(cm(NIGHT,WINE,a),cm(NIGHT,DARK,a))}
function dust(t,al,c=GOLD){add(()=>{for(let i=0;i<110;i++){const p=(t*.022*(1+R(i,3))+R(i,1))%1;glow(R(i,2)*W+Math.sin(t*.5+i)*20,H*(1-p),2+R(i,4)*6,c,al*.6*Math.sin(p*Math.PI))}})}
/* 肖像：照片原样，仅裁切与缓慢推近 */
function portrait(cx,cy,r,t,a,z){if(a<=0)return;add(()=>{glow(cx,cy,r*2.3,GOLD,.30*a)});g.save();g.globalAlpha=a;g.beginPath();g.arc(cx,cy,r,0,TAU);g.clip();const q=g.createRadialGradient(cx,cy-r*.2,10,cx,cy,r*1.1);q.addColorStop(0,'rgb(122,40,34)');q.addColorStop(1,'rgb(36,8,14)');g.fillStyle=q;g.fillRect(cx-r,cy-r,2*r,2*r);
 const h=r*2.68*z,w=h*.75;g.drawImage(man,cx-w*.507,cy-h*.585,w,h);g.restore();
 const e=out(t,0,2);g.strokeStyle=rgb([255,220,150],a);g.lineWidth=7;g.beginPath();g.arc(cx,cy,r+9,-Math.PI/2,-Math.PI/2+TAU*e);g.stroke();add(()=>{const an=-Math.PI/2+TAU*e+(e>=1?(t-2)*.35:0);glow(cx+Math.cos(an)*(r+9),cy+Math.sin(an)*(r+9),46,GOLD,a)})}
function P1(t){warm();dust(t,1);const a=win(t,21.6,38.4,1,.8),u=t-22;portrait(640,528,300,u,a,1+.0035*u);
 ln(1090,600,1090+470*io(t,24,25.6),600,5,GOLD,a);txt('史本夏',1090,520,100,a*sm(t,24.4,25.6),[255,246,228],'left',14);txt('北京一零科技有限公司　总经理',1092,652,32,a*sm(t,25.2,26.4),[255,214,150],'left',3)}
/* 2026 三件事 */
function P2(t){bg([14,26,50],NIGHT);dust(t,.7,ICE);const K=[[38.4,50],[50,61],[61,72]],k=t<50?0:t<61?1:2,[a0,b0]=K[k],u=t-a0,a=win(t,a0,b0,.7,.6);g.save();g.translate(960,470);const s=mix(.94,1.03,cl(u/11));g.scale(s,s);g.translate(-960,-470);
 if(k==0){[210,160,110].forEach((r,i)=>{ring(960,430,r,18,[60,86,140],.35*a);const p=out(u,.6+i*.35,3.6+i*.35)*[.86,.7,.92][i];g.strokeStyle=rgb([GOLD,CYA,BLU][i],a);g.lineWidth=18;g.lineCap='round';g.beginPath();g.arc(960,430,r,-Math.PI/2,-Math.PI/2+TAU*p);g.stroke()});for(let i=0;i<8;i++){const L=i<4,x=L?340:1330,y=300+(i%4)*86,p=out(u,1+i*.2,2.6+i*.2);ln(x,y,x+250,y,10,[60,86,140],.35*a);ln(x,y,x+250*p*(.5+.5*R(i,8)),y,10,[GOLD,CYA,BLU][i%3],a);ring(x-34,y,11,4,[255,240,210],a*p)}}
 if(k==1){const X=[400,680,960,1240,1520];for(let i=0;i<4;i++){const p=io(u,.7+i*.9,1.6+i*.9);ln(X[i],430,mix(X[i],X[i+1],p),430,6,CYA,a)}X.forEach((x,i)=>{const p=out(u,.4+i*.9,1.2+i*.9);add(()=>glow(x,430,130*p,i==4?GOLD:CYA,.6*a));ring(x,430,46*p,7,i==4?GOLD:[220,255,250],a);if(p>.6){g.strokeStyle=rgb([255,255,255],a);g.lineWidth=6;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(x-17,430);g.lineTo(x-4,444);g.lineTo(x+20,415);g.stroke()}txt(['报名','成绩','志愿','录取','通知'][i],x,530,32,a*p,[225,240,250],'center',4)})}
 if(k==2){const w=1000*out(u,.2,1.4),h=500;g.strokeStyle=rgb([150,190,255],a);g.lineWidth=5;rr(960-w/2,205,w,h,22);g.fillStyle=rgb([12,24,52],.9*a);g.fill();g.stroke();if(u>1){const q=sm(u,1,2)*a;ln(960-w/2,262,960+w/2,262,3,[150,190,255],q*.7);for(let i=0;i<3;i++)ring(500+i*32,234,8,3,[GOLD,CYA,BLU][i],q);g.globalAlpha=q;g.drawImage(logo,800,300,320,210);g.globalAlpha=1;for(let i=0;i<4;i++){const p=out(u,1.6+i*.3,2.6+i*.3);g.fillStyle=rgb(BLU,.26*q*p);rr(500+i*236,562,212,100,12);g.fill();ln(524+i*236,612,524+i*236+120*p,612,6,ICE,q*.8)}}}
 g.restore();txt(['许昌市重点目标管理系统','高中阶段学校招生录取平台','官网全新改版'][k],960,820,58,a*sm(u,.5,1.4),[255,244,224],'center',6)}
/* 十一年 */
const YR=['公司成立','产品过检','五项专利','参与标准','县域平台','智慧磐石','一站一室一中心','市级平台','营商环境','东信数智','驾驶舱','新的起点'];
function P3(t){bg([40,16,24],NIGHT);dust(t,.8);const a=win(t,72,97,.8,.8),c=mix(-.6,11.2,io(t,73.5,93));const pj=i=>{const z=1.15+(i-c)*.62,k=1/Math.max(.25,z);return[960+Math.sin(i*1.05)*387*k*(1-sm(i,8.5,11)),400+300*k,k,z]};
 add(()=>{for(let i=0;i<220;i++){const u=i/20,A=pj(u),B=pj(u+.05);if(A[3]<.3)continue;ln(A[0],A[1],B[0],B[1],Math.min(16,5*A[2]),u<=c+.3?GOLD:[120,80,70],a*cl(A[2]*1.3,.12,.9))}});
 for(let i=11;i>=0;i--){const[x,y,k,z]=pj(i);if(z<.45)continue;const f=a*cl((z-.45)*4)*cl(1.9-z*.35),on=sm(c,i-.5,i);add(()=>glow(x,y,95*k,GOLD,f*(.25+.6*on)));ring(x,y,20*k,5*k,[255,236,200],f);txt(String(2015+i),x,y-74*k,62*k,f,[255,246,228],'center',2);txt(YR[i],x,y-128*k,27*k,f*on,[255,206,140],'center',2)}}
/* 万家灯火 */
function P4(t){const q=g.createLinearGradient(0,138,0,942);q.addColorStop(0,'rgb(10,8,26)');q.addColorStop(1,'rgb(92,38,34)');g.fillStyle=q;g.fillRect(0,0,W,H);dust(t,.6);const l=mix(.05,1,sm(t,97.5,120));g.save();const s=1+.0035*(t-97);g.translate(960,942);g.scale(s,s);g.translate(-960,-942);city(t,l);g.restore();
 add(()=>{for(let i=0;i<26;i++){const p=((t-97)*.028*(.7+R(i,5)*.6)+R(i,6)*.55)-.12;if(p<0||p>1)continue;const x=120+R(i,7)*1680+Math.sin(t*.4+i)*34,y=930-p*860,s=.6+R(i,8)*.8,f=Math.sin(p*Math.PI);glow(x,y,62*s,[255,140,60],.75*f);glow(x,y+4,18*s,[255,230,170],f)}})}
function P6(t){warm();dust(t,1);[[158.5,330,300,GOLD],[160.2,1560,280,RED],[163,1700,420,GOLD],[165.6,240,420,[255,150,90]],[168.6,480,260,GOLD],[169.4,1450,250,RED],[171,960,230,GOLD]].forEach(f=>fire(t,...f,250));
 const a=win(t,156.6,168.4,1,.8);portrait(960,455,262,t-157,a,1.02+.003*(t-157));txt('史本夏　二〇二七年元旦',960,800,38,a*sm(t,159,160.5),[255,220,160],'center',6);
 const b=sm(t,168.6,170)*(1-sm(t,178.4,179.8));if(b>0){add(()=>{glow(960,400,620,[120,170,255],.25*b);glow(960,400,300,[255,248,235],.5*b)});g.globalAlpha=b;g.drawImage(logo,770,270,380,250);g.globalAlpha=1;txt('北京一零科技有限公司',960,610,50,b,[255,248,232],'center',10);txt('一零物联　感知未来',960,700,36,b*sm(t,169.8,171),GOLD,'center',12)}}
const CAP=[[8.6,12.6,'新的一年，到了。'],[27,31,'各位同事，各位伙伴，各位朋友：'],[31.6,35,'大家新年好！'],[35.3,38,'过去的一年，辛苦了。'],
[39.4,44,'2026年，许昌市重点目标管理系统投入建设，'],[44.5,49.2,'让一座城市的大事，件件有着落。'],[50.8,55.4,'高中阶段学校招生录取平台上线，'],[55.8,60.4,'替每一个孩子，守住公平这两个字。'],[61.8,66.2,'公司的官网，也换上了新的面貌。'],[66.6,71.4,'这些成绩，属于每一个埋头做事的人。'],
[73.4,78,'从2015年到今天，一零走过了十一年。'],[78.6,83.4,'这条路，是一行一行代码写出来的，'],[83.9,88.6,'也是一次一次，去到现场走出来的。'],[89.2,95.6,'我们走得不算快，但每一步，都踩在实处。'],
[98.4,103.4,'感谢每一位同事，把责任扛在肩上。'],[104,109.4,'感谢大家的家人，把灯留到了深夜。'],[110,115.6,'感谢每一位客户和伙伴，把信任交给我们。'],[116.4,123.6,'万家灯火里，有你们的一份光。'],
[127.4,132,'2027年，人工智能会走进更多的行业。'],[132.6,137.2,'技术在变，我们要做的事没有变：'],[137.8,142.6,'让数据多跑路，让群众少跑腿。'],[143.2,148.4,'把复杂留给自己，把简单交给用的人。'],[149,154.8,'新的航程，我们一起出发。'],
[158.6,162.8,'祝大家新年快乐，身体健康，'],[163.3,167.6,'阖家幸福，万事顺遂！']];
let noise,small,sg,layer;function prep(){bits();PA=sample('2026');PB=sample('2027');small=mk(320,180);sg=small.getContext('2d',{alpha:false});noise=mk(512,512);const z=noise.getContext('2d'),d=z.createImageData(512,512);let s=7;for(let i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;const v=(s>>16)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=12}z.putImageData(d,0,0)}
const CUT=[21.6,38.4,72,97,126,156.3];
function draw(f,n){const t=f/FPS;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.fillStyle='#000';g.fillRect(0,0,W,H);
 if(t<21.6){warm(sm(t,6.5,9));city(t,.5+.4*sm(t,7,10),1);[[8.1,360,300,GOLD],[8.5,1580,280,RED],[9.6,1240,230,GOLD],[10.4,620,240,[255,150,90]],[12,1700,330,GOLD],[13.4,240,330,RED],[15,1500,250,GOLD],[16.8,420,260,GOLD],[18.4,1640,300,RED]].forEach(f=>fire(t,...f));
  digits(t,1-sm(t,12.6,14));const a=win(t,14,21.2,1,.7);txt('新年贺词',960,410,150,a,[255,240,206],'center',34);ln(960-330*io(t,14.6,16),530,960+330*io(t,14.6,16),530,4,GOLD,a);txt('北京一零科技有限公司　二〇二七',960,596,40,a*sm(t,15.4,16.6),[255,214,150],'center',8)}
 else if(t<38.4)P1(t);else if(t<72)P2(t);else if(t<97)P3(t);else if(t<126)P4(t);else if(t<156.3)sceneG(134+(t-126)*.54);else P6(t);
 sg.filter='blur(5px)';sg.drawImage(cv,0,0,320,180);sg.filter='none';g.save();g.globalCompositeOperation='lighter';const face=win(t,21.6,38.4)+win(t,156.6,168.4);g.globalAlpha=t>126&&t<156.3?.16:face>0?.12:.36;g.drawImage(small,0,0,W,H);g.restore();
 const v=g.createRadialGradient(960,540,560,960,540,1200);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.55)');g.fillStyle=v;g.fillRect(0,0,W,H);
 g.save();g.globalCompositeOperation='overlay';const ox=-(R(n,1)*512|0),oy=-(R(n,2)*512|0);for(let y=oy;y<H;y+=512)for(let x=ox;x<W;x+=512)g.drawImage(noise,x,y);g.restore();
 let fd=Math.max(1-sm(t,0,.8),sm(t,178.6,180));for(const c of CUT)fd=Math.max(fd,1-sm(Math.abs(t-c),0,.45));if(fd>0){g.fillStyle=`rgba(0,0,0,${fd})`;g.fillRect(0,0,W,H)}
 g.fillStyle='#000';g.fillRect(0,0,W,138);g.fillRect(0,942,W,138);for(const[a,b,s]of CAP)txt(s,960,1008,46,win(t,a,b,.35,.35),[255,248,236],'center',3)}
const logo=new Image(),man=new Image();logo.src='logo.svg';man.src='portrait.png';
const ready=Promise.all([logo.decode(),man.decode(),document.fonts.ready]).then(prep);
if(new URLSearchParams(location.search).get('cinetic')==='render')window.cinetic={canvas:cv,fps:FPS,frames:DUR*FPS,cuts:[],ready,draw};
else ready.then(()=>{const s=performance.now();(function p(){const f=((performance.now()-s)/1000*FPS)%(DUR*FPS);draw(f,f|0);requestAnimationFrame(p)})()});
