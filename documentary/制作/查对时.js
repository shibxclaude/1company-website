// 检查画面里每个 Q('词') 是否落在本场旁白内。用法：node 查对时.js 1
const fs=require('fs'),n=process.argv[2].padStart(2,'0');global.window={};eval(fs.readFileSync(__dirname+`/film/ep${n}.js`,'utf8'));const EP=window.EP,src=fs.readFileSync(__dirname+`/film/v${n}.js`,'utf8');
let bad=0,c=0;const fn=src.split(/\nfunction (?=s\d+\()|\nconst (?=lay=)/).slice(1);const at=s=>{for(let i=0;i<EP.scenes.length;i++)for(const r of EP.scenes[i].say)if(r[2].includes(s))return i;return -1};let sc=-1;
for(const f of fn){const m=f.match(/^s(\d+)\(/),k=m?+m[1]-1:1;for(const q of f.matchAll(/(?:Q|nextEp)\('([^']+)'[,)]/g)){c++;const i=at(q[1]);if(i!==k){bad++;console.log(`第${k+1}场 “${q[1]}” → ${i<0?'找不到':'落在第'+(i+1)+'场'}`)}}}
console.log(`${c} 个绑定，${bad} 个错`);
