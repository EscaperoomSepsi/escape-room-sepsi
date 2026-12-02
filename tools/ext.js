// Estrae dal gioco italiano i testi che vanno tradotti (build/strings.json).
const acorn=require('acorn'),fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(ROOT,'src','index.html'),'utf8');const k0=html.indexOf('(function(){\n"use strict"');
const src=html.slice(k0,html.indexOf('</script>',k0));fs.mkdirSync(path.join(ROOT,'build'),{recursive:true});
const ast=acorn.parse(src,{ecmaVersion:2020,ranges:true});
const out=[];
function walk(n,parent,key){
  if(!n||typeof n.type!=='string')return;
  if(n.type==='Literal'&&typeof n.value==='string'){
    const isKey=parent&&parent.type==='Property'&&key==='key';
    out.push({s:n.start,e:n.end,v:n.value,raw:src.slice(n.start,n.end),key:isKey,pt:parent?parent.type:''});
  }
  for(const k in n){const c=n[k];if(Array.isArray(c))c.forEach(x=>x&&typeof x.type==='string'&&walk(x,n,k));else if(c&&typeof c.type==='string')walk(c,n,k)}
}
walk(ast,null,null);
// candidati: contengono lettere e (spazio o accento o maiuscola iniziale seguita da minuscole) e non sembrano identificatori/css/colori
const cand=out.filter(o=>!o.key&&/[A-Za-zÀ-ú]{3}/.test(o.v)&&!/^#[0-9a-f]{3,8}$/i.test(o.v)&&!/^rgba?\(/.test(o.v)&&!/^[a-z0-9_\-.#\[\]=' >:,*()"]+$/.test(o.v)&&!/^[0-9]+ ?[0-9]*px /.test(o.v)&&!/^(\d+ )?(\d+)?px/.test(o.v)&&!/Arial|Plex|monospace|sans-serif/.test(o.v));
fs.writeFileSync(path.join(ROOT,'build','strings.json'),JSON.stringify(cand));
let tot=0;cand.forEach(c=>tot+=c.v.length);
console.log('letterali',out.length,'candidati',cand.length,'caratteri',tot,'unici',new Set(cand.map(c=>c.v)).size);
