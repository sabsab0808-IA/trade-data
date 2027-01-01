import fs from 'fs';import{note,juge}from'./juge.mjs';const d=process.argv[2],M=JSON.parse(fs.readFileSync(d+'/juge.json')),P=JSON.parse(fs.readFileSync(d+'/parite.json'));
let m=0;for(const[x,y]of P)m=Math.max(m,Math.abs(note(M,x)-y));console.log('écart max',m,P.length);if(m>1e-3)process.exit(1);
const r=await(await fetch('https://api.dexscreener.com/latest/dex/search?q=pumpswap%20SOL')).json().catch(()=>null);
for(const p of(r?.pairs??[]).filter(p=>p.chainId==='solana').slice(0,8))console.log(p.baseToken.symbol,p.dexId,juge(M,p,p.priceUsd/p.priceNative,Date.now()));
