import {backdrop,sky,bands,ease,text,glow,dot,line,colors,aqua,white,grey,ink,at,germany} from './common'
const can=document.querySelector('canvas')!,c=can.getContext('2d')!
const rock=document.querySelector('img')!
const bg=document.createElement('canvas')
bg.width=1080;bg.height=1920;backdrop(bg.getContext('2d')!,1080,1920)
const high=(t:string,y:number,size:number,color=white)=>text(c,t,540,y,'600 '+size+'px DM, sans-serif',color,'center')
const mid=(t:string,y:number,size:number,color=grey)=>text(c,t,540,y,'400 '+size+'px DM, sans-serif',color,'center')
const label=(t:string,y:number,color=aqua)=>text(c,t,540,y,'31px monospace',color,'center')
function draw(s:number){
 c.fillStyle=ink;c.fillRect(0,0,1080,1920)
 if(s<5.5||s>=23){
  const start=s<5.5,t=start?s/5.5:(s-23)/5
  c.drawImage(bg,0,0)
  glow(c,1000-950*t,890,160,'#91dfff')
  const size=1140+110*t
  c.drawImage(rock,540-size*.5+150*(t-.5),855-size*.5,size,size)
  const g=c.createLinearGradient(0,1020,0,1420);g.addColorStop(0,ink+'00');g.addColorStop(1,ink)
  c.fillStyle=g;c.fillRect(0,1020,1080,900)
  label('13 APRIL 2029     /     99942 APOPHIS',198)
  high(start?'One asteroid.':'Three blinks?',365,109)
  high(start?'Three blinks?':'One night.',1445,114,aqua)
  mid(start?'One camera in western Germany.':'Explore the calculation.',1550,49,white)
  mid(start?'An illustrated flyby prediction':'Model only  ·  External review pending',1638,38)
 }else if(s<12){
  const m=(s-5.5)*20
  label('01     /     THE SKY OVER GERMANY',212)
  high('107 minutes.',422,116)
  mid('Three stars along one path.',527,55,white)
  c.save();c.translate(38,651);sky(c,1004,608,m);c.restore()
  label(at(72900+60*m)+' UTC',1334,white)
  mid('Apophis could briefly block their light.',1500,43,white)
  mid('JPL Horizons  ·  Sky positions accelerated',1590,33)
 }else if(s<17.5){
  label('02     /     MODELLED LIGHT LOSS',210)
  high('Faster than',407,108)
  high('an eye blink.',520,108,aqua)
  germany.forEach((r,i)=>{
   const y=770+i*257,f=ease((s-12.25-i*.85)/1.2),p=y+58
   text(c,r.name,90,y,'500 47px DM',white)
   text(c,Math.round(r.chord_ms)+' ms',985,y,'600 51px DM',colors[i],'right')
   let last=p
   for(let j=0;j<900*f;j++){
    const next=p+(Math.abs(j-450)<r.chord_ms*2.4?r.dip_percent*3.45:0)
    line(c,j+90,last,j+91,next,colors[i],5)
    last=next
   }
  })
  mid('Apophis still shines during each dip.',1550,44,white)
  mid('Illustrative light curves  ·  340 m disk',1634,36)
 }else{
  label('03     /     THE CATCH',212)
  high('A moving target.',417,95)
  mid('Projected shadows at one test location',533,42)
  c.save();c.translate(80,648);c.beginPath();c.rect(0,0,920,600);c.clip();bands(c,germany,920,600,3600,900*ease((s-19)/2.35));dot(c,460,300,20,ink);dot(c,460,300,11,white);c.restore()
  mid('A small orbit change can spoil the view.',1370,44,white)
  high('The uncertainty spans kilometres.',1490,47,aqua)
  mid('One track shifted to show sensitivity.',1592,36)
 }
 label('ZEEL PATEL     /     SKY CROSSINGS',1779,grey)
}
function cover(){
 can.width=1200;can.height=630
 c.drawImage(bg,0,-470,1200,2133)
 glow(c,695,209,139,'#9edbff')
 c.drawImage(rock,595,-15,668,668)
 text(c,'13 APRIL 2029   /   APOPHIS',65,99,'23px monospace',aqua)
 text(c,'One asteroid.',60,258,'600 82px DM')
 text(c,'Three blinks?',60,362,'600 82px DM',aqua)
 text(c,'Zeel Patel    /    Sky Crossings',65,547,'500 29px DM',white)
 const url=can.toDataURL('image/jpeg',.95)
 can.width=1080;can.height=1920
 return url.split(',')[1]
}
Object.assign(window,{draw:(s:number)=>{draw(s);return can.toDataURL('image/jpeg',.92).split(',')[1]},cover})
