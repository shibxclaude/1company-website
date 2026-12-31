// 一零科技宣传片渲染器：城市光线追踪 + 光线网络 + HDR 后期。逐帧确定性输出 rgb24。
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <map>
#include <omp.h>
using namespace std; typedef float F;
struct V{F x,y,z;V(F a=0):x(a),y(a),z(a){}V(F a,F b,F c):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline V operator*(V a,F s){return{a.x*s,a.y*s,a.z*s};}
static inline V&operator+=(V&a,V b){a=a+b;return a;}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline F len(V a){return sqrtf(dot(a,a));}
static inline V norm(V a){return a*(1/len(a));}
static inline F cl(F x,F a=0,F b=1){return x<a?a:x>b?b:x;}
static inline F mix(F a,F b,F t){return a+(b-a)*t;} static inline V mix(V a,V b,F t){return a+(b-a)*t;}
static inline F ss(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline F s5(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*x*(x*(x*6-15)+10);}
static inline F eo(F a,F b,F x){x=1-cl((x-a)/(b-a));return 1-x*x*x*x;}
static inline F ei(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*x;}
static inline F fr(F x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static inline F h1(int a,int b=0,int c=0){return (hu(a*73856093u^hu(b*19349663u^hu(c*83492791u+77u)))>>8)*(1.f/16777216);}
static inline F vn(F x,F y){int i=floorf(x),j=floorf(y);F u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
  return mix(mix(h1(i,j),h1(i+1,j),u),mix(h1(i,j+1),h1(i+1,j+1),u),v);}
static F fbm(F x,F y){F s=0,a=.5;for(int i=0;i<4;i++){s+=a*vn(x,y);x=x*2.03f+7;y=y*2.03f+3;a*=.5f;}return s;}
static inline bool bad(F x){unsigned u;memcpy(&u,&x,4);return (u&0x7f800000)==0x7f800000;}static inline void fix(V&c){if(bad(c.x)||bad(c.y)||bad(c.z))c=V(0);}
const F PI=3.14159265f; const V CY(.16f,.62f,1.f), WARM(1.f,.56f,.22f), BLUE(.05f,.22f,.9f);

// ---------- 城市 ----------
const int G=512; struct Cell{F h1,h2,x0,x1,y0,y1,in,lit,seed,tint;int st;}; static Cell C[G][G]; const F HM=15;
static bool road(int i){return (i&3)==3;}
static void city(){for(int i=0;i<G;i++)for(int j=0;j<G;j++){Cell&c=C[i][j];c.h2=c.h1=0;if(road(i)||road(j))continue;
  F x=i-256+.5f,y=j-256+.5f,d2=x*x+y*y,D=exp(-d2/(2*20*20))+.55f*exp(-((x-60)*(x-60)+(y-40)*(y-40))/500)+.5f*exp(-((x+55)*(x+55)+(y-70)*(y-70))/600);
  F r=h1(i,j,1),q=h1(i,j,2);c.h2=.5f+r*1.1f+D*(1.1f+8.2f*q*q*q+1.6f*r);if(h1(i,j,9)<.06f)c.h2=.12f;
  c.h2=min(c.h2,HM-1.2f);F m=.05f+.1f*h1(i,j,3);c.x0=m;c.y0=.05f+.1f*h1(i,j,4);c.x1=1-c.x0;c.y1=1-c.y0;
  c.in=.1f+.12f*h1(i,j,5);c.h1=c.h2>1.6f?c.h2*(.55f+.35f*h1(i,j,6)):c.h2;c.lit=.1f+.42f*h1(i,j,7);c.seed=h1(i,j,8)*1000;c.tint=h1(i,j,10);c.st=(int)(h1(i,j,11)*3);}}
struct Hit{F t;int ax;int i,j,tier;}; // ax 0/1 侧面 2 顶 3 地
static inline bool box(V o,V iv,F x0,F y0,F x1,F y1,F z1,F&t,int&ax){F a=(x0-o.x)*iv.x,b=(x1-o.x)*iv.x,tx=min(a,b),Tx=max(a,b);
  a=(y0-o.y)*iv.y;b=(y1-o.y)*iv.y;F ty=min(a,b),Ty=max(a,b);a=-o.z*iv.z;b=(z1-o.z)*iv.z;F tz=min(a,b),Tz=max(a,b);
  F n=max(tx,max(ty,tz)),f=min(Tx,min(Ty,Tz));if(n>f||n<1e-4f)return false;t=n;ax=n==tx?0:n==ty?1:2;return true;}
static Hit trace(V o,V d,F tmax){Hit h;h.t=tmax;h.ax=-1;V iv(1/(fabsf(d.x)<1e-6f?1e-6f:d.x),1/(fabsf(d.y)<1e-6f?1e-6f:d.y),1/(fabsf(d.z)<1e-6f?1e-6f:d.z));
  F tg=d.z<0?-o.z*iv.z:1e9f;if(tg<h.t){h.t=tg;h.ax=3;}
  F t0=0;if(o.z>HM){if(d.z>=0)return h;t0=(HM-o.z)*iv.z;}
  F px=o.x+d.x*t0+256,py=o.y+d.y*t0+256;int i=floorf(px),j=floorf(py),si=d.x>0?1:-1,sj=d.y>0?1:-1;
  F dx=fabsf(iv.x),dy=fabsf(iv.y),tx=t0+(d.x>0?(i+1-px):(px-i))*dx,ty=t0+(d.y>0?(j+1-py):(py-j))*dy,t=t0;
  for(int k=0;k<420&&t<h.t;k++){F te=min(tx,ty);if((unsigned)i>=G||(unsigned)j>=G){if(t>300)break;}
    else{const Cell&c=C[i][j];F z0=o.z+d.z*t,z1=o.z+d.z*te;if(c.h2>0&&min(z0,z1)<c.h2){F T;int a;F X=i-256,Y=j-256;
      if(box(o,iv,X+c.x0,Y+c.y0,X+c.x1,Y+c.y1,c.h1,T,a)&&T<h.t){h.t=T;h.ax=a;h.i=i;h.j=j;h.tier=0;}
      if(c.h2>c.h1&&box(o,iv,X+c.x0+c.in,Y+c.y0+c.in,X+c.x1-c.in,Y+c.y1-c.in,c.h2,T,a)&&T<h.t){h.t=T;h.ax=a;h.i=i;h.j=j;h.tier=1;}
      if(h.ax>=0&&h.ax<3)return h;}
      if(z1>HM&&d.z>0)break;}
    t=te;if(tx<ty){tx+=dx;i+=si;}else{ty+=dy;j+=sj;}}
  return h;}

// ---------- 场景状态 ----------
struct Cam{V p,f,r,u;F z;};
static Cam look(V p,V t,F fov,F roll){Cam c;c.p=p;c.f=norm(t-p);V r=norm(cross(c.f,V(0,0,1)));V u=cross(r,c.f);c.r=r*cosf(roll)+u*sinf(roll);c.u=u*cosf(roll)-r*sinf(roll);c.z=1/tanf(fov*PI/360);return c;}
enum{WATER,CITY,VOID_};
struct St{int mode=CITY;Cam cam;F dawn=0,fog=.05f,win=1,car=1,expo=1; // win 基础亮窗
  F wR=-1,wAmt=0;V wC;F act=0; // 冲击波半径/强度/中心, 区域内激活
  F beam=0,beamTop=9,ring=0,ripT=-1,ringA=6.2832f; F time=0;};
static const V SUN=norm(V(.32f,.93f,.13f));
static V sky(V d,const St&s){F z=max(d.z,0.f);F hz=expf(-z*7);V c=V(.0035f,.007f,.015f)+V(.028f,.047f,.07f)*hz;
  if(s.mode!=CITY)c=c*.35f;
  if(s.dawn>0){F sd=max(dot(d,SUN),0.f);V w=mix(V(.05f,.10f,.21f),V(.95f,.40f,.13f),expf(-z*9))*(.35f+.65f*powf(sd*.5f+.5f,3));
    w+=V(2.6f,1.25f,.45f)*powf(sd,40)+V(16,10,5)*ss(.99965f,.9998f,sd);
    c=mix(c,w,s.dawn);}
  if(d.z>.015f){F k=1.6f/(d.z+.12f);F n=fbm(d.x*k+3+s.time*.01f,d.y*k);n=ss(.42f,.8f,n)*cl(d.z*7);V cc=mix(V(.016f,.021f,.03f),V(.75f,.33f,.16f)*(.3f+.7f*max(dot(d,SUN),0.f)),s.dawn);c=mix(c,cc,n*.6f);}
  return c;}
static F tau(V o,V d,F t,F a,F b){F k=d.z/b;F e=a*expf(-max(o.z,0.f)/b);return fabsf(k*t)<1e-4f?e*t:e*(1-expf(-k*t))/k;}
// 光柱与光环
const F BX=-2.6f,BY=14,RX=2.3f,RZ=3.1f,RR=2.0f;
static V lights(V o,V d,const St&s,F&hit){V c(0);hit=0;
  if(s.beam>0){F ox=BX-o.x,oy=BY-o.y,dd=d.x*d.x+d.y*d.y,t=max((ox*d.x+oy*d.y)/dd,0.f);F z=o.z+d.z*t;F zc=cl(z,s.beamTop<9?s.beamTop:0,9);F ex=ox-d.x*t,ey=oy-d.y*t,D=sqrtf(ex*ex+ey*ey+(z-zc)*(z-zc));
    F fl=.75f+.5f*fbm(z*1.6f-s.time*5,s.time);F tip=1-.82f*ss(3.2f,8.8f,z);
    c+=(V(.5f,.8f,1)*(9*expf(-D*D/(.075f*.075f)))+V(.12f,.42f,1)*(.075f*fl/(D*D+.04f))+V(.04f,.17f,.55f)*(.10f/(D*D+.9f)))*(s.beam*tip);}
  if(s.ring>0&&fabsf(d.y)>1e-3f){F t=(BY-o.y)/d.y;if(t>0){F x=o.x+d.x*t-RX,z=o.z+d.z*t-RZ,r=sqrtf(x*x+z*z),a=atan2f(x,z);F aa=a<0?a+2*PI:a;F on=1;F D=fabsf(r-RR);if(s.ringA<6.2832f&&aa>s.ringA){F ex=x-RR*sinf(s.ringA),ez=z-RR*cosf(s.ringA);D=min(sqrtf(ex*ex+ez*ez),sqrtf(x*x+(z-RR)*(z-RR)));}
    F tw=r*.55f-s.time*.10f,ca=cosf(a+tw),sa=sinf(a+tw);F co=fbm(ca*3.2f+20+r*.5f,sa*3.2f+9-s.time*.25f);co=co*co*2.6f;F out=r>RR?1:.55f;F v=.72f+.28f*cosf(a-.7f);
    c+=(V(.55f,.83f,1)*(8*expf(-D*D/(.06f*.06f)))+V(.12f,.44f,1)*(.085f*out*(.25f+co*1.3f)/(D*D+.045f))+V(.04f,.17f,.55f)*(.08f/(D*D+.8f)))*(s.ring*v*on);}}
  return c;}
static V facade(V p,V n,const Hit&h,F fp,const St&s,V rd,F act,bool cheap){const Cell&c=C[h.i][h.j];
  if(h.ax==2){V b=V(.004f,.006f,.009f);b+=CY*(.012f*act);if(s.dawn>0)b+=V(.10f,.085f,.09f)*s.dawn;return b;}
  F u=h.ax==0?p.y:p.x,z=p.z;F fh=c.st==1?.135f:.115f,ww=c.st==1?.32f:c.st==2?.075f:.105f;F a=u/ww,b=z/fh;int iu=floorf(a),iz=floorf(b);
  F gu=c.st==1?.94f:c.st==2?.5f:.62f,gz=c.st==1?.42f:c.st==2?.86f:.52f;
  F lit=c.lit*s.win*(.45f+.55f*act)*(h.tier?1.15f:1);F av=lit*gu*gz*.95f;
  V wc=c.tint<.62f?mix(V(1,.60f,.28f),V(1,.76f,.48f),fr(c.tint*9)):mix(V(.62f,.82f,1),V(.95f,.95f,1),fr(c.tint*7));
  F e;F fw=max(fp/ww,fp/fh);
  if(fw<1.6f){F fu=fabsf(a-iu-.5f),fz=fabsf(b-iz-.5f),q=max(fp/ww,.02f),qz=max(fp/fh,.02f);
    F m=cl((gu*.5f-fu)/q+.5f)*cl((gz*.5f-fz)/qz+.5f);int sd=(int)c.seed+h.ax*7;F r=h1(iu,iz,sd),fl=h1(iz,sd,5);
    F on=r<lit*(fl<.3f?2.1f:.55f)?1:0;F br=.35f+1.3f*h1(iu,iz,sd+3);F nr=1-ss(.05f,.22f,fw);F gu1=(a-iu),gz1=(b-iz);F in=mix(1.f,(.35f+.9f*gz1)*(.75f+.5f*h1((int)floorf(gu1*4)+iu*4,iz,sd+9)),nr);F mu=fabsf(fr(gu1*(c.st==1?5:2)+.5f)-.5f);in*=mix(1.f,cl((mu-.05f)/.03f,.12f,1.f),nr);e=mix(m*(on*br*in+.012f),av,ss(.6f,1.6f,fw));}
  else e=av;
  V col=wc*(e*1.15f);
  // 街道光晕与网络激活的青色轮廓
  col+=V(.55f,.27f,.10f)*(.065f*expf(-z*2.6f)*s.car);
  F top=(h.tier?c.h2:c.h1)-z;col+=CY*(act*(.55f*expf(-top*top*900)+.05f*expf(-top*1.6f)));
  if(s.wAmt>0){F D=len(V(p.x-s.wC.x,p.y-s.wC.y,0))-s.wR;col+=V(.25f,.7f,1)*(s.wAmt*(D<0?expf(D*.55f):expf(-D*2.5f))*.55f);}
  if(s.dawn>0){col=col*(1-.45f*s.dawn);col+=V(.030f,.036f,.055f)*s.dawn;}
  if(!cheap){V r=rd-n*(2*dot(rd,n));F ct=fabsf(dot(rd,n)),fr0=.06f+.94f*powf(1-ct,5);r.z=max(r.z,.02f);col+=sky(norm(r),s)*(fr0*.75f);}
  return col;}
static V nrm(const Hit&h,V d){return h.ax==0?V(d.x>0?-1:1,0,0):h.ax==1?V(0,d.y>0?-1:1,0):V(0,0,1);}
static F actAt(V p,const St&s){if(s.wR<0)return s.act;F D=s.wR-len(V(p.x-s.wC.x,p.y-s.wC.y,0));return max(s.act*(s.wR<0),ss(0,3,D));}
static V groundEmit(V p,const St&s,F fp,F act){V c(.0035f,.0045f,.006f);F X=p.x+256,Y=p.y+256;F mx=X-4*floorf(X/4),my=Y-4*floorf(Y/4);bool rx=mx>=3,ry=my>=3;
  if(s.dawn>0)c+=V(.03f,.03f,.036f)*s.dawn;
  if(rx||ry){F lp=0;{F a=rx?p.y:p.x,q=(rx?mx:my)-3;F l=a-floorf(a)-.5f;F e=min(q,1-q)-.06f;lp=expf(-(l*l*10+e*e*14));}
    c+=V(1,.52f,.2f)*(.13f*lp+.03f)*(.35f+.65f*s.car);
    if(rx&&ry)return c;
    F q=(rx?mx:my)-3,a=rx?p.y:p.x;int rid=rx?(int)floorf(X/4):1000+(int)floorf(Y/4);
    F mk=fabsf(q-.5f);c+=V(.05f)*(cl((.012f-mk)/max(fp,.004f)+.5f));
    static const F LN[4]={.2f,.37f,.63f,.8f};
    for(int k=0;k<4;k++){F dl=q-LN[k];if(fabsf(dl)>.16f)continue;int dir=k<2?-1:1;F sp=(1.5f+.8f*h1(rid,k,3))*(1+1.4f*act);F w=a-dir*s.time*sp+h1(rid,k)*50;F L=.62f;int id=floorf(w/L);if(h1(id,rid*4+k,5)>.55f*s.car+.12f*act)continue;
      F x=(w/L-id-.5f)*L-(h1(id,rid,8)-.5f)*.25f;x*=dir; // 前方为正
      F wd=max(.035f,fp*.7f);F e2=expf(-(dl*dl)/(wd*wd));
      bool toward=(rx?dir*(s.cam.p.y-p.y):dir*(s.cam.p.x-p.x))>0;
      F spot=expf(-x*x/(.05f*.05f+fp*fp))*e2;
      if(toward){c+=V(1,.92f,.78f)*(5*spot)+V(1,.88f,.7f)*(x>0&&x<.6f?.28f*expf(-x*5)*expf(-dl*dl*160):0);}
      else c+=V(1,.05f,.025f)*(3.4f*spot);
      if(act>0)c+=CY*(act*.9f*e2*(x<0&&x>-.45f?expf(x*6):0));}}
  else c+=V(.4f,.22f,.1f)*.018f;
  if(s.wAmt>0){F D=len(V(p.x-s.wC.x,p.y-s.wC.y,0))-s.wR;c+=V(.25f,.7f,1)*(s.wAmt*(D<0?expf(D*.55f):expf(-D*2.5f))*.5f);}
  return c;}
static V fogc(V d,const St&s,V o){V n=V(.012f,.022f,.036f);F lo=expf(-max(d.z,0.f)*6);n+=V(.018f,.012f,.007f)*lo;
  if(s.dawn>0){F sd=max(dot(d,SUN),0.f);n=mix(n,V(.085f,.085f,.135f)*.6f+V(1.1f,.46f,.16f)*powf(sd,7)*.55f,s.dawn);}return n;}
static V shadeCity(V o,V d,const St&s,F pix,F&depth,unsigned&rs){Hit h=trace(o,d,400);V c;depth=h.t;
  if(h.ax<0){depth=1e5;c=sky(d,s);F T=expf(-tau(o,d,260,s.fog*.5f,1.6f)); V f=fogc(d,s,o);return mix(f,c,T);}
  V p=o+d*h.t;F act=actAt(p,s);
  if(h.ax<3){V n=nrm(h,d);F fp=pix*h.t/max(fabsf(dot(n,d)),.15f);c=facade(p,n,h,fp*.9f,s,d,act,false);
    if(s.dawn>0){F nl=dot(n,SUN);if(nl>0){Hit q=trace(p+n*.002f,SUN,40);if(q.ax<0||q.ax==3)c+=V(1.5f,.72f,.3f)*(nl*.13f*s.dawn);}}}
  else{F fp=pix*h.t/max(-d.z,.06f);c=groundEmit(p,s,min(fp,.5f),act);
    // 湿路面反射
    F pud=.35f+.65f*ss(.35f,.65f,fbm(p.x*1.7f,p.y*1.7f));F ro=.03f*(1.25f-pud);rs=hu(rs+1);F a=(rs&0xffff)/65536.f*2*PI,m=ro*sqrtf((rs>>16)/65536.f);
    V r=norm(V(d.x+m*cosf(a),d.y+m*sinf(a),-d.z+m*1.6f*fabsf(sinf(a*3))));F f0=.05f+.95f*powf(1-fabsf(d.z),5);f0=min(1.f,f0*1.6f+.05f)*pud;
    if(h.t<70){Hit q=trace(p+V(0,0,.002f),r,60);V e;if(q.ax<0)e=sky(r,s);else if(q.ax==3)e=V(0);else{V pp=p+r*q.t;e=facade(pp,nrm(q,r),q,pix*(h.t+q.t)*3,s,r,actAt(pp,s),true);}c+=V(min(e.x,2.5f),min(e.y,2.5f),min(e.z,2.5f))*f0;}
    else c+=V(.03f,.035f,.045f)*f0;}
  F T=expf(-tau(o,d,h.t,s.fog,1.6f)),T2=expf(-h.t*.0035f);return mix(fogc(d,s,o),c,T*T2);}
static V waterN(V p,F t,const St&s,F dist){F a=0,b=0;F fa=1/(1+dist*.05f);
  static const F K[7][4]={{.9f,.35f,1.1f,.028f},{-.6f,1.3f,1.5f,.024f},{2.1f,1.1f,2.2f,.016f},{-1.7f,2.9f,2.7f,.013f},{4.3f,-2.2f,3.4f,.009f},{3.1f,6.4f,4.3f,.007f},{-8.2f,5.1f,5.2f,.005f}};
  for(auto&k:K){F c=cosf(k[0]*p.x+k[1]*p.y+k[2]*t+1.3f*sinf(.31f*p.x*k[1]+.2f*p.y));a+=k[3]*k[0]*c;b+=k[3]*k[1]*c;}
  a+=(vn(p.x*9+t,p.y*9)-.5f)*.05f;b+=(vn(p.x*9,p.y*9-t)-.5f)*.05f;
  if(s.ripT>0){F dx=p.x-BX,dy=p.y-BY,r=sqrtf(dx*dx+dy*dy)+1e-3f,R=s.ripT*3.4f;F w=expf(-(r-R)*(r-R)*1.1f)*sinf((r-R)*5)*.34f*expf(-s.ripT*.55f);a+=w*dx/r;b+=w*dy/r;}
  return norm(V(-a*fa*1.0f,-b*fa*1.5f,1));}
static V shadeWater(V o,V d,const St&s,F&depth){F hh;V c=lights(o,d,s,hh);depth=1e5;F T=1;V hz=V(.012f,.034f,.075f)*(.10f+.5f*(s.beam*.5f+s.ring*.5f));
  F mist=expf(-fabsf(d.z)*16);
  if(d.z<-1e-4f){F t=-o.z/d.z;depth=t;V bg(0);if(t<900){V p=o+d*t;V n=waterN(p,s.time,s,t);V r=d-n*(2*dot(d,n));r.z=fabsf(r.z)+.002f;r=norm(r);F f=.03f+.97f*powf(1-cl(-dot(d,n)),5);bg=(sky(r,s)+lights(p,r,s,hh))*min(1.f,f*1.15f+.03f);
      F gx=p.x-BX,gy=p.y-BY;if(s.beam>0)bg+=V(.1f,.4f,1)*(s.beam*.5f/(gx*gx+gy*gy+.5f)*.12f);}
    bool behind=t>((BY-o.y)/max(d.y,1e-3f));V L=behind?c*.0f:V(0);c=bg+L;}
  else c+=sky(d,s)*.6f;
  return c+hz*mist;}

// ---------- 帧缓冲与叠加 ----------
static int W,H;static vector<V>fb;static vector<F>zb;static F SC=1;
struct Proj{F x,y,z;};
static inline Proj pj(const Cam&c,V p){V q=p-c.p;F z=dot(q,c.f);F k=c.z*W*.5f/max(z,1e-3f);return{W*.5f+dot(q,c.r)*k,H*.5f-dot(q,c.u)*k,z};}
static F occ=1;static inline F vis(int x,int y,F z){return zb[y*W+x]>z*.995f-.05f?1:0;}
static void splat(F x,F y,F z,F r,V c,bool test=true){r=max(r,.7f);int R=ceilf(r*2.4f);int X=floorf(x),Y=floorf(y);if(X<-R||Y<-R||X>=W+R||Y>=H+R)return;if(test&&X>=0&&Y>=0&&X<W&&Y<H&&!vis(X,Y,z))return;
  F k=1/(r*r);for(int j=max(0,Y-R);j<=min(H-1,Y+R);j++)for(int i=max(0,X-R);i<=min(W-1,X+R);i++){F dx=i+.5f-x,dy=j+.5f-y;fb[j*W+i]+=c*expf(-(dx*dx+dy*dy)*k);}}
static void line(const Cam&c,V a,V b,F wd,V col,F fogk,bool test=true){V A=a-c.p,B=b-c.p;F za=dot(A,c.f),zb_=dot(B,c.f);const F nz=.05f;if(za<nz&&zb_<nz)return;if(za<nz)a=mix(a,b,(nz-za)/(zb_-za));if(zb_<nz)b=mix(b,a,(nz-zb_)/(za-zb_));
  Proj p=pj(c,a),q=pj(c,b);F dx=q.x-p.x,dy=q.y-p.y;F L=max(fabsf(dx),fabsf(dy));if(L>30000)return;
  F u0=0,u1=1;auto cp=[&](F s,F d,F lo,F hi){if(fabsf(d)<1e-6f){if(s<lo||s>hi)u1=-1;return;}F a=(lo-s)/d,b=(hi-s)/d;if(a>b)swap(a,b);u0=max(u0,a);u1=min(u1,b);};cp(p.x,dx,-60,W+60);cp(p.y,dy,-60,H+60);if(u0>=u1)return;
  bool ym=fabsf(dy)>fabsf(dx);F l=sqrtf(dx*dx+dy*dy)+1e-6f,cs=ym?fabsf(dy)/l:fabsf(dx)/l;int n=max(1,(int)((u1-u0)*L));F K=c.z*W*.5f;
  for(int k=0;k<=n;k++){F u=u0+(u1-u0)*(k+.5f)/(n+1);F iz=mix(1/p.z,1/q.z,u),z=1/iz;F x=p.x+dx*u,y=p.y+dy*u;int xi=floorf(x),yi=floorf(y);if(test&&!vis(min(max(xi,0),W-1),min(max(yi,0),H-1),z))continue;
    F r=wd*K*iz,g=1;if(r<.75f*SC+.25f){F m=.75f*SC+.25f;g=r/m;r=m;}r=min(r,24.f);F at=g*expf(-z*fogk)*(test?ss(.45f,1.7f,z):1.f);if(at<.004f)continue;int R=ceilf(r*2/cs);R=min(R,40);F kk=cs*cs/(r*r);
    int m=ym?xi:yi;F mc=ym?x:y;int o=ym?yi:xi,lim=ym?W:H;if(o<0||o>=(ym?H:W))continue;for(int i=max(0,m-R);i<=min(lim-1,m+R);i++){F d=i+.5f-mc;V&f=ym?fb[o*W+i]:fb[i*W+o];f+=col*(at*expf(-d*d*kk));}}}

// ---------- 网络 ----------
struct Node{V p;};struct Edge{int a,b;F l;};static vector<Node>N;static vector<Edge>E;static vector<F>nt;static vector<V>chain;static vector<int>chN;
static void net(){static int id[G][G];memset(id,-1,sizeof id);for(int i=256-110;i<256+110;i++)for(int j=256-110;j<256+110;j++){const Cell&c=C[i][j];if(c.h2<=.2f||h1(i,j,21)>.27f+.06f*c.h2)continue;id[i][j]=N.size();N.push_back({V(i-255.5f,j-255.5f,c.h2+.14f)});}
  for(int i=256-108;i<256+108;i++)for(int j=256-108;j<256+108;j++)if(id[i][j]>=0){vector<pair<F,int>>v;for(int a=-6;a<=6;a++)for(int b=-6;b<=6;b++){int q=id[i+a][j+b];if(q>=0&&(a||b))v.push_back({len(N[q].p-N[id[i][j]].p),q});}
      sort(v.begin(),v.end());int k=0;for(auto&x:v){if(k>=3)break;if(x.second>id[i][j]||k<1){E.push_back({id[i][j],x.second,x.first});}k++;}}
  // 沿大道 x=-0.5+... 的之字形主链（道路列 x∈[-1,0)）
  for(int j=-46;j<60;j+=2){int s=(j/2)&1;int bi=-1,bj=0;F bh=0;for(int k=0;k<2;k++){int J=256+j+k;int I=s?256:254;F h=C[I][J].h2;if(h>bh){bh=h;bi=I;bj=J;}}if(bi>0&&bh>.5f)chain.push_back(V(bi-255.5f+(s?-.3f:.3f),bj-255.5f,bh+.12f));}
}
static V arc(V a,V b,F u){V p=mix(a,b,u);p.z+=len(b-a)*.16f*4*u*(1-u);return p;}
static void drawNet(const St&s,F t,F bright,F pulse,F fogk,F wd){int n=E.size();
  for(int e=0;e<n;e++){F ta=nt[E[e].a],tb=nt[E[e].b];int A=E[e].a,B=E[e].b;if(ta>tb){swap(ta,tb);swap(A,B);}if(t<ta)continue;V a=N[A].p,b=N[B].p;F g=ss(0,1,cl((t-ta)/max(tb-ta,.25f)));
    F dc=len((a+b)*.5f-s.cam.p);if(expf(-dc*fogk)<.02f)continue;int seg=dc<15?10:dc<40?5:2;V pr=a;F fl=1+2.5f*expf(-(t-ta)*3);
    for(int k=1;k<=seg;k++){F u=g*k/seg;V q=arc(a,b,u);line(s.cam,pr,q,wd,mix(V(.10f,.42f,1),V(.2f,.72f,1),h1(e,3))*(bright*fl),fogk);pr=q;}
    if(pulse>0&&g>=1){F sp=1.1f/E[e].l;for(int k=0;k<2;k++){F u=fr(t*sp*1.7f+h1(e,k,9));V q=arc(a,b,u);Proj P=pj(s.cam,q);if(P.z>.1f)splat(P.x,P.y,P.z,max(.03f*s.cam.z*W*.5f/P.z,.8f*SC),V(.75f,.92f,1)*(pulse*expf(-P.z*fogk)));}}
  }
  for(size_t i=0;i<N.size();i++)if(t>nt[i]){Proj P=pj(s.cam,N[i].p);if(P.z<.2f)continue;F f=1+5*expf(-(t-nt[i])*4);F k=s.cam.z*W*.5f/P.z;splat(P.x,P.y,P.z,cl(.055f*k,.9f*SC,16*SC),V(.55f,.85f,1)*(1.3f*bright*f*expf(-P.z*fogk)));}
}
// ---------- 树 ----------
struct Strand{vector<V>p;F s;F ph;};static vector<Strand>T_;struct Leaf{V p;F s,b;int w;};static vector<Leaf>LF;
static void grow(V p,V d,F l,int dep,int maxd,vector<V>path,vector<vector<V>>&out,int seed,bool root){int n=5;for(int k=0;k<n;k++){V w((h1(seed,k,1)-.5f),(h1(seed,k,2)-.5f),(h1(seed,k,3)-.5f));d=norm(d+w*.28f+V(0,0,root?-.02f:.035f));p+=d*(l/n);path.push_back(p);}
  if(dep==maxd){out.push_back(path);return;}int c=dep<2?3:2;F az=h1(seed,7)*6.28f;for(int k=0;k<c;k++){F a=az+k*2*PI/c+(h1(seed,k,5)-.5f);V sd=norm(cross(d,fabsf(d.z)<.9f?V(0,0,1):V(1,0,0)));V sb=cross(d,sd);V nd=norm(d*(root?.75f:.82f)+(sd*cosf(a)+sb*sinf(a))*(root?.75f:.62f)+(root?V(d.x*.3f,d.y*.3f,0):V(d.x*.18f,d.y*.18f,0)));grow(p,nd,l*(.80f+.12f*h1(seed,k,6)),dep+1,maxd,path,out,(int)(hu(seed*31u+k+1u)&0xfffff),root);}}
static void tree(){vector<vector<V>>up,dn;for(int k=0;k<4;k++){F a=k*PI/2+.5f;grow(V(0,0,2.6f),norm(V(cosf(a)*.75f,sinf(a)*.75f,1)),1.25f,0,6,{},up,11+k,false);}
  for(int k=0;k<5;k++){F a=k*2*PI/5;grow(V(0,0,0),norm(V(cosf(a),sinf(a),-.55f)),1.15f,0,4,{},dn,91+k,true);}
  int n=up.size();F tw;for(int i=0;i<n;i++){Strand s;auto&r=dn[(i*7)%dn.size()];auto&u=up[i];for(int k=r.size()-1;k>=0;k--){F w=.05f*(1-(F)k/r.size())+.012f;s.p.push_back(r[k]+V(h1(i,1)-.5f,h1(i,2)-.5f,h1(i,3)-.5f)*(w*2));}
    F a0=h1(i,4)*6.28f,rr=.1f+.17f*sqrtf(h1(i,5));for(int k=0;k<=10;k++){F v=k/10.f;tw=a0+v*2.2f;F q=rr*(1.25f-.6f*sinf(v*PI));s.p.push_back(V(q*cosf(tw),q*sinf(tw),v*2.6f));}
    for(size_t k=0;k<u.size();k++){F w=.10f*(1-(F)k/u.size())+.006f;s.p.push_back(u[k]+V(h1(i,6)-.5f,h1(i,7)-.5f,h1(i,8)-.5f)*(w*2));}
    for(int it=0;it<7;it++){auto q=s.p;for(size_t k=1;k+1<q.size();k++)s.p[k]=q[k-1]*.25f+q[k]*.5f+q[k+1]*.25f;}s.ph=h1(i,9);T_.push_back(s);V e=u.back();for(int k=0;k<9;k++){V o(h1(i,k,31)-.5f,h1(i,k,32)-.5f,h1(i,k,33)-.5f);LF.push_back({e+o*.62f,h1(i,k,34),.4f+h1(i,k,35),h1(i,k,36)<.3f});}}}
static void drawTree(const St&s,F g,F leaf,F t,F br){for(size_t i=0;i<T_.size();i++){auto&S=T_[i];int n=S.p.size();F G_=g*(n-1)*(1)-S.ph*3;for(int k=1;k<n;k++){if(k-1>G_)break;F f=cl(G_-(k-1));V a=S.p[k-1],b=mix(a,S.p[k],f);F q=(F)k/n;V col=mix(V(.05f,.2f,.85f),mix(V(.12f,.55f,1),V(.55f,.85f,1),ss(.5f,1,q)),ss(.05f,.5f,q));
      F hd=expf(-(G_-k)*.35f);line(s.cam,a,b,.0065f,col*(br*(.085f+.10f*ss(.55f,1,q)+.9f*hd)),.02f,false);}
    for(int m=0;m<3;m++){F u=fr(t*.32f+S.ph+m/3.f)*(n-1);if(u>G_)continue;int k=u;V p=mix(S.p[k],S.p[min(k+1,n-1)],u-k);Proj P=pj(s.cam,p);if(P.z>.2f)splat(P.x,P.y,P.z,max(.012f*s.cam.z*W*.5f/P.z,.9f*SC),V(.7f,.92f,1)*(1.1f*br),false);}}
  if(leaf>0)for(size_t i=0;i<LF.size();i++){auto&l=LF[i];F a=ss(l.s*.7f,l.s*.7f+.3f,leaf);if(a<=0)continue;V p=l.p+V(sinf(t*.8f+i),cosf(t*.7f+i*2),sinf(t*.5f+i*3))*.03f;Proj P=pj(s.cam,p);if(P.z<.2f)continue;F fl=1+3*expf(-(leaf-l.s*.7f)*9);splat(P.x,P.y,P.z,max(.017f*s.cam.z*W*.5f/P.z,.9f*SC),(l.w?V(1,.62f,.26f):V(.3f,.72f,1))*(a*l.b*.85f*fl*br),false);}}

// ---------- 文字 ----------
struct Gl{int w,h;F x,y;vector<unsigned char>m[3];};struct Tx{F w;vector<Gl>g;};static map<int,Tx>TX;
static void loadText(){FILE*f=fopen("work/text.bin","rb");int n;(void)!fread(&n,4,1,f);while(n--){int id,k;F w;(void)!fread(&id,4,1,f);(void)!fread(&k,4,1,f);(void)!fread(&w,4,1,f);Tx t;t.w=w;while(k--){Gl g;(void)!fread(&g.w,4,1,f);(void)!fread(&g.h,4,1,f);(void)!fread(&g.x,4,1,f);(void)!fread(&g.y,4,1,f);for(auto&m:g.m){m.resize(g.w*g.h);(void)!fread(m.data(),1,m.size(),f);}t.g.push_back(move(g));}TX[id]=t;}fclose(f);}
static F smp(const vector<unsigned char>&m,int w,int h,F x,F y){x-=.5f;y-=.5f;int i=floorf(x),j=floorf(y);F u=x-i,v=y-j;auto g=[&](int a,int b)->F{return a<0||b<0||a>=w||b>=h?0:m[b*w+a];};return (mix(mix(g(i,j),g(i+1,j),u),mix(g(i,j+1),g(i+1,j+1),u),v))/255;}
// cx,cy 为 1920x804 坐标；t0 入 t1 出；字距随时间缓慢展开
static void text(int id,F cx,F cy,F t,F t0,F t1,V col,F track=.035f,int al=0,F fin=.55f,F fout=.35f,F stag=.045f){if(t<t0||t>t1)return;Tx&T=TX[id];int n=T.g.size();F sp=1-track*.5f+track*(t-t0)/(t1-t0);if(al)sp=1;F ox=cx+(al?T.w*.5f:0);
  for(int q=0;q<n;q++){Gl&g=T.g[q];F d=fabsf(q-(n-1)*.5f)*stag;F a=ss(t0+d,t0+d+fin,t),b=1-ss(t1-fout,t1,t);F al_=a*b;if(al_<=0)continue;F bl=(1-ss(t0+d,t0+d+fin*1.15f,t))*2+(1-b)*1.2f;bl=cl(bl,0,2);int m0=min((int)bl,1);F mf=bl-m0;
    F gx=(g.x+g.w*.5f)*sp-g.w*.5f+ox,gy=cy+g.y;int x0=max(0,(int)floorf(gx*SC)),x1=min(W-1,(int)ceilf((gx+g.w)*SC)),y0=max(0,(int)floorf(gy*SC)),y1=min(H-1,(int)ceilf((gy+g.h)*SC));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F u=(x+.5f)/SC-gx,v=(y+.5f)/SC-gy;F c=smp(g.m[m0],g.w,g.h,u,v);if(mf>.001f)c=mix(c,smp(g.m[m0+1],g.w,g.h,u,v),mf);F dk=smp(g.m[2],g.w,g.h,u,v)*al_;V&f=fb[y*W+x];f=f*(1-.62f*min(1.f,dk*1.6f));c*=al_;f=mix(f,col,c);}}}
static void label(const St&s,int id,V p,F t,F t0,F t1){if(t<t0||t>t1)return;Proj P=pj(s.cam,p);if(P.z<.3f)return;F x=P.x/SC,y=P.y/SC;F a=ss(t0,t0+.25f,t)*(1-ss(t1-.25f,t1,t));F bl=.6f+.4f*(sinf(t*9+id)>-.3f);splat(P.x,P.y,P.z,5*SC,V(1,.75f,.45f)*(2.4f*a*bl),false);
  F L=46*eo(t0,t0+.4f,t);for(int k=0;k<L;k++){int X=(x+k*.55f)*SC,Y=(y-k)*SC;if(X>=0&&Y>=0&&X<W&&Y<H)fb[Y*W+X]=mix(fb[Y*W+X],V(.8f,.85f,.9f),.55f*a);}
  text(id,x+46*.55f+8,y-52,t,t0+.12f,t1,V(.86f,.9f,.95f),0,1,.3f,.25f,.0f);}

// ---------- logo ----------
struct LP{V p,c;};static vector<LP>LPt;static vector<unsigned char>LG;
static void loadLogo(){FILE*f=fopen("work/logo_pts.f32","rb");F b[5];while(fread(b,4,5,f)==5)LPt.push_back({V((b[0]-500)/1000,0,(328.5f-b[1])/1000),V(b[2],b[3],b[4])});fclose(f);LG.resize(1000*657*4);f=fopen("work/logo.rgba","rb");(void)!fread(LG.data(),1,LG.size(),f);fclose(f);}
static vector<V>LC;static vector<F>LA,LM;
static void logoArt(F cx,F cy,F w,F a,F gain,F sweep){F k=1000/w;int x0=(cx-w/2)*SC-1,x1=(cx+w/2)*SC+1,hh=w*.657f/2,y0=(cy-hh)*SC-1,y1=(cy+hh)*SC+1;for(int y=max(0,y0);y<=min(H-1,y1);y++)for(int x=max(0,x0);x<=min(W-1,x1);x++){V c(0);F A=0;const int S=3;for(int j=0;j<S;j++)for(int i=0;i<S;i++){int u=(((x+(i+.5f)/S)/SC-cx)*k+500),v=(((y+(j+.5f)/S)/SC-cy)*k+328.5f);if(u<0||v<0||u>=1000||v>=657)continue;unsigned char*q=&LG[(v*1000+u)*4];F al=q[3]/255.f;auto L=[](int z){return powf(z/255.f,2.2f);};c+=V(L(q[0]),L(q[1]),L(q[2]))*al;A+=al;}
    c=c*(1.f/(S*S));A/=S*S;F sw=((x/SC-cx)/w+(y/SC-cy)/w*.4f)+.7f;F sh=expf(-(sw-sweep)*(sw-sweep)*160);LC[y*W+x]=c*gain+V(.6f,.85f,1)*(sh*A*.55f);LA[y*W+x]=a;V&f=fb[y*W+x];f=f*(1-A*a)+c*(a*.5f);LC[y*W+x].x=min(LC[y*W+x].x,1.f);LC[y*W+x].y=min(LC[y*W+x].y,1.f);LC[y*W+x].z=min(LC[y*W+x].z,1.f);LM[y*W+x]=A;}}

// ---------- 后期 ----------
static void blur(vector<V>&b,int w,int h,F sg){int R=ceilf(sg*2.5f);vector<F>k(R+1);F s=0;for(int i=0;i<=R;i++){k[i]=expf(-i*i/(2*sg*sg));s+=i?2*k[i]:k[i];}for(auto&x:k)x/=s;vector<V>t(b.size());
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){V a=b[y*w+x]*k[0];for(int i=1;i<=R;i++)a+=(b[y*w+max(0,x-i)]+b[y*w+min(w-1,x+i)])*k[i];t[y*w+x]=a;}
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){V a=t[y*w+x]*k[0];for(int i=1;i<=R;i++)a+=(t[max(0,y-i)*w+x]+t[min(h-1,y+i)*w+x])*k[i];b[y*w+x]=a;}}
static V aces(V c){auto f=[](F x){return cl(x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f));};return V(f(c.x),f(c.y),f(c.z));}
static void post(vector<unsigned char>&out,int fr_,F expo,F flash,F fade,F bloomK){
  for(auto&c:fb){fix(c);c.x=min(c.x,40.f);c.y=min(c.y,40.f);c.z=min(c.z,40.f);}
  vector<vector<V>>L;vector<int>lw,lh;L.reserve(8);const vector<V>*src=&fb;int w=W,h=H;
  for(int l=0;l<6;l++){int nw=(w+1)/2,nh=(h+1)/2;vector<V>d(nw*nh);
    #pragma omp parallel for
    for(int y=0;y<nh;y++)for(int x=0;x<nw;x++){int a=2*x,b=2*y,a1=min(a+1,w-1),b1=min(b+1,h-1);d[y*nw+x]=((*src)[b*w+a]+(*src)[b*w+a1]+(*src)[b1*w+a]+(*src)[b1*w+a1])*.25f;}
    L.push_back(move(d));lw.push_back(nw);lh.push_back(nh);src=&L.back();w=nw;h=nh;}
  // 变形镜头横向光斑（1/4 分辨率）
  int sw=lw[1],sh=lh[1];vector<V>st(sw*sh);F q=powf(.5f,1/(34*SC*1.2f));
  #pragma omp parallel for
  for(int y=0;y<sh;y++){V a(0);auto br=[&](int x){V c=L[1][y*sw+x];F m=max(c.x,max(c.y,c.z));F k=max(0.f,m-1.3f)/(m+1e-4f);return min(m,8.f)*k;};for(int x=0;x<sw;x++){a=a*q+V(br(x))*(1-q);st[y*sw+x]=a;}a=V(0);for(int x=sw-1;x>=0;x--){a=a*q+V(br(x))*(1-q);st[y*sw+x]+=a;}}
  for(int l=0;l<6;l++)blur(L[l],lw[l],lh[l],1.6f);
  for(int l=4;l>=0;l--){auto&a=L[l];auto&b=L[l+1];static const F wt[6]={.9f,1,1,.9f,.8f,.7f};
    #pragma omp parallel for
    for(int y=0;y<lh[l];y++)for(int x=0;x<lw[l];x++){F u=(x+.5f)*.5f-.5f,v=(y+.5f)*.5f-.5f;int i=floorf(u),j=floorf(v);F fu=u-i,fv=v-j;auto g=[&](int p,int q){return b[min(max(q,0),lh[l+1]-1)*lw[l+1]+min(max(p,0),lw[l+1]-1)];};a[y*lw[l]+x]=a[y*lw[l]+x]*wt[l]+mix(mix(g(i,j),g(i+1,j),fu),mix(g(i,j+1),g(i+1,j+1),fu),fv)*(l==4?wt[5]:1.f);}}
  auto bi=[&](const vector<V>&b,int bw,int bh,F u,F v){int i=floorf(u),j=floorf(v);F fu=u-i,fv=v-j;auto g=[&](int p,int q){return b[min(max(q,0),bh-1)*bw+min(max(p,0),bw-1)];};return mix(mix(g(i,j),g(i+1,j),fu),mix(g(i,j+1),g(i+1,j+1),fu),fv);};
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){F nx=(x+.5f)/W-.5f,ny=((y+.5f)/H-.5f)*H/W;F r2=nx*nx+ny*ny;V c=fb[y*W+x];
    F ca=r2*2.4f*SC;if(ca>.12f){F X=x+nx*ca*3,Xb=x-nx*ca*3;c.x=bi(fb,W,H,X,y+ny*ca*3).x;c.z=bi(fb,W,H,Xb,y-ny*ca*3).z;}
    V b=bi(L[0],lw[0],lh[0],(x+.5f)*.5f-.5f,(y+.5f)*.5f-.5f);V s=bi(st,sw,sh,(x+.5f)*.25f-.5f,(y+.5f)*.25f-.5f);
    c=c*.9f+b*(.045f*bloomK)+s*V(.10f,.32f,.85f)*(.55f*bloomK);c+=V(.5f,.8f,1)*flash;
    c=c*(expo*(1-1.15f*r2));
    // 冷影暖光
    F l=dot(c,V(.2f,.7f,.1f));c=mix(V(l),c,1.12f);c=c*mix(V(.90f,1.0f,1.10f),V(1.06f,1.0f,.93f),ss(.02f,.9f,l));
    c=aces(c*1.05f);if(LA[y*W+x]>0){F q=LM[y*W+x]*LA[y*W+x];c=c*(1-q)+LC[y*W+x]*LA[y*W+x];}c=c*fade;F gn=(h1(x,y,fr_)+h1(x,y,fr_+9999)-1)*.022f;gn*=.35f+1.2f*sqrtf(max(0.f,1-l))*.6f;if(fade<.02f)gn*=.4f;
    auto o=[&](F v){v=v<=.0031308f?12.92f*v:1.055f*powf(v,1/2.4f)-.055f;return (unsigned char)(cl(v+gn)*255+.5f);};unsigned char*p=&out[(y*W+x)*3];p[0]=o(c.x);p[1]=o(c.y);p[2]=o(c.z);}}

