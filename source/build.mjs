import {readFileSync as read,writeFileSync as write} from 'node:fs'
import {execFileSync as run} from 'node:child_process'
import {buildSync} from 'esbuild'
import {resolve} from 'node:path'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const bin=name=>resolve(require.resolve('typescript/package.json'),'../../.bin/',name)
run(bin('tsc'),['--ignoreConfig','--strict','--target','ES2022','--module','ESNext','--moduleResolution','bundler','--skipLibCheck','--noEmit','main.ts','film.ts','lab.ts','rotation.ts'],{stdio:'inherit'})
const css=run(bin('tailwindcss'),['-i','-','--minify'],{input:'@import "tailwindcss" source(none);@source "./page.html";@source "./main.ts";@source "./lab.html";@source "./lab.ts";@theme{--color-mint:#70efdc;--color-muted:#bdcce0;--font-sans:DM,system-ui,sans-serif;--font-serif:Instrument,Georgia,serif}',encoding:'utf8'})
const load=n=>read('../apophis/'+n+'.json','utf8')
const js=buildSync({entryPoints:['main.ts'],write:false,bundle:true,minify:true,define:{TABLE:load('study'),SKY:load('sky'),STARS:load('input/stars')}}).outputFiles[0].text
write('../index.html',read('page.html','utf8').replace('</style>',()=>css+'</style>').replace('<script></script>',()=>'<script>'+js+'</script>'))
const lab=buildSync({entryPoints:['lab.ts'],write:false,bundle:true,minify:true,define:{LAB:load('network/lab'),LAYOUTS:load('robust/layouts'),SHAPE_DATA:JSON.stringify(read('../apophis/shape/shape.glb').toString('base64'))}}).outputFiles[0].text
write('../experiment/index.html',read('lab.html','utf8').replace('</style>',()=>css+'</style>').replace('<script></script>',()=>'<script>'+lab+'</script>'))
