import './rotation'
declare const LAB:{jpl:number[][],esa:number[][],joint:number[][]}
const byId=(id:string)=>document.getElementById(id)!
const input=(id:string)=>byId(id) as HTMLInputElement
const grid=byId('traces') as HTMLCanvasElement
const mix=input('mix')
const size=byId('size') as HTMLSelectElement
const names='ABCDEFG'
const cap=(x:number)=>Math.max(0,Math.min(x,1))
function plot(){
 const dpr=Math.min(devicePixelRatio,3)
 const w=grid.clientWidth,h=grid.clientHeight
 grid.width=Math.round(w*dpr)
 grid.height=Math.round(h*dpr)
 const c=grid.getContext('2d')!
 c.scale(dpr,dpr)
 const u=Number(mix.value)/1000
 const r=Number(size.value)/2
 const x=(a:number)=>34+cap(a)*(w-52)
 const matched:string[]=[]
 const step=h/7
 let nearest=Infinity, best=0
 c.textBaseline='middle'
 for(let i=0;i<7;i++){
  const j=LAB.jpl[i],e=LAB.esa[i]
  const y=step*(i+.5)
  const lower=Math.max(...j.map((v,k)=>(v-r)/(v-e[k])))
  const upper=Math.min(...j.map((v,k)=>(v+r)/(v-e[k])))
  const miss=Math.max(...j.map((v,k)=>Math.abs(v*(1-u)+e[k]*u)))
  if(miss<nearest){nearest=miss;best=i}
  const hit=miss<r
  if(hit)matched.push(names[i])
  c.fillStyle=hit?'#70efdc':'#bdcce0'
  c.font='600 15px DM, sans-serif'
  c.fillText(names[i],3,y)
  c.fillStyle='#ffffff1d'
  c.fillRect(x(0),y-1,x(1)-x(0),2)
  if(upper>lower){
   c.fillStyle=hit?'#70efdc':'#87a8d5'
   if(hit){c.shadowColor='#41ddc077';c.shadowBlur=18}
   c.beginPath()
   c.roundRect(x(lower),y-7,x(upper)-x(lower),14,7)
   c.fill()
   c.shadowBlur=0
  }
 }
 c.fillStyle=matched.length?'#fff':'#ffc58e'
 c.fillRect(x(u)-1.1,2,2.2,h-4)
 for(let i=0;i<7;i++){
  const hit=matched.includes(names[i])
  c.beginPath()
  c.arc(x(u),step*(i+.5),hit?6:4,0,2*Math.PI)
  c.strokeStyle=hit?'#0e182a':'#fff'
  c.fillStyle=hit?'#fff':'#0e182a'
  c.lineWidth=2
  c.fill();c.stroke()
 }
 byId('winner').textContent=matched.length?(matched.length>1?'Cameras ':'Camera ')+matched.join(' + '):'No triple alignment'
 byId('winner').style.color=matched.length?'#70efdc':'#ffc58e'
 byId('blend').textContent=Math.round(1000*u)/10+'% toward ESA fit'
 mix.setAttribute('aria-valuetext',byId('blend').textContent||'')
 byId('hits').textContent='Best camera '+names[best]+'. Its most distant sightline passes '+nearest.toFixed(1)+' m from the model centre. The assumed radius is '+r+' m.'
}
function forecast(){
 const axis=input('axis'),time=input('time')
 axis.disabled=!input('useAxis').checked
 time.disabled=!input('useTime').checked
 byId('axisVal').textContent=axis.disabled?'Off':axis.value+' m'
 byId('timeVal').textContent=time.disabled?'Off':time.value+' ms'
 let matrix=LAB.joint
 // Sequential scalar observations, independent errors in metres and milliseconds.
 for(const [j,field] of [[0,axis],[3,time]] as const){
  if(field.disabled)continue
  const variance=matrix[j][j]+Number(field.value)**2
  matrix=matrix.map((row,a)=>row.map((v,b)=>v-matrix[a][j]*matrix[j][b]/variance))
 }
 const el=byId('forecastBars')
 el.replaceChildren()
 for(const i of [1,2]){
  const prior=Math.sqrt(LAB.joint[i][i])
  const after=Math.sqrt(matrix[i][i])
  const box=document.createElement('div')
  box.className='mt-6'
  const line=document.createElement('div')
  line.className='flex items-center justify-between flex-wrap gap-1 mb-2'
  const caption=document.createElement('span')
  caption.textContent=i===1?'Mu¹ Cancri':'RT Aurigae'
  const value=document.createElement('strong')
  value.className='text-mint font-mono text-sm'
  value.textContent=prior.toFixed(0)+' → '+after.toFixed(1)+' m'
  const bar=document.createElement('div')
  bar.className='h-3 rounded-full bg-[#445675]'
  bar.style.width=(prior/380*100)+'%'
  const shrink=document.createElement('div')
  shrink.className='h-3 rounded-full bg-mint transition-[width] duration-200 motion-reduce:transition-none'
  shrink.style.width=(after/prior*100)+'%'
  bar.append(shrink);line.append(caption,value);box.append(line,bar);el.append(box)
 }
}
byId('left').onclick=()=>{mix.value='0';plot()}
byId('right').onclick=()=>{mix.value='1000';plot()}
byId('gap').onclick=()=>{size.value='300';mix.value='867';plot()}
for(const field of [size,mix])field.oninput=plot
for(const id of ['axis','time','useAxis','useTime'])input(id).oninput=forecast
new ResizeObserver(plot).observe(grid)
document.fonts.ready.then(plot)
plot();forecast()
