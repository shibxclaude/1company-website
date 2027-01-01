# 第一集配乐与音效
s=lambda k:S[k]['a']; e=lambda k:S[k]['b']
A,B,C,D,E_,F,G,I_,H=[x['name'] for x in EP['scenes']]
put(noise(e(A)-s(A),900,6000,flat),s(A),-46)
music('panthalassa',s(B),e(B)+3,0,-1); music('eunoia',s(C)+1,Q('其实这个时候')-1,0,-1); put(pad(e(D)-s(D),(98,146.8,196,233.1)),s(D),-33)
music('eunoia',Q('晚上回到宿舍')-2,e(D)+2,190,-2); put(pad(e(E_)-s(E_),(130.8,196,261.6,392)),s(E_),-34)
music('panthalassa',Q('这种只用两个数字')-1,Q('这条路以前')+2,128,-2); music('eunoia',Q('后来办训练班')-3,Q('三百多人听起来')+2,84,-1)
music('panthalassa',Q('大家就一边办')-1,Q('这些人后来分到')+8,210,-2); music('eunoia',Q('1958年8月1日')-3,EP['dur'],342.6-(EP['dur']-Q('1958年8月1日')+3) if EP['dur']-Q('1958年8月1日')<338 else 0,0,3,4)
# 今天
put(key(),Q('按下回车'),-14); put(boom(60,2),Q('按下回车')+.03,-24); put(bell(988,1.6),Q('排到了一起'),-28)
for i in range(4): put(switch(i%2),Q('不到一秒钟')-.5+i*.29,-28)
put(noise(4,200,3000,rise),Q('七十年')-.6,-28); put(boom(),Q('七十年')+2.3,-18)
# 序
put(bead(),Q('一个圆。')+.7,-6); put(boom(),Q('一个圆。')+.7,-18)
for k in('有，或者没有','开，或者关','是，或者不是'): put(switch(1),Q(k),-22,-.2); put(switch(0),Q(k)+1,-24,.2)
sea=noise(e(B)-Q('时代是海')+2.5,150,2500,lambda p:np.minimum(1,p*7)*np.minimum(1,(1-p)*9)*(.62+.38*np.sin(p*2*np.pi*5))); put(sea,Q('时代是海')-2,-30,-.2)
# 算盘
def beads(a,b,rate,db=-27):
    t=a
    while t<b: put(bead(rng.uniform(.88,1.14)),t,db+6-rng.random()*7,rng.uniform(-.7,.7)); t+=rng.exponential(1/rate)
