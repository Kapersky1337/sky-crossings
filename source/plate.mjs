import {chromium} from 'playwright'
import {resolve} from 'node:path'
import {readFileSync,writeFileSync} from 'node:fs'
const b=await chromium.launch({channel:'chrome'})
try{
 const p=await b.newPage()
 await p.goto('file://'+resolve('../experiment/index.html'))
 const grid=JSON.parse(readFileSync('../apophis/network/lab.json','utf8'))
 const jpg=await p.evaluate(async ([grid,webp])=>{
  const rock=new Image()
  rock.src='data:image/webp;base64,'+webp
  await rock.decode()
  await document.fonts.load("italic 86px Instrument")
  await document.fonts.load("600 80px DM")
  const canvas=document.createElement('canvas')
  canvas.width=3200;canvas.height=2160
  const c=canvas.getContext('2d')
  c.scale(2,2)
  const mint='#70efdc',light='#f6f8ff',gray='#bccde4',peach='#ffcb90'
  function type(s,x,y,font,col=light,align='left',spacing=0){
   c.letterSpacing=spacing+'px';c.font=font;c.fillStyle=col;c.textAlign=align;c.fillText(s,x,y)
  }
  const bg=c.createRadialGradient(1260,180,20,1260,180,600)
  bg.addColorStop(0,'#3a5374');bg.addColorStop(1,'#080d18')
  c.fillStyle=bg;c.fillRect(0,0,1600,1080)
  let seed=4817
  function rand(){seed=seed*16807%2147483647;return seed/2147483647}
  for(let i=0;i<650;i++){
   c.fillStyle='rgba(211,235,255,'+rand()*.83+')'
   c.beginPath();c.arc(930+rand()*670,rand()*400,rand()**4*2+.2,0,2*Math.PI);c.fill()
  }
  c.drawImage(rock,1015,-90,555,555)
  type('ASTEROID 99942   /   13 APRIL 2029 UTC',78,76,'500 23px monospace',mint,'left',2)
  type('One asteroid.',74,182,'600 105px DM',light,'left',-6)
  type('Three blinks?',76,298,'italic 132px Instrument',mint,'left',-4)
  type('Could one camera in Germany see three stars dim in 107 minutes?',80,366,'500 30px DM',light,'left',-.5)
  c.fillStyle='#101d31';c.fillRect(0,412,1600,435)
  type('Same test point in the Hunsrück',80,479,'600 42px DM',light,'left',-1.4)
  type('Distance from each sightline to the asteroid centre',80,523,'400 27px DM',gray)
  type('JPL 220',713,586,'600 23px DM',mint,'right')
  type('ESA-based fit',966,586,'600 23px DM',peach,'right')
  type('0',1010,586,'500 22px DM',gray,'center')
  type('170 m',1064,586,'500 22px DM',mint,'left')
  type('1,500 m',1490,586,'500 22px DM',gray,'right')
  const x=m=>1010+m*.32
  c.fillStyle='#70efdc22';c.fillRect(x(0),603,x(170)-x(0),192)
  c.fillStyle=mint;c.fillRect(x(170),603,2,192)
  for(let i=0;i<3;i++){
   let y=642+i*66
   const a=Math.abs(grid.jpl[0][i]),b=Math.abs(grid.esa[0][i])
   type(['20:27','21:42','22:14'][i],80,y,'24px monospace',gray)
   type(['p¹ Leonis','Mu¹ Cancri','RT Aurigae'][i],225,y,'500 30px DM')
   type(a.toFixed(1)+' m',713,y,'600 30px DM',mint,'right')
   type(Math.round(b).toLocaleString('en-US')+' m',966,y,'600 30px DM',peach,'right')
   c.fillStyle='#ffffff28';c.fillRect(x(0),y-11,480,2)
   for(const [dist,col] of [[a,mint],[b,peach]]){
    c.fillStyle=col;c.beginPath();c.arc(x(dist),y-10,8,0,Math.PI*2);c.fill()
   }
  }
  type('Move 2.13 km to the ESA-based test point and the result reverses.',80,911,'600 38px DM',light,'left',-1.1)
  type('Illustrative 340 m disk. Both models use Gaia DR3. No observing site has been confirmed.',80,959,'400 26px DM',gray)
  type('Zeel Patel   /   Sky Crossings',80,1036,'600 25px DM',mint)
  type('JPL Horizons  ·  ESA NEOCC  ·  28 Dec 2026  ·  Independent simulation',1510,1036,'500 23px DM',gray,'right')
  return canvas.toDataURL('image/jpeg',.95).split(',')[1]
 },[grid,readFileSync('../media/rock.webp').toString('base64')])
 writeFileSync('../media/two-models.jpg',Buffer.from(jpg,'base64'))
}finally{await b.close()}
