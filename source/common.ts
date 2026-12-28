export type Blink={name:string,hip:number,sec:number,star_alt:number,sun_alt:number,major_km:number,minor_km:number,east:number,north:number,direct_signed_m:number,direct_kms:number,chord_ms:number,dip_percent:number}
export type Collection={case:string,events:Blink[]}
declare const TABLE:Collection[],SKY:number[][],STARS:number[][]
export const data=TABLE
export const path=SKY
export const stars=STARS
export const germany=data[0].events
export const colors=['#70efdc','#ffc58e','#c2aeff']
export const white='#f4f7fa',grey='#abb8ce',ink='#080d18',aqua=colors[0]
export type C=CanvasRenderingContext2D
export function text(c:C,t:string,x:number,y:number,font:string,color=white,align:CanvasTextAlign='left'){
 c.font=font;c.fillStyle=color;c.textAlign=align;c.fillText(t,x,y)
}
export function line(c:C,x:number,y:number,a:number,b:number,color:string,size=1){
 c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.strokeStyle=color;c.lineWidth=size;c.stroke()
}
export function dot(c:C,x:number,y:number,r:number,color:string){
 c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()
}
export function glow(c:C,x:number,y:number,r:number,color:string){
 const g=c.createRadialGradient(x,y,0,x,y,r)
 g.addColorStop(0,'#ffffff');g.addColorStop(.035,color);g.addColorStop(.19,color+'75');g.addColorStop(1,color+'00')
 c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)
 dot(c,x,y,r*.067,white)
}
export function backdrop(c:C,w:number,h:number){
 const g=c.createRadialGradient(w*.35,h*.27,2,w*.4,h*.28,h*.65)
 g.addColorStop(0,'#263a57');g.addColorStop(.5,'#101e33');g.addColorStop(1,ink)
 c.fillStyle=g;c.fillRect(0,0,w,h)
 let n=1127
 const rand=()=>{n=n*16807%2147483647;return n/2147483647}
 for(let i=0;i<1800;i++){
  c.globalAlpha=.12+.7*rand()
  dot(c,rand()*w,rand()*h,.55+1.8*Math.pow(rand(),6),rand()>.75?'#fbdaa6':'#ccddff')
 }
 c.globalAlpha=1
}
export const clamp=(v:number)=>Math.min(1,Math.max(v,0))
export const ease=(v:number)=>{const x=clamp(v);return x*x*(3-2*x)}
export function at(t:number){
 const sec=Math.round(t)%86400
 return [Math.floor(sec/3600),Math.floor(sec%3600/60),sec%60].map(z=>String(z).padStart(2,'0')).join(':')
}
export function sample(j:number){
 const m=Math.min(path.length-1,Math.max(0,j))
 const a=path[Math.floor(m)],b=path[Math.ceil(m)]
 return a.map((v,k)=>v+(b[k]-v)*(m%1))
}
export function sky(c:C,w:number,h:number,minute:number){
 const scale=Math.min(w/100,h/54)
 const point=([ra,de]:number[])=>[w*.5+(128.5-ra)*scale,h*.5+(13.5-de)*scale]
 c.save()
 c.fillStyle=ink;c.fillRect(0,0,w,h)
 for(let i=0;i<stars.length;i++){
  const [x,y]=point(stars[i])
  const m=stars[i][2]
  c.globalAlpha=Math.min(.92,1.4-m*.16)
  dot(c,x,y,Math.max(.75,(6.65-m)*scale*.08),white)
 }
 c.globalAlpha=1
 const fs=Math.max(14,w/36)
 for(let j=1;j<path.length;j++){
  const [x,y]=point(path[j-1]),[a,b]=point(path[j])
  line(c,x,y,a,b,j<=minute?white:'#607590',Math.max(1.4,w/380))
 }
 germany.forEach((e,i)=>{
  const [x,y]=point(sample((e.sec-72900)/60))
  const col=colors[i]
  const z=i===0?-1:1
  line(c,x,y,x,y+z*fs*1.32,col,w/750)
  glow(c,x,y,fs*1.8,col)
  text(c,e.name,x,y+(i===0?-1.64:2.43)*fs,'600 '+fs+'px DM, sans-serif',col,'center')
 })
 const [xx,yy]=point(sample(minute))
 dot(c,xx,yy,fs*.42,ink);dot(c,xx,yy,fs*.29,white)
 c.restore()
}
export function bands(c:C,events:Blink[],w:number,h:number,span:number,extra=0){
 const sc=w/span
 c.fillStyle='#0e182a';c.fillRect(0,0,w,h)
 for(let i=-8;i<=8;i++){
  const d=i*250*sc
  line(c,0,h/2+d,w,h/2+d,'#ffffff11')
  line(c,w/2+d,0,w/2+d,h,'#ffffff11')
 }
 events.forEach((e,i)=>{
  const a=e.east,b=e.north
  const l=Math.hypot(a,b)
  const mid=(e.direct_signed_m+(i===1?extra:0))/l
  const x=w/2+mid*a/l*sc,y=h/2-mid*b/l*sc
  const [u,v]=[b/l*w*2,a/l*w*2]
  line(c,x-u,y-v,x+u,y+v,colors[i]+'37',340/l*sc)
  line(c,x-u,y-v,x+u,y+v,colors[i],Math.max(1.4,w/550))
 })
}
