import {buildSync} from 'esbuild'
import {chromium} from 'playwright'
import {readFileSync as read,writeFileSync as write} from 'node:fs'
import {spawn} from 'node:child_process'
import {resolve} from 'node:path'
import {once} from 'node:events'
const load=n=>read('../apophis/'+n+'.json','utf8')
const js=buildSync({entryPoints:['film.ts'],write:false,minify:true,bundle:true,define:{TABLE:load('study'),SKY:load('sky'),STARS:load('input/stars')}}).outputFiles[0].text
write('render.html','<style>@font-face{font-family:DM;src:url(../media/text.woff2);font-weight:100 900}body{font:12px DM}</style><img src="data:image/webp;base64,'+read('../media/rock.webp').toString('base64')+'" ><canvas width="1080" height="1920"></canvas>Film<script>'+js+'</script>')
const b=await chromium.launch({channel:'chrome'})
try{
 const p=await b.newPage()
 await p.goto('file://'+resolve('render.html'))
 await p.evaluate(async()=>{await document.fonts.load("600 88px DM");await document.fonts.ready})
 const frame=async s=>Buffer.from(await p.evaluate(a=>window.draw(a),s),'base64')
 write('../media/cover.jpg',Buffer.from(await p.evaluate(()=>window.cover()),'base64'))
 for(const s of [2,8,16,21,26])write('still'+s+'.jpg',await frame(s))
 if(process.argv[2]==='render'){
  const proc=spawn('ffmpeg',['-v','error','-nostdin','-y','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','pipe:0','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','veryfast','-threads','4','-movflags','+faststart','-an','-metadata','artist=Zeel Patel','-metadata','title=Three blinks?','../media/three-blinks.mp4'],{stdio:['pipe','ignore','inherit']})
  const done=once(proc,'close')
  for(let i=0;i<28*24;i++){if(!proc.stdin.write(await frame(i/24)))await once(proc.stdin,'drain')}
  proc.stdin.end();if((await done)[0]!==0)throw Error('ffmpeg')
 }
}finally{await b.close()}