// ---------- 分镜（秒，均落在音乐重拍）----------
const F P=32/9.f;const F T1=1.0f,T2=5.01f,T3=9.02f,T4=13.05f,T5=16.605f,T6=20.16f,T7=23.717f,T8=27.272f,T9=30.828f,T9b=32.606f,T10=34.384f,T11=41.495f,T12=45.05f,T13=48.606f,T14=52.161f,T15=55.717f,T16=57.05f;
static vector<F>env;static F envAt(F t){F x=t*24;int i=x;if(i<0)return 0;if(i+1>=(int)env.size())return 0;return mix(env[i],env[i+1],x-i);}
static F shake(F t,F k){return (vn(t*7,k*13.7f)-.5f)*2;}
static int shot(F t){return t<T2?1:t<T3?2:t<T4?3:t<T5?4:t<T6?5:t<T7?6:t<T8?7:t<T9?8:t<T9b?9:t<T10?10:t<T11?11:t<T12?12:t<T13?13:t<T14?14:15;}
static V chAt(F u){u=cl(u,0,chain.size()-1.001f);int i=u;return arc(chain[i],chain[i+1],u-i);}
static F chZ(F u){F z=0,w=0;for(int k=-8;k<=8;k++){F g=expf(-k*k/18.f);z+=g*chAt(u+k*.5f).z;w+=g;}return z/w;}
static St state(F t,int sh){St s;s.time=t;F k;V hs(shake(t*.35f,1),shake(t*.35f,2),shake(t*.35f,3));
  switch(sh){
  case 1:{s.mode=WATER;F e=envAt(t);F on=t>=T1-.09f;s.beamTop=t<T1?9*(1-cl((t-T1+.09f)/.09f)):0;s.beam=on*(.30f+1.0f*e+2.2f*expf(-max(0.f,t-T1)*5));s.ripT=max(0.f,t-T1);k=t/T2;F im=expf(-max(0.f,t-T1)*4)*(t>T1);
    s.cam=look(V(-2.2f+.5f*k,-1.5f+2.2f*k,.62f)+hs*(.02f+.1f*im),V(-1.3f+.6f*k,BY,2.55f)+hs*.12f*im,50,0);break;}
  case 2:{s.mode=WATER;F e=envAt(t),q=t-T2;s.beam=.75f+.3f*e;s.ringA=6.2832f*1.02f*eo(0,.6f,q)+.02f;s.ring=.35f+1.0f*e+1.6f*expf(-q*3);s.ripT=max(.0f,t-T1);k=q/(T3-T2);F im=expf(-q*4);
    s.cam=look(V(-.15f,-3.2f-1.3f*k,.75f+.15f*k)+hs*(.02f+.1f*im),V(-.15f,BY,2.35f)+hs*.12f*im,50,0);break;}
  case 3:{k=(t-T3)/(T4-T3);s.win=.6f;s.car=.7f;s.fog=.085f;s.cam=look(V(-24+4*k,-46+7*k,8.6f-.4f*k)+hs*.05f,V(-6+3*k,0,5.0f),44,-.012f);s.expo=1.3f;break;}
  case 4:{k=(t-T4)/(T5-T4);s.win=.7f;s.car=.7f;s.fog=.05f;s.cam=look(V(-.72f+.1f*k,-19+1.6f*k,.17f+.05f*k)+hs*.006f,V(-.45f,-9,1.15f+.25f*k),58,.02f);s.expo=1.15f;break;}
  case 5:{F q=t-T5;k=q/(T6-T5);V a=chain[7];s.win=.5f;s.car=.5f;s.fog=.055f;s.cam=look(a+V(-.5f+.3f*k,-2.5f+.4f*k,1.15f+.1f*k)+hs*.02f,a+V(.25f,1.8f,-.62f),46,0);s.expo=1.1f;break;}
  case 6:{F q=t-T6;k=q/P;F u=9+q*3.3f+q*q*.65f;V h=chAt(u);F y=-46+2*u+.5f;s.win=.6f;s.car=.8f;s.fog=.045f;s.act=.12f;s.cam=look(V(-.5f+.22f*sinf(t*1.3f),y-5.4f+.6f*k,chZ(u-1.5f)*.80f+.25f)+hs*.03f,V(-.5f,y+2.2f,chZ(u+.8f)*.98f),64,.07f*sinf(t*1.7f));s.expo=1.1f;break;}
  case 7:{F q=t-T7;k=q/P;F z=5.6f+12*s5(0,1,k);s.win=.55f*(1-.45f*ss(.5f,1,k));s.car=.6f;s.fog=.05f;s.cam=look(V(-1.5f,-20-10*k,z*.8f)+hs*.05f,V(-.5f,6+16*k,3.6f),50,0);s.expo=1.1f;break;}
  case 8:{F q=t-T8;k=q/P;s.win=.62f;s.fog=.045f;s.wC=V(0,0,0);s.wR=1+q*17+q*q*4;s.wAmt=1.05f*expf(-q*.8f);F im=expf(-q*3.5f);s.cam=look(V(-1.5f+7*k,-30-9*k,14.2f+5*eo(0,1,k))+hs*(.05f+.5f*im),V(-.5f+1.5f*k,22,3.2f)+hs*.3f*im,50,-.03f*k);s.expo=1.02f;break;}
  case 9:{F q=t-T9;k=q/(T9b-T9);s.act=1;s.win=1.1f;s.car=1.3f;s.fog=.035f;s.cam=look(V(-.5f,-26+8*k+3*k*k,.30f+.95f*k)+hs*.015f,V(-.5f,-10+14*k,1.35f+.6f*k),62,-.05f+.1f*k);break;}
  case 10:{F q=t-T9b;k=q/(T10-T9b);s.act=1;s.win=1.15f;s.car=1.3f;s.fog=.02f;F a=.5f+.42f*k;V p(3*k,2*k,25-3.5f*k);s.cam=look(p+V(-.9f*sinf(a),-.9f*cosf(a),0)*5.5f,p*V(1,1,0)+V(0,0,0),50,.25f*k);s.expo=.95f;break;}
  case 11:{F q=t-T10;k=q/(2*P);s.mode=VOID_;F a=-1.9f+.75f*k;F z=mix(-1.3f,3.2f,s5(0,.62f,k)),R=mix(3.6f,25.5f,s5(.05f,.82f,k));s.cam=look(V(R*cosf(a),R*sinf(a),z+.2f)+hs*.03f,V(0,0,mix(-.7f,3.45f,s5(0,.6f,k))),50,0);break;}
  case 12:{F q=t-T11;k=q/P;F off=ss(0,.55f,q);s.win=1.1f*(1-off)+.0f;s.car=1-off;s.act=1-off;s.fog=.05f;s.cam=look(V(.5f,-24+2.2f*k,9.5f-.7f*k)+hs*.04f,V(-.5f,2,3.3f),42,0);s.expo=mix(1,.8f,off);break;}
  case 13:{F q=t-T12;k=q/P;s.dawn=.85f*ss(-.1f,1.2f,q)+.08f;s.win=1.1f;s.car=1;s.fog=.05f;s.wC=V(-.5f,-16,0);s.wR=1+q*30;s.wAmt=1.1f*expf(-q*1.3f);F im=expf(-q*3.5f);s.cam=look(V(-.5f+1.2f*k,-31+13*k,6.6f+1.2f*k)+hs*(.03f+.3f*im),V(3.0f+1.5f*k,8+8*k,5.2f)+hs*.2f*im,56,.05f-.08f*k);s.expo=.92f;break;}
  case 14:{F q=t-T13;k=q/P;F e=ei(0,1,k);s.dawn=.95f;s.act=1;s.win=.8f;s.fog=.034f;F a=.62f-.42f*k;F R=36+12*k;s.cam=look(V(-R*sinf(a),-R*cosf(a),8.2f+7*k*k+4*k),V(6,14,6.2f-1.2f*k),54,0);s.expo=.92f;break;}
  default:{s.mode=VOID_;s.cam=look(V(0,-3.35f,0),V(0,0,0),50,0);}
  }return s;}
