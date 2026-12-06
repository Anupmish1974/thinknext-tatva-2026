
const NUM="-?\\d+(?:\\.\\d+)?";
const toNum=s=>{s=s.replace(/ /g,"");if(s===""||s==="+")return 1;if(s==="-")return -1;return parseFloat(s)};
const fmt=v=>Number.isInteger(v)?String(v):String(+v.toFixed(2));
const nums=(s)=>[...s.matchAll(/-?\d+(?:\.\d+)?/g)].map(m=>parseFloat(m[0]));
const lines=t=>t.split("\n").map(s=>s.trim()).filter(Boolean);

function linearParams(q){
  const m=q.match(/(-?\d*\.?\d*)\s*x\s*([+-])\s*(\d+\.?\d*)\s*=\s*(-?\d+\.?\d*)/);
  if(!m)return null;const a=toNum(m[1]);if(a===0)return null;
  return [a,parseFloat(m[3])*(m[2]==="+"?1:-1),parseFloat(m[4])];
}
function _linear(q,att){
  const p=linearParams(q);if(!p)return null;const[a,b,c]=p;const xt=(c-b)/a;
  const right=[];let bad=null;const st=lines(att);
  for(let i=0;i<st.length;i++){
    const m=st[i].match(/(-?\d*\.?\d*)\s*x\s*=\s*(-?\d+\.?\d*)\s*$/);if(!m)continue;
    const k=toNum(m[1]),v=parseFloat(m[2]);
    if(Math.abs(k*xt-v)<1e-9)right.push(i+1);else{bad=[i+1,k,v];break}
  }
  if(!bad)return right.length?{ok:true,right,step:null,kind:"ok",answer:fmt(xt)}:null;
  const[i,k,v]=bad;const sign=Math.abs(v-k*((c+b)/a))<1e-9;
  return{ok:false,right,step:i,kind:sign?"sign":"calc",answer:fmt(xt),fix:`${fmt(a)}x = ${fmt(c-b)}`};
}
function _growth(q,att){
  q=q.replace(/,/g,"");const m=q.match(/from\D{0,6}(\d+(?:\.\d+)?)[\s\S]{0,40}?to\D{0,6}(\d+(?:\.\d+)?)/i);
  if(!m||!/percent/i.test(q))return null;const old=parseFloat(m[1]),nw=parseFloat(m[2]);
  const dens=[...att.replace(/,/g,"").matchAll(/\/\s*\(?\s*(\d+(?:\.\d+)?)/g)].map(x=>parseFloat(x[1]));
  if(!dens.length)return null;const ans=(nw-old)/old*100;
  if(dens.some(d=>Math.abs(d-nw)<1e-9)&&old!==nw)return{ok:false,right:[1],step:2,kind:"base",answer:fmt(ans)+"%"};
  if(dens.some(d=>Math.abs(d-old)<1e-9))return{ok:true,right:[1,2],step:null,kind:"ok",answer:fmt(ans)+"%"};
  return null;
}
function _dedupe(q,att){
  const ql=q.toLowerCase(),al=att.toLowerCase();
  if(!ql.includes("duplicate")||!ql.includes("order"))return null;
  if(/list\(\s*set\(|set\(\s*\w+\s*\)/.test(al)&&!al.includes("seen")&&!al.includes("dict.fromkeys"))return{ok:false,right:[],step:1,kind:"set",answer:""};
  if(al.includes("seen")||al.includes("dict.fromkeys"))return{ok:true,right:[1],step:null,kind:"ok",answer:""};
  return null;
}
function avgList(q){
  const m=q.match(/(?:average|mean)\s+of\s+([^?]*)/i);if(!m)return null;
  const n=[...m[1].replace(/,/g," ").matchAll(/\d+(?:\.\d+)?/g)].map(x=>parseFloat(x[0]));
  return n.length>=2?n:null;
}
function _average(q,att){
  const n=avgList(q);if(!n)return null;const S=n.reduce((x,y)=>x+y,0),N=n.length;
  const right=[];const st=lines(att);
  for(let i=0;i<st.length;i++){const s=st[i];
    if(s.includes("+")&&s.includes("=")){
      const r=s.split("=").pop().match(/-?\d+(?:\.\d+)?/g);
      if(r&&Math.abs(parseFloat(r[r.length-1])-S)>1e-9)return{ok:false,right,step:i+1,kind:"avgsum",answer:fmt(S/N)};
      right.push(i+1);continue}
    const d=s.match(/[\/÷]\s*\(?\s*(\d+(?:\.\d+)?)/);
    if(d){if(Math.abs(parseFloat(d[1])-N)>1e-9)return{ok:false,right,step:i+1,kind:"avgcount",answer:fmt(S/N)};right.push(i+1)}
  }
  return right.length?{ok:true,right,step:null,kind:"ok",answer:fmt(S/N)}:null;
}
function pctParams(q){const m=q.replace(/,/g,"").match(/(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)/i);return m?[parseFloat(m[1]),parseFloat(m[2])]:null}
function _percent(q,att){
  const p=pctParams(q);if(!p)return null;const[P,N]=p,E=P*N/100;const okv=[E,P/100,N*P,N/100,P*N];
  const right=[];const st=lines(att);
  for(let i=0;i<st.length;i++){const s=st[i];if(!s.includes("="))continue;
    const r=s.split("=").pop().replace(/,/g,"").match(/-?\d+(?:\.\d+)?/g);if(!r)continue;
    const v=parseFloat(r[r.length-1]);
    if(okv.some(o=>Math.abs(v-o)<1e-6))right.push(i+1);else return{ok:false,right,step:i+1,kind:"pct",answer:fmt(E)};
  }
  return right.length?{ok:true,right,step:null,kind:"ok",answer:fmt(E)}:null;
}
function diagnose(q,a){for(const f of[_linear,_growth,_dedupe,_average,_percent]){const r=f(q,a);if(r)return r}return null}

const MSG={en:{
 right:"✅ What you did right",gap:"⚠️ Where the mistake is",hint:"💡 Your next step",recap:"📘 Core idea",
 ok_right:"Every step you wrote checks out (steps: {s}).",ok_gap:"No mistake found. Your reasoning is consistent.",ok_hint:"Substitute your result back into the original problem to confirm it.",ok_recap:"Verifying by substitution is the fastest way to self-check.",
 some_right:"Step(s) {s} are correct.",none_right:"You picked a sensible starting approach.",
 sign_gap:"Step {i} has a **sign error**: when a number crosses the `=` sign it must do the *opposite* operation.",
 sign_hint:"Look at the constant next to x. If it is added on the left, what operation removes it from the left side? Redo Step {i} with that operation.",
 sign_fix:"Correct step: `{fix}`. Final answer: **x = {ans}**.",sign_recap:"To isolate x, undo each operation with its inverse (+ becomes −, × becomes ÷).",
 calc_gap:"Step {i} does not stay equal to the original equation. Check the arithmetic there.",calc_hint:"Plug your Step {i} value back into the original equation. Do both sides still match?",
 calc_fix:"Correct step: `{fix}`. Final answer: **x = {ans}**.",calc_recap:"Each line must be equivalent to the line before it.",
 base_gap:"Step {i} divides by the **new** value. Percentage growth is measured against the **starting** value.",base_hint:"Which quarter is the baseline, Q1 or Q2? Redo the division with that number as the denominator.",
 base_fix:"Correct answer: **{ans}**.",base_recap:"Growth % = (new − old) ÷ old × 100.",
 set_gap:"Step 1 uses `set()`, but a set does **not guarantee the original order**, so the requirement is broken.",
 set_hint:"Keep a separate `seen` collection and build a new list while looping. Add an item only if it is not in `seen` yet.",
 set_fix:"Approach: loop over nums, check `seen`, append to result, then add to `seen`.",set_recap:"Sets remove duplicates but are unordered; track seen items while iterating to keep order.",
 avgsum_gap:"Step {i}: the sum you wrote does not match the numbers being added. Re-add them carefully.",avgsum_hint:"Add the numbers again in pairs, or from the other end, and compare with your total.",
 avgsum_fix:"Correct approach: sum all values, then divide by how many there are. Answer: **{ans}**.",avgsum_recap:"Average = (sum of all values) ÷ (how many values).",
 avgcount_gap:"Step {i} divides by the wrong count. You must divide by the **number of values**.",avgcount_hint:"Count how many numbers the question lists. Use exactly that count as the divisor.",
 avgcount_fix:"Correct answer: **{ans}**.",avgcount_recap:"Average = (sum of all values) ÷ (how many values).",
 pct_gap:"Step {i} gives a value that does not follow from the percentage rule.",pct_hint:"“Percent” means “per hundred”. First divide the percentage by 100, then apply it to the number.",
 pct_fix:"Correct answer: **{ans}**.",pct_recap:"p% of N = p ÷ 100 × N.",
 unsupported:"Offline mode checks linear equations (ax + b = c), percentage growth, averages, “p% of N” and order-preserving de-duplication. Add a free Gemini key (hosted page) for any other problem."},
hi:{
 right:"✅ आपने क्या सही किया",gap:"⚠️ गलती कहाँ है",hint:"💡 अगला कदम",recap:"📘 मूल बात",
 ok_right:"आपके सभी स्टेप सही हैं (स्टेप: {s})।",ok_gap:"कोई गलती नहीं मिली। आपका तर्क सही है।",ok_hint:"अपने उत्तर को मूल प्रश्न में रखकर जाँच लें।",ok_recap:"उत्तर वापस रखकर जाँचना सबसे तेज़ तरीका है।",
 some_right:"स्टेप {s} सही हैं।",none_right:"आपने शुरुआत का तरीका सही चुना।",
 sign_gap:"स्टेप {i} में **चिह्न (sign) की गलती** है: जब कोई संख्या `=` के पार जाती है तो उसकी *उल्टी* क्रिया होती है।",
 sign_hint:"x के पास वाली संख्या देखें। अगर वह बाईं ओर जुड़ी है, तो उसे हटाने के लिए कौन सी क्रिया करनी होगी? स्टेप {i} दोबारा करें।",
 sign_fix:"सही स्टेप: `{fix}`। अंतिम उत्तर: **x = {ans}**।",sign_recap:"x अकेला करने के लिए हर क्रिया की उल्टी क्रिया करें (+ ↔ −, × ↔ ÷)।",
 calc_gap:"स्टेप {i} मूल समीकरण के बराबर नहीं रहा। वहाँ गणना जाँचें।",calc_hint:"स्टेप {i} का मान मूल समीकरण में रखकर देखें, क्या दोनों पक्ष बराबर हैं?",
 calc_fix:"सही स्टेप: `{fix}`। अंतिम उत्तर: **x = {ans}**।",calc_recap:"हर पंक्ति पिछली पंक्ति के बराबर होनी चाहिए।",
 base_gap:"स्टेप {i} में **नए** मान से भाग दिया गया है। प्रतिशत वृद्धि **शुरुआती** मान के आधार पर निकलती है।",base_hint:"आधार कौन सी तिमाही है, Q1 या Q2? उसी संख्या से भाग देकर दोबारा करें।",
 base_fix:"सही उत्तर: **{ans}**।",base_recap:"वृद्धि % = (नया − पुराना) ÷ पुराना × 100।",
 set_gap:"स्टेप 1 में `set()` है, पर set **मूल क्रम की गारंटी नहीं देता**, इसलिए शर्त टूट जाती है।",
 set_hint:"एक अलग `seen` संग्रह रखें और लूप में नई सूची बनाएँ। आइटम तभी जोड़ें जब वह `seen` में न हो।",
 set_fix:"तरीका: nums पर लूप, `seen` जाँचें, result में जोड़ें, फिर `seen` में डालें।",set_recap:"Set डुप्लिकेट हटाता है पर क्रम नहीं रखता; क्रम के लिए लूप में seen ट्रैक करें।",
 avgsum_gap:"स्टेप {i}: आपका जोड़ दी गई संख्याओं से मेल नहीं खाता। दोबारा जोड़ें।",avgsum_hint:"संख्याओं को जोड़ियों में या उल्टे क्रम से दोबारा जोड़कर अपने योग से मिलाएँ।",
 avgsum_fix:"सही तरीका: सब जोड़ें, फिर संख्याओं की गिनती से भाग दें। उत्तर: **{ans}**।",avgsum_recap:"औसत = (सभी मानों का योग) ÷ (मानों की संख्या)।",
 avgcount_gap:"स्टेप {i} में गलत संख्या से भाग दिया गया है। **मानों की गिनती** से भाग देना होता है।",avgcount_hint:"गिनें कि प्रश्न में कितनी संख्याएँ हैं। भाजक ठीक वही गिनती होनी चाहिए।",
 avgcount_fix:"सही उत्तर: **{ans}**।",avgcount_recap:"औसत = (सभी मानों का योग) ÷ (मानों की संख्या)।",
 pct_gap:"स्टेप {i} का मान प्रतिशत के नियम से नहीं निकलता।",pct_hint:"“प्रतिशत” यानी “प्रति सैकड़ा”। पहले प्रतिशत को 100 से भाग दें, फिर संख्या पर लगाएँ।",
 pct_fix:"सही उत्तर: **{ans}**।",pct_recap:"N का p% = p ÷ 100 × N।",
 unsupported:"ऑफ़लाइन मोड रैखिक समीकरण, प्रतिशत वृद्धि, औसत, “N का p%” और क्रम बचाकर डुप्लिकेट हटाना जाँचता है। बाकी के लिए hosted पेज पर मुफ़्त Gemini key डालें।"}};
const fill=(t,o)=>t.replace(/\{(\w+)\}/g,(_,k)=>o[k]??"");
function renderOne(r,L,reveal){
  const M=MSG[L],o={i:r.step,s:r.right.join(", "),ans:r.answer||"",fix:r.fix||""};let right,gap,hint,recap;
  if(r.kind==="ok"){right=fill(M.ok_right,o);gap=M.ok_gap;hint=M.ok_hint;recap=M.ok_recap}
  else{right=r.right.length?fill(M.some_right,o):M.none_right;gap=fill(M[r.kind+"_gap"],o);hint=M[r.kind+"_hint"]?fill(M[r.kind+"_hint"],o):"";recap=M[r.kind+"_recap"];
    if(reveal&&M[r.kind+"_fix"])hint+="\n\n"+fill(M[r.kind+"_fix"],o)}
  return `#### ${M.right}\n${right}\n\n#### ${M.gap}\n${gap}\n\n#### ${M.hint}\n${hint}\n\n#### ${M.recap}\n${recap}`;
}
function analyze(q,a,L,reveal){const r=diagnose(q,a);if(!r)return null;
  return L==="both"?renderOne(r,"en",reveal)+"\n\n---\n\n"+renderOne(r,"hi",reveal):renderOne(r,L,reveal)}
function annotate(att,r){return lines(att).map((l,i)=>{const n=i+1;
  let s="plain";if(r.step===n)s="bad";else if(r.step!==null&&n>r.step)s="after";else if(r.right.includes(n))s="ok";return[l,s]})}
function checkFinal(q,val){
  const v=parseFloat(String(val).replace(/[%,\s]/g,""));if(Number.isNaN(v))return null;
  const p=linearParams(q);if(p)return Math.abs(p[0]*v+p[1]-p[2])<1e-6;
  const n=avgList(q);if(n)return Math.abs(n.reduce((x,y)=>x+y,0)/n.length-v)<0.01;
  const pc=pctParams(q);if(pc)return Math.abs(pc[0]*pc[1]/100-v)<0.01;
  const qq=q.replace(/,/g,"");const m=qq.match(/from\D{0,6}(\d+(?:\.\d+)?)[\s\S]{0,40}?to\D{0,6}(\d+(?:\.\d+)?)/i);
  if(m&&/percent/i.test(qq)){const o=parseFloat(m[1]),w=parseFloat(m[2]);return Math.abs((w-o)/o*100-v)<0.01}
  return null;
}

const assert=require('assert');
const t=(n,q,a,exp,L='en',rev=false)=>{const o=analyze(q,a,L,rev);assert(o&&o.includes(exp),n+' :: '+o);console.log('PASS',n)};
t('sign','Solve for x: 2x + 5 = 15','Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10','sign error');
t('reveal','Solve for x: 2x + 5 = 15','Step 1: 2x = 20','x = 5','en',true);
assert(!analyze('Solve for x: 2x + 5 = 15','Step 1: 2x = 20','en',false).includes('x = 5'));
t('ok','Solve for x: 2x + 5 = 15','Step 1: 2x = 10\nStep 2: x = 5','No mistake');
t('minus','Solve for x: 3x - 4 = 11','Step 1: 3x = 7\nStep 2: x = 7/3','sign error');
t('growth','Revenue grew from ₹40,000 in Q1 to ₹50,000 in Q2. Calculate percentage growth.','Step 1: d\nStep 2: (10000 / 50000) * 100 = 20%','starting');
t('growth ok','Revenue grew from ₹40,000 in Q1 to ₹50,000 in Q2. Calculate percentage growth.','Step 2: (10000 / 40000) * 100 = 25%','No mistake');
t('dedupe','Write Python logic to remove duplicates from nums = [3, 1, 3, 2, 1] while keeping the original order.','Step 1: Use set(nums)\nStep 2: list(set(nums))','does **not guarantee');
t('hindi','Solve for x: 2x + 5 = 15','2x = 20','चिह्न','hi');
t('both','Solve for x: 2x + 5 = 15','2x = 20','---','both');
t('avg count','Find the average of 12, 15, 18, 20, 25','Step 1: 12+15+18+20+25 = 90\nStep 2: 90 / 4 = 22.5','wrong count');
t('avg sum','Find the average of 12, 15, 18, 20, 25','Step 1: 12+15+18+20+25 = 80','does not match');
t('avg ok','Find the average of 12, 15, 18, 20, 25','Step 1: 12+15+18+20+25 = 90\nStep 2: 90 / 5 = 18','No mistake');
t('pct bad','What is 15% of 240?','Step 1: 15 * 240 = 3600\nStep 2: 3600 / 10 = 360','per hundred');
t('pct ok','What is 15% of 240?','Step 1: 15/100 = 0.15\nStep 2: 0.15 * 240 = 36','No mistake');
assert.strictEqual(analyze('Explain photosynthesis','x'),null);
const r=diagnose('Solve for x: 2x + 5 = 15','Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10');
assert.deepStrictEqual(annotate('Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10',r).map(x=>x[1]),['plain','bad','after']);
assert(checkFinal('Solve for x: 2x + 5 = 15','5')===true&&checkFinal('Solve for x: 2x + 5 = 15','10')===false);
assert(checkFinal('Find the average of 12, 15, 18, 20, 25','18')===true&&checkFinal('What is 15% of 240?','36')===true);
assert(checkFinal('Revenue grew from 40000 to 50000. Percentage growth?','25%')===true&&checkFinal('Explain','5')===null);
console.log('ALL JS CHECKER TESTS OK');
