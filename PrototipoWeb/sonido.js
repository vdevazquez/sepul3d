// Síntesis local. El audio sólo se activa a partir de un gesto.
export class Sound{
 constructor(){this.level=4.8;this.seq=0;this.seed=70441;this.cascos=0;this.lastBell=-20;this.theme=-80;this.enabled=true}
 init(){
  if(!this.enabled||!window.AudioContext)return
  if(this.c){if(this.c.state==='suspended')this.c.resume();return}
  let c=this.c=new AudioContext(),out=this.out=c.createGain()
  const limiter=c.createDynamicsCompressor()
  limiter.threshold.value=-12;limiter.knee.value=9;limiter.ratio.value=8
  limiter.attack.value=.002;limiter.release.value=.13
  out.gain.value=this.level;out.connect(limiter).connect(c.destination)
  this.buffer=c.createBuffer(1,c.sampleRate*3,c.sampleRate)
  let a=this.buffer.getChannelData(0),j=1300
  for(let i=0;i<a.length;i++){j=j*16807%2147483647;a[i]=j/1073741824-1}
  this.air=this.noise(0,0,.048,380,'lowpass',-.32)
  this.leaves=this.noise(0,0,.018,1300,'bandpass',.58)
  this.echo=c.createDelay(.4);this.echo.delayTime.value=.084
  this.echoVol=c.createGain();this.echoVol.gain.value=.09;this.echo.connect(this.echoVol).connect(out)
 }
 set(on){this.enabled=on;if(on)this.init();if(this.out)this.out.gain.setTargetAtTime(on?this.level:0,this.c.currentTime,.025)}
 env(src,delay,length,gain,pan=0){
  let c=this.c,t=c.currentTime+delay,g=c.createGain(),p=c.createStereoPanner()
  p.pan.value=pan;src.connect(g).connect(p).connect(this.out)
  if(length){
    g.gain.setValueAtTime(.00002,t);g.gain.linearRampToValueAtTime(gain,t+.007)
    g.gain.exponentialRampToValueAtTime(.00002,t+length)
    if(this.echo)p.connect(this.echo)
  }else g.gain.value=gain
  return g
 }
 noise(delay,len,vol,hz,type='bandpass',pan=0){
  let c=this.c,n=c.createBufferSource(),f=c.createBiquadFilter();n.buffer=this.buffer;n.loop=!len
  f.type=type;f.frequency.value=hz;f.Q.value=.7;n.connect(f)
  const g=this.env(f,delay,len,vol,pan);n.start(c.currentTime+delay,this.random()*1.5)
  if(len)n.stop(c.currentTime+delay+len)
  return {g,f}
 }
 tone(hz,vol,len,delay=0,pan=0,bend=1){
  const c=this.c,o=c.createOscillator(),t=c.currentTime+delay
  o.frequency.setValueAtTime(hz,t);o.frequency.exponentialRampToValueAtTime(hz*bend,t+len)
  this.env(o,delay,len,vol,pan);o.start(t);o.stop(t+len)
 }
 chime(base=628,k=.035,pan=0){
  if(!this.enabled||!this.c)return
  for(const [a,b,d] of [[1,1,.92],[2.013,.44,.67],[3.14,.28,.37],[4.62,.08,.28]])this.tone(base*a,k*b,d,0,pan)
 }
 random(){return (this.seed=this.seed*16807%2147483647)/2147483647}
 cloth(g=.07){
  if(!this.enabled||!this.c)return
  this.noise(0,.35,g,1650,'bandpass',-.22)
  this.noise(.104,.49,g*.6,590,'bandpass',.25)
 }
 drop(){
  if(!this.enabled||!this.c)return
  this.tone(138,.104,.29,0,.2,.39);this.noise(.008,.44,.28,246,'lowpass',.19)
  this.noise(.03,.37,.11,1620,'bandpass',.21)
  this.cloth(.085)
 }
 foot(stairs=false,k=1,pie=null){
  if(!this.enabled||!this.c)return
  this.seq++
  const pan=(pie??this.seq)%2?.13:-.13,f=.91+.16*this.random()
  this.tone((stairs?147:113)*f,.098*k,.18,0,pan,.41)
  this.noise(.006,.145,.29*k,(stairs?875:463)*f,'bandpass',pan)
  this.noise(.038,.17,.061*k,1510*f,'bandpass',pan)
  this.noise(.117,.25,.034*k,2280*f,'bandpass',pan)
  if(this.seq%2===0)this.cloth(.029*k)
 }
 casco(casco,near,pan,n=1){
  if(!this.enabled||!this.c)return
  const f=1+.026*(casco-1.5)
  ++this.cascos
  this.tone(261*f,.12*near*n,.13,0,pan,.51)
  this.noise(.012,.14,.118*near*n,1200*f,'bandpass',pan)
 }
 tick(dt,t,z,v,mv,range,pan,narrow,stairs,flock,apoyos){
  if(!this.enabled||!this.c||this.c.state!=='running')return
  const c=this.c
  this.air.f.frequency.setTargetAtTime(270+(z-76)*8+45*Math.cos(t*.56),c.currentTime,.35)
  this.air.g.gain.setTargetAtTime(Math.max(.02,.041+(z-74)*.0011+.012*Math.sin(t*.62)),c.currentTime,.1)
  this.echoVol.gain.setTargetAtTime(narrow?.245:.056,c.currentTime,.12)
  this.leaves.g.gain.setTargetAtTime((narrow?.0023:.006)*(1.6+.64*Math.cos(t*.74)),c.currentTime,.23)
  // La pendiente y el giro ya modifican el ciclo de los pies. El firme decide el timbre.
  for(const pie of apoyos.elvira)this.foot(stairs,v>2?1.13:v>.42?1:.6,pie)
  if(apoyos.mula.length&&range<28){
    const near=1/(1+range*.22)
    for(const casco of apoyos.mula)this.casco(casco,near,pan,1/Math.sqrt(apoyos.mula.length))
    if(t-this.lastBell>2.65){this.chime(783,.04*near,pan);this.lastBell=t}
  }
  if(flock<16&&t-this.lastBell>3.1){this.chime(1012,.038/(1+flock*.3));this.lastBell=t}
  if(t-this.theme>72){
   this.theme=t
   for(const [i,n] of [0,7,12,10,7,5,3,0].entries()){
    const f=146.83*2**(n/12),delay=i*.81+Math.floor(i/4)*1.56
    this.tone(f,.028,2.1,delay,-.32);this.tone(f*2.003,.009,.78,delay,.22);this.tone(f*3.007,.004,.28,delay)
   }
  }
 }
}