put(bead(),s(C)+1,-6); beads(s(C)+2,Q('十三根档'),3); beads(Q('店铺拿它'),Q('打得熟的人'),9,-30); beads(Q('打得熟的人'),Q('一家商号一天')-1.4,16,-29); put(boom(),Q('也难了起来'),-18)
put(noise(9,80,600,flat),Q('一座水坝')-.3,-30); put(noise(6,500,5000,hump),Q('明天的风')-.5,-27); put(noise(7,60,900,rise),Q('后来要造火箭')-.3,-23); put(boom(38,3),Q('中间错了一位'),-16); put(bell(233,2),Q('中间错了一位'),-26)
for i in range(60): put(switch(i%2),Q('用电来算题')-.4+i*.09,-36,rng.uniform(-.8,.8))
# 算题人
beads(Q('遇到特别大的题目'),Q('人算久了难免'),12,-33); beads(Q('如果你那时候'),Q('现在回头看'),26,-31); put(bell(207,2),Q('对不上，就'),-26)
for i in range(26): put(switch(0),Q('他们手边有算盘')-.2+i*.29,-33)
for k in('题目从一头送进去','中间有人分工','有人核对','答案从另一头'): put(bell(588,1.6),Q(k),-27)
# 灯泡
for k in('哪盏灯亮着','只亮最右边','只亮第二盏','两盏一起亮','第三、第四','给每个字编一个号','说到底都是','自动接通'): put(switch(1),Q(k),-20)
for k in('灭着的就不算','和断开的'): put(switch(0),Q(k),-20)
q=Q('八盏灯能数到'); [put(switch(i%2),q+(i/36)**.5*1.0,-34,rng.uniform(-.5,.5)) for i in range(0,250,3)]
for i in range(12): put(bell((523,784)[i%2],.7),Q('记住号码')+i*.09,-34)
put(bell(392),Q('就是十三'),-25); put(bell(392,3),Q('才真正用了')+2,-22); put(boom(),Q('才真正用了')+2,-20)
# 三个人
put(noise(Q('1952年')-s(F),200,2500,lambda p:flat(p)*(.5+.5*rng.random(len(p)))),s(F),-36)
for i in range(3): put(bell((262,330,392)[i],2),Q('找到了三位')+i*.35,-27)
for i in range(34): put(noise(.16,2500,8000,hump),Q('要紧的地方，')+i*.24+rng.random()*.05,-36)
put(switch(1),Q('就从头再查')+3.1,-18); put(bell(523),Q('就从头再查')+3.15,-24); put(noise(12,60,500,flat),Q('这条路以前'),-32)
# 紧急措施
for i in range(24): put(key(),s(G)+.8+i*.11+rng.random()*.03,-27,rng.uniform(-.3,.3))
put(boom(),Q('叫作“紧急措施”'),-16)
for i in range(16): put(noise(.12,3000,9000,hump),Q('把计算机这门课')+1.4+i*.14,-32)
put(noise(12,400,4000,flat),Q('四十年后，在')-.5,-36)
# 五万个焊点
put(pad(e(I_)-s(I_),(110,164.8,220,329.6)),s(I_),-33)
for i in range(40): put(noise(.14,2500,8000,hump),s(I_)+1+i*.17+rng.random()*.05,-36)
for i,k in enumerate(('八百个电子管','一万个接触点','五万个焊点')): put(boom(52-i*5,2),Q(k),-19); [put(switch(1),Q(k)+j*.05,-36,rng.uniform(-.8,.8)) for j in range(20)]
put(bell(207,2),Q('只要有一个没有'),-25); put(noise(Q('到了第二年五月')-Q('最让人头疼的'),90,420,flat),Q('最让人头疼的'),-27); put(bell(233,1.5),Q('一个小麻点'),-26)
put(boom(44,3),Q('5月31日凌晨'),-19); [put(bell(784,.6),Q('从头到尾检查')+i*.12,-34,rng.uniform(-.6,.6)) for i in range(16)]
# 三十次
put(noise(3,50,300,rise),Q('在中关村的机房')-1,-20); put(boom(50,5),Q('在中关村的机房')+1.8,-16)
for i in range(120): put(switch(0),Q('在中关村的机房')+2+i*.13,-38,rng.uniform(-.8,.8))
q=Q('一秒钟”'); [put(switch(1),q+i/30,-25,np.sin(i)*.5) for i in range(30)]
put(boom(),Q('中国从此有了')+1.4,-14); put(bell(392,3.4),Q('中国从此有了')+1.4,-20)
put(noise(1.2,300,4000,rise),Q('一千八百次')-1.1,-25); put(boom(38,3),Q('六十年代')+1.4,-17); put(bell(784),Q('新的机器用晶体管')+1.6,-25)
put(bell(523,3),Q('有了！'),-20); put(boom(),Q('每秒能算一万次')+.1,-18); [put(bell(588,1.2),Q('从这时候起')+.9+i*.15,-29) for i in range(5)]
put(bell(523,4),Q('功勋机'),-20); put(bell(784,4),Q('功勋机')+.25,-24)
q=Q('那时候跟机器'); [put(switch(0),q+i*.11,-36,rng.uniform(-.6,.6)) for i in range(70)]
put(switch(1),Q('有孔的地方'),-18); put(switch(0),Q('没有孔的地方'),-22); put(bead(),Q('下一集')+.4,-12); put(boom(),Q('下一集')+.4,-18)
