import {data,germany,sky,bands,dot,line,glow,aqua,white,grey,ink,colors,text,at,backdrop,clamp} from './common'
const get=<T extends HTMLElement=HTMLElement>(s:string)=>document.getElementById(s) as T
const canvas=(id:string)=>get<HTMLCanvasElement>(id)
const slider=(id:string)=>get<HTMLInputElement>(id)
const hero=canvas('hero'),chart=canvas('chart'),local=canvas('bands')
const media=matchMedia('(prefers-reduced-motion: reduce)')
const stone=new Image()
stone.src='media/rock.webp'
const w=hero.width,h=hero.height
const background=document.createElement('canvas')
background.width=w;background.height=h
backdrop(background.getContext('2d')!,w,h)
function drawRock(dt:number){
 const c=hero.getContext('2d')!
 c.clearRect(0,0,w,h)
 c.drawImage(background,0,0)
 glow(c,260+dt*90,343,120,'#98c5ff')
 glow(c,1057,189,29,white)
 if(stone.naturalWidth)c.drawImage(stone,4+dt*9,-82,1270,1270)
 c.globalCompositeOperation='destination-in'
 for(const [x,y] of [[w,0],[0,h]]){
  const g=c.createLinearGradient(0,0,x,y)
  g.addColorStop(0,'transparent');g.addColorStop(.16,white);g.addColorStop(.84,white);g.addColorStop(1,'transparent')
  c.fillStyle=g;c.fillRect(0,0,w,h)
 }
 c.globalCompositeOperation='source-over'
 text(c,'ILLUSTRATION   /   99942',w-118,h-69,'21px monospace',grey,'right')
}
drawRock(0)
stone.onload=()=>drawRock(0)
if(stone.complete)drawRock(0)
if(!media.matches){
 const start=performance.now()
 function intro(t:number){
  const f=clamp((t-start)/3900)
  drawRock(1-(1-f)**3)
  if(f<1)requestAnimationFrame(intro)
 }
 requestAnimationFrame(intro)
}
function prepare(can:HTMLCanvasElement){
 const d=Math.min(3,devicePixelRatio||1),cw=can.clientWidth,ch=can.clientHeight
 if(can.width!==Math.round(cw*d))can.width=Math.round(cw*d)
 if(can.height!==Math.round(ch*d))can.height=Math.round(ch*d)
 const ctx=can.getContext('2d')!
 ctx.setTransform(d,0,0,d,0,0)
 return {ctx,cw,ch}
}
const time=slider('time'),sweep=get('sweep')
let raf=0
function stop(){cancelAnimationFrame(raf);raf=0;sweep.textContent='Play path'}
function plot(){
 const {ctx,cw,ch}=prepare(chart)
 sky(ctx,cw,ch,+time.value)
 get('clock').textContent=at(72900+60*Number(time.value))
 time.setAttribute('aria-valuetext',get('clock').textContent+' UTC')
}
sweep.onclick=()=>{
 if(raf){stop();return}
 const start=performance.now()
 const offset=+time.value>129?0:+time.value
 sweep.textContent='Pause'
 function tick(now:number){
  time.value=String(Math.min(130,offset+(now-start)*.0065));plot()
  if(+time.value<130)raf=requestAnimationFrame(tick);else stop()
 }
 raf=requestAnimationFrame(tick)
}
function seek(e:PointerEvent){
 stop()
 const {left,width,height}=chart.getBoundingClientRect()
 const east=128.5-(e.clientX-left-width/2)/Math.min(width/100,height/54)
 let a=0,b=130
 while(b-a>.001){const m=(a+b)/2;if(pathRA(m)>east)a=m;else b=m}
 time.value=String(a);plot()
}
import {sample} from './common'
function pathRA(t:number){return sample(t)[0]}
chart.onpointerdown=e=>{chart.setPointerCapture(e.pointerId);seek(e)}
chart.onpointermove=e=>{if(chart.hasPointerCapture(e.pointerId))seek(e)}
time.oninput=()=>{stop();plot()}
germany.forEach((e,i)=>{
 const b=document.createElement('button')
 b.className='rounded-lg px-1 py-3 bg-white/5 hover:bg-white/10 text-[11px] sm:text-base'
 b.innerHTML='<span style="color:'+colors[i]+'">'+e.name+'</span><br><span class="font-mono text-xs sm:text-sm">'+at(e.sec)+'</span>'
 b.onclick=()=>{stop();time.value=String((e.sec-72900)/60);plot()}
 get('jump').appendChild(b)
})
const region=get<HTMLSelectElement>('region'),shift=slider('shift')
let east=0,north=0
const span=3000
function update(){
 const {ctx,cw,ch}=prepare(local)
 if(!cw||!ch)return
 const events=data[+region.value].events
 const scale=cw/span
 const px=cw/2+east*scale,py=ch/2-north*scale
 bands(ctx,events,cw,ch,span,+shift.value)
 dot(ctx,px,py,12,white);dot(ctx,px,py,9,ink);dot(ctx,px,py,5,white)
 ctx.fillStyle='#080d18dc';ctx.fillRect(8,ch-46,22+500*scale,38)
 line(ctx,18,ch-17,18+500*scale,ch-17,white,2)
 text(ctx,'500 m',18,ch-25,'12px monospace',white)
 const dir=(d:number,a:string,b:string)=>Math.abs(d).toFixed(0)+' m '+(d<0?b:a)
 get('offset').textContent=east||north?dir(east,'E','W')+' · '+dir(north,'N','S'):'Model origin'
 get('amount').textContent=(+shift.value>0?'+':'')+shift.value+' m'
 let score=0
 get('blinks').innerHTML=events.map((e,i)=>{
  const off=e.direct_signed_m-east*e.east-north*e.north+(i===1?Number(shift.value):0)
  const chord=2*Math.sqrt(Math.max(0,170**2-off**2))/e.direct_kms
  if(chord>0)score++
  const a=150-chord/2,b=150+chord/2,h=4+Math.min(e.dip_percent*.92,40)
  return '<div class="mb-4"><div class="flex justify-between gap-1 text-sm items-baseline"><span style="color:'+colors[i]+'">'+e.name+'</span><span class="font-mono">'+at(e.sec)+'</span><strong class="tabular-nums">'+(chord>0?Math.round(chord)+' ms':'Miss')+'</strong></div><svg aria-hidden="true" class="block w-full h-10 mt-1" viewBox="0 0 300 48" preserveAspectRatio="none"><path d="M0 4H'+a+(chord?'V'+h+'H'+b+'V4':'')+'H300" fill="none" stroke="'+colors[i]+'" stroke-width="2" vector-effect="non-scaling-stroke"/></svg></div>'
 }).join('')
 get('score').textContent=score+' / '+events.length
}
function move(e:PointerEvent){
 const q=local.getBoundingClientRect()
 east=Math.round(((e.clientX-q.left)/q.width-.5)*span)
 north=Math.round((q.height/2-(e.clientY-q.top))*span/q.width)
 limit()
}
function limit(){
 east=Math.max(-1500,Math.min(1500,east));north=Math.max(-1290,Math.min(1290,north))
 update()
}
function reset(){east=north=0;shift.value='0';update()}
local.onpointerdown=e=>{local.setPointerCapture(e.pointerId);move(e)}
local.onpointermove=e=>{if(local.hasPointerCapture(e.pointerId))move(e)}
local.onkeydown=e=>{
 const step=e.shiftKey?100:25
 switch(e.key){
 case 'Home':reset();break
 case 'ArrowUp':north+=step;break
 case 'ArrowDown':north-=step;break
 case 'ArrowLeft':east-=step;break
 case 'ArrowRight':east+=step;break
 default:return
 }
 e.preventDefault();limit()
}
region.onchange=reset
get('reset').onclick=reset
shift.oninput=update
new ResizeObserver(plot).observe(chart)
new ResizeObserver(update).observe(local)
plot();update()
document.fonts.ready.then(()=>{plot();update()})
const dialog=get<HTMLDialogElement>('dialog'),video=get<HTMLVideoElement>('video')
get('play').onclick=()=>{stop();dialog.showModal();video.currentTime=0;video.play().catch(()=>{})}
get('stop').onclick=()=>{video.pause();dialog.close()}
dialog.onclick=e=>{if(e.target===dialog)dialog.close()}
dialog.onclose=()=>video.pause()
get('share').onclick=async()=>{
 const url='https://kapersky1337.github.io/sky-crossings/'
 if(navigator.share){
  try{await navigator.share({url,title:document.title});return}catch(e){if((e as Error).name==='AbortError')return}
 }
 try{await navigator.clipboard.writeText(url);get('msg').textContent='Link copied';setTimeout(()=>{get('msg').textContent=''},2500)}
 catch{window.prompt('Copy the link',url)}
}
