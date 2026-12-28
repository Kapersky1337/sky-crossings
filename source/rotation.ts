declare const SHAPE_DATA:string
declare const LAYOUTS:Record<string,{miss:number,grid_indices:number[]}>
const elm=(name:string)=>document.getElementById(name)!
const field=(id:string)=>elm(id) as HTMLInputElement
const diagram=elm('radar') as HTMLCanvasElement
const bytes=Uint8Array.from(atob(SHAPE_DATA),ch=>ch.charCodeAt(0))
const start=new DataView(bytes.buffer).getUint32(12,true)+28
const vertex=new Float32Array(bytes.buffer,start,6000)
const faces=new Uint16Array(bytes.buffer,start+24000,11988)
const centre=[5.16214379,-2.35310837,-.07633237]
const inner=124.152363971
const total=field('count')
const extra=field('extra')
const twist=field('twist')
const sw=diagram.width,sh=diagram.height
const scale=sw/510
const cx=sw/2,cy=sh/2
function render(){
 const c=diagram.getContext('2d')!
 const angle=Number(twist.value)*Math.PI/180
 const a=Math.sin(angle),b=Math.cos(angle)
 const p:number[][]=[]
 for(let i=0;i<vertex.length;i+=3){
  const x=vertex[i]-centre[0],y=vertex[i+1]-centre[1],z=vertex[i+2]-centre[2]
  const u=x*b-z*a,v=x*a+z*b
  p.push([u,.8*y-.6*v,.6*y+.8*v])
 }
 const triangles:number[]=[]
 for(let i=0;i<faces.length;i+=3)triangles.push(i)
 const depth=(i:number)=>p[faces[i]][2]+p[faces[i+1]][2]+p[faces[i+2]][2]
 triangles.sort((a,b)=>depth(a)-depth(b))
 c.clearRect(0,0,sw,sh)
 c.save()
 c.translate(cx,cy)
 c.scale(scale,-scale)
 for(const i of triangles){
  const [x,y,z]=p[faces[i]],[x1,y1,z1]=p[faces[i+1]],[x2,y2,z2]=p[faces[i+2]]
  const nx=(y1-y)*(z2-z)-(z1-z)*(y2-y)
  const ny=(z1-z)*(x2-x)-(x1-x)*(z2-z)
  const nz=(x1-x)*(y2-y)-(y1-y)*(x2-x)
  if(nz<=0)continue
  const light=Math.max(0,(-.6*nx+.7*ny+.38*nz)/Math.hypot(nx,ny,nz))
  const l=18+light*166
  c.fillStyle=c.strokeStyle='rgb('+l+','+(l+13)+','+(l+31)+')'
  c.lineWidth=.55
  c.beginPath();c.moveTo(x,y);c.lineTo(x1,y1);c.lineTo(x2,y2)
  c.closePath();c.stroke();c.fill()
 }
 const d=LAYOUTS[total.value].miss
 const limit=d+Number(extra.value)
 const margin=inner-limit
 const col=margin>0?'#70efdc':'#ffba8b'
 c.beginPath();c.arc(0,0,inner,0,Math.PI*2)
 c.fillStyle='#0b20318c';c.fill()
 c.lineWidth=1.9;c.strokeStyle='#70efdc';c.stroke()
 c.beginPath();c.arc(0,0,3,0,Math.PI*2);c.fillStyle='#ffffff';c.fill()
 c.beginPath();c.moveTo(-242,limit);c.lineTo(242,limit)
 c.strokeStyle='#06131c';c.lineWidth=5;c.stroke()
 c.strokeStyle=col;c.lineWidth=2.2;c.stroke()
 c.restore()
 elm('orientation').textContent=twist.value+'°'
 elm('countVal').textContent=total.value
 elm('extraVal').textContent=extra.value+' m'
 elm('clearance').textContent=Math.abs(margin).toFixed(1)+' m '+(margin>0?'inside':'outside')
 elm('clearance').style.color=col
 elm('descriptor').textContent='The largest required offset is '+d.toFixed(1)+' m before added error. '+(margin>0?'This line crosses the inner sphere at every rotation.':'Outside the sphere, a crossing can depend on orientation.')
}
for(const f of [twist,total,extra])f.oninput=render
elm('stress').onclick=()=>{total.value='13';extra.value='55';render()}
render()
