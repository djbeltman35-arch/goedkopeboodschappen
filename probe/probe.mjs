import fs from 'node:fs'; import { execSync } from 'node:child_process';
let log=''; try{ log=execSync('node ophalen/ophalen.mjs 2>&1',{env:{...process.env,WINKELS:'dirk'},encoding:'utf8',timeout:600000}); }catch(e){ log=String(e.stdout||e); }
const st=JSON.parse(fs.readFileSync('data/status.json','utf8'));
const a=JSON.parse(fs.readFileSync('data/aanbiedingen.json','utf8')).offers.filter(o=>o.s==='dirk');
fs.writeFileSync('probe/uit.json',JSON.stringify({log:log.slice(-3000),status:st.dirk,n:a.length,voorbeeld:a.slice(0,8),eind:[...new Set(a.map(o=>o.t))],cats:a.reduce((m,o)=>(m[o.c]=(m[o.c]||0)+1,m),{})},null,1));