static void times(int sh,F t){nt.assign(N.size(),1e9f);
  for(size_t i=0;i<N.size();i++){V p=N[i].p;if(sh==6){F u=(p.y+46-.5f)*.5f,q=u-9;F tq=q<0?q*.3f:(-3.3f+sqrtf(3.3f*3.3f+4*.65f*q))/(2*.65f);F dx=fabsf(p.x+.5f);nt[i]=dx<16?T6+tq+.2f+dx*.07f:1e9f;}
    else if(sh==8){F d=len(V(p.x,p.y,0));nt[i]=T8+(-17+sqrtf(17*17+16*max(d-1,0.f)))/8+.05f*h1(i,4);}
    else if(sh==9||sh==10||sh==14)nt[i]=-10;
    else if(sh==12)nt[i]=-10;
    else if(sh==13)nt[i]=T12+max(len(V(p.x+.5f,p.y+16,0))-1,0.f)/30+.05f*h1(i,4);}}

static void overlay(F t,int sh,const St&s){F fogk=s.fog*.35f;
  if(sh==3){static const F LX[8][3]={{-8,-12,0},{4,-6,0},{-14,-2,0},{9,4,0},{-2,3,0},{16,-3,0},{-21,8,0},{1,-14,0}};
    for(size_t i=0;i<N.size();i++){F b=ss(.86f,1,sinf(t*(1.2f+2*h1(i,1))+h1(i,2)*6.28f));if(b<=0)continue;Proj P_=pj(s.cam,N[i].p);if(P_.z<1)continue;splat(P_.x,P_.y,P_.z,max(1.3f*SC,.05f*s.cam.z*W*.5f/P_.z),V(1,.72f,.42f)*(2.4f*b*expf(-P_.z*.02f)));}
    for(int k=0;k<8;k++){int bi=0;F bd=1e9;for(size_t i=0;i<N.size();i++){F d=len(V(N[i].p.x-LX[k][0],N[i].p.y-LX[k][1],0))-N[i].p.z*.6f;if(d<bd){bd=d;bi=i;}}label(s,20+k,N[bi].p,t,T3+.25f+k*.17f,T4-.15f+.0f*k);}}
  if(sh==5||sh==6||sh==7){F u0=7,uh;if(sh==5)uh=7+2*s5(T5+2.0f,T6,t);else if(sh==6){F q=t-T6;uh=9+q*3.3f+q*q*.65f;}else uh=chain.size()-1.f;
    F fk=.02f;F br=sh==7?.8f*(1-.5f*ss(T7+2,T8,t)):1;V pr=chain[7];int n=(uh-u0)*12;for(int k=1;k<=n;k++){V q=chAt(u0+(F)k/12);F hd=expf(-(uh-u0-(F)k/12)*1.1f);line(s.cam,pr,q,.012f,(V(.12f,.5f,1)*(1.1f)+V(.5f,.8f,1)*(4*hd*(sh<7)))*br,fk);pr=q;}
    for(int i=7;i<=min((int)uh,(int)chain.size()-1);i++){Proj P_=pj(s.cam,chain[i]);if(P_.z<.15f)continue;F k=s.cam.z*W*.5f/P_.z;F on=i==7&&sh==5?ss(T5-.02f,T5+.05f,t)*(1+5*expf(-(t-T5)*2.5f)+.35f*sinf(t*6)):1.f;splat(P_.x,P_.y,P_.z,cl(.045f*k,SC,22*SC),V(.6f,.86f,1)*(2.2f*on*br*expf(-P_.z*fk)));}
    if(sh<7&&uh>7.01f){V h=chAt(uh);Proj P_=pj(s.cam,h);if(P_.z>.1f)splat(P_.x,P_.y,P_.z,cl(.06f*s.cam.z*W*.5f/P_.z,2*SC,26*SC),V(.8f,.95f,1)*7);}}
  if(sh==6)drawNet(s,t,.55f,.8f,.03f,.008f);
  if(sh==8)drawNet(s,t,1.05f,1.6f,.010f,.020f);
  if(sh==9)drawNet(s,t,.75f,1.6f,.03f,.010f);
  if(sh==10)drawNet(s,t,.55f,1.3f,.006f,.016f);
  if(sh==12){F o=1-ss(0,.5f,t-T11);if(o>0)drawNet(s,t,.62f*o,o,.014f,.014f);V p(-.5f,-6,4.6f);Proj P_=pj(s.cam,p);F q=t-T11;F b=ss(.2f,.7f,q)*(.8f+.2f*sinf(q*7))*(1+3*ei(2.6f,P,q));splat(P_.x,P_.y,P_.z,(3.2f+4*ei(2.4f,P,q))*SC,V(.6f,.86f,1)*(5*b),false);splat(P_.x,P_.y,P_.z,(46+60*ei(2.4f,P,q))*SC,V(.06f,.22f,.55f)*(.16f*b),false);}
  if(sh==13)drawNet(s,t,.62f,1.1f,.018f,.013f);
  if(sh==14)drawNet(s,t,.8f,1.3f,.013f,.017f);
  if(sh==11){F k=(t-T10)/(2*P);F g=s5(-.12f,.66f,k)*1.12f;drawTree(s,g,cl((k-.50f)/.42f)*1.0f,t,1.25f*(1+.5f*expf(-fabsf(k-.5f)*12)));
    // 四层：与公司产品生态图一致，自下而上
    static const F Z[4]={-.9f,1.2f,3.3f,5.2f},A[4]={.30f,.42f,.53f,.63f};for(int i=0;i<4;i++){F t0=T10+A[i]*2*P;Proj P_=pj(s.cam,V(0,0,Z[i]));F y=P_.y/SC;F a=ss(t0,t0+.4f,t)*(1-ss(T11-.3f,T11,t));if(a<=0)continue;int Y=y*SC;F x0=330,x1=x0+300*eo(t0,t0+.7f,t);if(Y>=0&&Y<H)for(int x=x0*SC;x<x1*SC;x++)fb[Y*W+x]+=V(.25f,.5f,.8f)*(.5f*a*(1-(x/SC-x0)/300));text(30+i,x0-18-TX[30+i].w,y,t,t0,T11,V(.88f,.93f,1),0,1,.4f,.3f,.02f);}}
  if(sh==15){F q=t-T14;F ck=ss(T15-.12f,T15+.35f,t);F pg=1-ss(T15,T15+.6f,t);F oy=0;
    if(pg>0)for(size_t i=0;i<LPt.size();i++){auto&l=LPt[i];F r=h1(i,1),a0=h1(i,2);V g(floorf((h1(i,3)-.5f)*46)*.28f+(h1(i,5)-.5f)*.02f,1+h1(i,4)*13,0);if(i&1)swap(g.x,a0),g.x=(h1(i,6)-.5f)*13,g.y=1+floorf(h1(i,7)*46)*.28f;g.z=-1.1f+(r<.2f?r*2.5f:0)*h1(i,8);
      F st=.05f+.42f*h1(i,9);F e=s5(st,st+.52f,q/P);V tg=l.p*1.0f+V(0,0,.115f);F sw=(1-e)*e*4;V p=mix(g,tg,e);F an=sw*1.1f;p.x+=sw*.55f*sinf(an*3+r*6.28f);p.z+=sw*(.35f+.5f*r);
      Proj P_=pj(s.cam,p);if(P_.z<.1f)continue;V c=mix(V(.16f,.55f,1)*.8f,l.c*1.0f+V(.01f,.03f,.06f),e);F al=pg*mix(1.f,.55f,e)*ss(0,.25f,q)*(1+.8f*expf(-fabsf(t-T15)*7))*mix(1.f,.7f,e);splat(P_.x,P_.y,P_.z,cl(.0035f*s.cam.z*W*.5f/P_.z,.75f,3),c*al,false);}
    if(ck>0){Proj c0=pj(s.cam,V(0,0,.115f)),c1=pj(s.cam,V(1,0,.115f));F w=(c1.x-c0.x)/SC;logoArt(960,c0.y/SC,w,ck,1.f+1.2f*expf(-max(0.f,t-T15)*3),-.2f+1.9f*ss(T15+.5f,T15+2.4f,t));}}
}
static void titles(F t){V w(.93f,.96f,1.f),c(.55f,.86f,1.f);const F LY=672;
  text(0,960,LY,t,T2+1.05f,T3-.12f,w*1.0f);
  text(1,960,LY+20,t,T3+1.15f,T4-.1f,w);
  text(2,960,LY,t,T4+.7f,T5-.1f,w);
  text(3,960,LY+20,t,T5+.35f,T5+1.85f,w,.035f,0,.45f,.3f);
  text(4,960,LY+20,t,T5+1.95f,T6+.9f,w,.035f,0,.45f,.3f,.03f);
  text(5,960,402,t,T7+1.0f,T8-.02f,w,.05f,0,.6f,.05f);
  text(6,960,402,t,T8+.02f,T9,V(1.5f,1.75f,2.f),.10f,0,.16f,.12f,.0f);
  text(7,960,LY,t,T9+.12f,T9b,w,.03f,0,.25f,.08f,.012f);
  text(8,960,LY,t,T9b+.12f,T10,w,.03f,0,.25f,.08f,.012f);
  text(9,960,LY-50,t,T11+.95f,T12-.12f,w,.04f,0,.6f,.3f);
  text(10,960,LY,t,T12+.7f,T13,w*1.5f,.04f,0,.4f,.1f,.03f);
  text(11,960,LY,t,T13+.45f,T14,w*1.5f,.04f,0,.4f,.1f,.03f);
  text(12,960,628,t,T16-.05f,99,w,.0f,0,.7f,.3f,.05f);
  text(13,960,700,t,T16+.85f,99,V(.55f,.72f,.9f),.0f,0,.7f,.3f,.03f);}

