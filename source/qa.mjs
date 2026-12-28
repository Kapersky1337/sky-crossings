import {chromium} from 'playwright'
import {strict as assert} from 'node:assert'
import {resolve} from 'node:path'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const base=process.argv[2]||'file://'+resolve('..')+'/'
const b=await chromium.launch({channel:'chrome',headless:true})
try{
 for(const section of ['experiment/','','apollo/','fireball/']){
 const p=await b.newPage({reducedMotion:'reduce',viewport:{width:390,height:855}})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+r.url())})
 const name=section.split('/')[0]||'main'
 await p.goto(base+section+'index.html',{waitUntil:'networkidle'})
 await p.addScriptTag({path:require.resolve('axe-core/axe.min.js')})
 for(const width of [320,390,768,1100,1360]){
  await p.setViewportSize({width,height:855})
  await p.waitForTimeout(100)
  const over=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
  assert.equal(over,0)
  if(width===390||width===1360){
   await p.screenshot({path:name+width+'.jpg',quality:87})
   console.log(name,width,'axe',await p.evaluate(async()=> (await window.axe.run()).violations.map(v=>v.id+' '+v.nodes.slice(0,3).map(n=>n.target[0]))))
  }
 }
 if(section==='experiment/'){
  const clearance=()=>p.locator('#clearance').innerText()
  assert.equal(await clearance(),'13.6 m inside')
  await p.locator('#rotation').screenshot({path:'rotation.jpg'})
  await p.locator('#twist').fill('193')
  assert.equal(await clearance(),'13.6 m inside')
  await p.locator('#count').fill('6')
  assert.equal(await clearance(),'2.3 m outside')
  await p.locator('#stress').click()
  assert.equal(await clearance(),'3.6 m inside')
  await p.locator('#extra').fill('70')
  assert.equal(await clearance(),'11.4 m outside')
  const winner=()=>p.locator('#winner').innerText()
  assert.equal(await winner(),'Camera D')
  await p.locator('#line').screenshot({path:'line.jpg'})
  await p.locator('#left').click()
  assert.equal(await winner(),'Camera A')
  await p.locator('#right').click()
  assert.equal(await winner(),'Camera G')
  await p.locator('#gap').click()
  assert.equal(await winner(),'No triple alignment')
  await p.locator('#size').selectOption('340')
  assert.match(await winner(),/^Cameras/)
  const results=()=>p.locator('#forecastBars').innerText()
  assert.match(await results(),/18.3 m/)
  await p.locator('#useAxis').uncheck()
  assert.match(await results(),/371.9 m/)
  await p.locator('#useTime').uncheck()
  assert.match(await results(),/337.6 m/)
  await p.locator('#useAxis').check()
  assert.match(await results(),/42.5 m/)
  await p.locator('#axis').fill('50')
  assert.match(await results(),/55.2 m/)
 }
 if(!section){
 for(const section of ['sky','test'])await p.locator('#'+section).screenshot({path:name+section+'.jpg'})
 const score=()=>p.locator('#score').innerText()
 assert.equal(await score(),'3 / 3')
 await p.locator('#shift').fill('800')
 assert.equal(await score(),'2 / 3')
 await p.locator('#reset').click()
 await p.locator('#bands').click({position:{x:480,y:32}})
 assert.equal(await score(),'0 / 3')
 await p.keyboard.press('Home')
 assert.equal(await score(),'3 / 3')
 await p.locator('#region').selectOption('1')
 assert.equal(await score(),'3 / 3')
 await p.locator('#region').selectOption('2')
 assert.equal(await score(),'2 / 2')
 for(const [j,t] of ['20:27:17','21:41:55','22:13:52'].entries()){
  await p.locator('#jump button').nth(j).click()
  assert.equal(await p.locator('#clock').innerText(),t)
 }
 await p.locator('#sweep').click()
 await p.waitForTimeout(180)
 await p.locator('#sweep').click()
 await p.locator('#play').click()
 await p.waitForFunction(()=>document.querySelector('video').currentTime>.27,null,{timeout:35000})
 await p.locator('#stop').click()
 assert.equal(await p.locator('#video').evaluate(e=>e.paused),true)
 }
 assert.deepEqual(errors,[])
 console.log('pass',name)
 await p.close()
 }
}finally{await b.close()}