int main(int ac,char**av){ // film start end step scale spp  -> stdout rgb24
  int a=atoi(av[1]),b=atoi(av[2]),stp=atoi(av[3]);SC=atof(av[4]);int spp=atoi(av[5]);W=(int)(1920*SC)/2*2;H=(int)(804*SC)/2*2;fb.resize(W*H);zb.resize(W*H);vector<unsigned char>out(W*H*3);
  city();net();tree();loadText();loadLogo();{FILE*f=fopen("work/env.txt","r");F x;while(fscanf(f,"%f",&x)==1)env.push_back(x);fclose(f);}
  static const F HX[8]={.0625f,.5625f,.3125f,.8125f,.1875f,.6875f,.4375f,.9375f},HY[8]={.17f,.5f,.83f,.06f,.39f,.72f,.28f,.61f};
  for(int f=a;f<b;f+=stp){F t=f/24.f+1e-4f;int sh=shot(t);
    // 快门 180°，朝帧内偏移，跨剪辑点时不取前一镜
    St S[8];for(int k=0;k<spp;k++)S[k]=state(t+(k+.5f)/spp*.5f/24,sh);St M=state(t+.25f/24,sh);
    if(M.mode==VOID_){for(int i=0;i<W*H;i++){fb[i]=V(.0012f,.002f,.004f);zb[i]=1e6;}
      if(sh==11)for(int y=0;y<H;y++)for(int x=0;x<W;x++){F u=(x+.5f)/W-.5f,v=((y+.5f)-H*.5f)/W;fb[y*W+x]+=V(.006f,.018f,.04f)*expf(-(u*u*9+v*v*16));}}
    else{F pix=2/(M.cam.z*W)*.8f;
      #pragma omp parallel for schedule(dynamic,4)
      for(int y=0;y<H;y++)for(int x=0;x<W;x++){V c(0);F zz=0;for(int k=0;k<spp;k++){const St&s=S[k];unsigned rs=hu(x+y*7919u+f*104729u+k*31u);F jx=fr(HX[k]+(spp<8?.13f*k:0)),jy=HY[k];F sx=((x+jx)/W*2-1)/s.cam.z,sy=(1-(y+jy)/H*2)*H/W/s.cam.z;V d=norm(s.cam.f+s.cam.r*sx+s.cam.u*sy);F dp;V q=M.mode==WATER?shadeWater(s.cam.p,d,s,dp):shadeCity(s.cam.p,d,s,pix,dp,rs);fix(q);q.x=min(q.x,14.f);q.y=min(q.y,14.f);q.z=min(q.z,14.f);c+=q;zz=max(zz,dp*dot(d,s.cam.f));}
        fb[y*W+x]=c*(1.f/spp);zb[y*W+x]=zz;}}
    LA.assign(W*H,0);LC.assign(W*H,V(0));LM.assign(W*H,0);times(sh,t);overlay(t,sh,M);{F g=sh==3||sh==4||sh==9||sh==10?.5f:sh==13||sh==14?.62f:0;if(g>0)for(int y=0;y<H;y++){F m=1-g*ss(.60f,.90f,(y+.5f)/H);for(int x=0;x<W;x++)fb[y*W+x]=fb[y*W+x]*m;}}titles(t);
    F fl=0,fade=1;auto hit=[&](F T,F k){if(t>=T-1e-3f)fl+=k*expf(-(t-T)*11);};hit(T1,.35f);hit(T2,.22f);hit(T8,.5f);hit(T12,.6f);hit(T15,.55f);
    if(t<.5f)fade=ss(0,.5f,t);if(t>61.1f)fade=1-ss(61.1f,61.9f,t);
    post(out,f,M.expo,fl,fade,M.dawn>0?.8f:1.f);fwrite(out.data(),1,out.size(),stdout);fflush(stdout);if(getenv("V"))fprintf(stderr,"%d ",f);}
}
