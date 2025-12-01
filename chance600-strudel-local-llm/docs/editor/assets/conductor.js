let REGISTRY = null
let VISUAL_PRESET = 'none'
let CONTROLLER_PRESET = 'launchpad'
let TAP_TIMES = []
let CUE_TIMER = null
let SCENE_MODE = 'auto'
let AUDIT = []
let SCENE_STABILITY = 20
let TRANSITIONS = false
let FPS_AVG = 0
let FPS_LAST = 0

async function loadPlan(){
  try{
    const r=await fetch('../compositions/plan_user_d_minor.json');
    if(!r.ok) return null;
    return await r.json();
  }catch(e){
    return null;
  }
}
async function loadRegistry(){
  try{
    const r=await fetch('../../data/processed/indexes/strudel_functions.json');
    if(!r.ok) return null;
    const j=await r.json();
    const set=new Set(Object.keys(j.functions||{}))
    try{
      const wlResp=await fetch('../editor/registry_whitelist.json')
      if(wlResp.ok){
        const wl=await wlResp.json()
        ;(wl.macros||[]).forEach(n=>set.add(n))
      }
    }catch(e){}
    return set
  }catch(e){
    return null
  }
}
function setVal(id,v){
  document.getElementById(id+'v').textContent=String(v)
}
function setCompVal(id,v){
  const el=document.getElementById(id+'v'); if(el) el.textContent=String(v)
}
function injectOp(code,op){
  const lines=code.split('\n');
  const out=[];
  for(const ln of lines){
    if(ln.trim().length===0){out.push(ln);continue}
    const clean = ln
      .replace(/\.gain\([^)]*\)/g,'')
      .replace(/\.fast\([^)]*\)/g,'')
      .replace(/\.shape\([^)]*\)/g,'')
      .replace(/\.lpf\([^)]*\)/g,'')
      .replace(/\.hpf\([^)]*\)/g,'');
    out.push(clean+op)
  }
  return out.join('\n')
}
function applyControls(){
  let code=document.getElementById('code').value
  const gain=parseFloat(document.getElementById('gain').value)
  const speed=parseFloat(document.getElementById('speed').value)
  const shape=parseFloat(document.getElementById('shape').value)
  const lpf=parseInt(document.getElementById('lpf').value,10)
  const hpf=parseInt(document.getElementById('hpf').value,10)
  setVal('gain',gain.toFixed(2))
  setVal('speed',speed.toFixed(2))
  setVal('shape',shape.toFixed(2))
  setVal('lpf',lpf)
  setVal('hpf',hpf)
  code=injectOp(code,'.gain('+gain+')')
  code=injectOp(code,'.fast('+speed+')')
  code=injectOp(code,'.shape('+shape+')')
  code=injectOp(code,'.lpf('+lpf+')')
  code=injectOp(code,'.hpf('+hpf+')')
  document.getElementById('code').value=code
  validateCode()
  audit('applyControls',{gain,speed,shape,lpf,hpf})
}
function applyMacro(name){
  let code=document.getElementById('code').value
  if(name==='hush'){code='hush()\n'+code}
  else if(name==='xfade'){code=injectOp(code,'.xfade(0.5)')}
  else if(name==='halftime'){code=injectOp(code,'.slow(2)')}
  else if(name==='ramp'){code=injectOp(code,'.fast(1.1)');code=injectOp(code,'.gain(0.95)')}
  else if(name==='relax'){code=injectOp(code,'.fast(0.9)');code=injectOp(code,'.gain(0.85)')}
  document.getElementById('code').value=code
  validateCode()
  audit('macro',{name})
}
function stripStrings(code){
  return code.replace(/(['"]).*?\1/gs,'')
}
function stripComments(code){
  return code.replace(/(?:\/\*[\s\S]*?\*\/|\/\/.*?$)/gm,'')
}
function parseCalls(code){
  const c=stripStrings(code)
  const names=new Set()
  ;(c.match(/\b([A-Za-z_][A-Za-z0-9_]*)\s*\(/g)||[]).forEach(t=>names.add(t.replace(/\s*\(/,'').trim()))
  ;(c.match(/\.([A-Za-z_][A-Za-z0-9_]*)\s*\(/g)||[]).forEach(t=>names.add(t.replace(/^\./,'').replace(/\s*\(/,'').trim()))
  return Array.from(names)
}
function validateCode(){
  const code=document.getElementById('code').value
  const calls=parseCalls(code)
  const unknown=(REGISTRY?calls.filter(c=>!REGISTRY.has(c)):calls)
  document.getElementById('unknown').textContent=unknown.length?unknown.join(', '):'none'
  preflight(code)
}
function hashSeed(s){
  let h=2166136261
  for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=(h>>>0)*16777619}
  return h>>>0
}
function makeRng(seed){
  let x=seed||123456789
  return ()=>{x^=x<<13; x^=x>>>17; x^=x<<5; return ((x>>>0)%10000)/10000}
}
function degs(scale){
  if(scale==='major') return [0,2,4,5,7,9,11]
  if(scale==='minor') return [0,2,3,5,7,8,10]
  if(scale==='dorian') return [0,2,3,5,7,9,10]
  if(scale==='mixolydian') return [0,2,4,5,7,9,10]
  return [0,1,2,3,4,5,6,7,8,9,10,11]
}
function keyBase(k){
  const m={c:0,'c#':1,db:1,d:2,'d#':3,eb:3,e:4,f:5,'f#':6,gb:6,g:7,'g#':8,ab:8,a:9,'a#':10,bb:10,b:11}
  return m[k]??0
}
function noteName(base,deg,oct){
  const names=['c','c#','d','eb','e','f','f#','g','ab','a','bb','b']
  const v=(base+deg)%12
  return names[v]+String(oct)
}
function insertExample(){
  const key=(document.getElementById('comp_key').value||'c').toLowerCase()
  const scale=(document.getElementById('comp_scale').value||'minor').toLowerCase()
  const style=(document.getElementById('comp_style').value||'melody').toLowerCase()
  const bars=parseInt(document.getElementById('comp_bars').value||'8',10)
  const density=4
  const seedTxt=(document.getElementById('comp_prompt').value||'')+'|'+key+'|'+scale+'|'+style+'|'+bars+'|'+density
  const rng=makeRng(hashSeed(seedTxt))
  const degrees=degs(scale)
  let block=''
  if(style==='melody'){
    const base=keyBase(key)
    const steps=[]
    for(let i=0;i<8;i++){const di=degrees[Math.floor(rng()*degrees.length)];steps.push(noteName(base,di,4))}
    const patt=`'${steps.join(' ')}'`
    block=[`/* Compose: ${key} ${scale} — ${bars} bars */`,`let swing = 0.1`,`${patt} .struct('x*${8}') .legato(.3) .slow(2) .note() .s('rhodes')`].join('\n')
  } else if(style==='chords'){
    const root=key+'m'
    const seq=[root,key+'maj7',key+'m7',key+'sus2']
    block=[`/* Compose: ${key} ${scale} — ${bars} bars */`,`let swing = 0.08`,`"${seq.join(' ')}" .struct('x*${8}') .slow(2) .s('pad')`].join('\n')
  } else {
    const d=['bd','hh','sd']; const patt=[d[Math.floor(rng()*3)], `[bd ${d[Math.floor(rng()*3)]}]`, `[bd <hh sd>]`].join(' ')
    block=[`/* Compose: ${key} ${scale} — ${bars} bars */`,`"${patt}" .struct('x*${8}') .s('drums')`].join('\n')
  }
  let code=document.getElementById('code').value
  document.getElementById('code').value=(code?code+'\n':'')+block
  validateCode()
}
async function generatePattern(){
  const key=(document.getElementById('comp_key').value||'c').toLowerCase()
  const scale=(document.getElementById('comp_scale').value||'minor').toLowerCase()
  const style=(document.getElementById('comp_style').value||'melody').toLowerCase()
  const bars=parseInt(document.getElementById('comp_bars').value||'8',10)
  const density=parseInt(document.getElementById('comp_density').value||'4',10)
  const prompt=(document.getElementById('comp_prompt').value||'')
  const match = !!(document.getElementById('comp_match') && document.getElementById('comp_match').checked)
  const model=(document.getElementById('comp_model')?document.getElementById('comp_model').value:'deterministic')
  function analyzeContext(){
    const code=document.getElementById('code').value||''
    const notes=(code.match(/\b([a-gA-G](?:#|b)?\d)\b/g)||[]).map(n=>n.toLowerCase())
    const baseCount={}
    notes.forEach(n=>{const m=n.match(/^([a-g](?:#|b)?)/); if(m){const k=m[1]; baseCount[k]=(baseCount[k]||0)+1}})
    let key=null, max=0; Object.keys(baseCount).forEach(k=>{if(baseCount[k]>max){max=baseCount[k];key=k}})
    const flats=notes.filter(n=>n.includes('b')).length, sharps=notes.filter(n=>n.includes('#')).length
    let scale=flats>=sharps?'minor':'major'
    let style='melody'
    if(/\.s\(['"]drums['"]\)/.test(code)) style='drums'
    else if(/\.s\(['"]pad['"]\)/.test(code)) style='chords'
    let dens=4; const dm=code.match(/struct\(['"][^'"]*?(\d+)[^'\"]*['"]\)/); if(dm){dens=Math.max(1, Math.min(8, parseInt(dm[1],10)||4))}
    const bm=code.match(/—\s*(\d+)\s*bars/); const bars=bm?parseInt(bm[1],10):8
    return {key, scale, style, bars, density:dens}
  }
  let K=key,S=scale,T=style,B=bars,D=density
  function parsePrompt(p){
    const out={}
    const m=p.match(/\b([A-Ga-g])\s*([#b]?)-?\s*(minor|major|dorian|mixolydian|chromatic)\b/)
    if(m){ out.key=m[1].toLowerCase()+(m[2]||''); out.scale=m[3].toLowerCase() }
    const mb=p.match(/\bbars?\s*(\d+)\b/); if(mb){ out.bars=parseInt(mb[1],10) }
    const md=p.match(/\bdensity\s*(\d+)\b/); if(md){ out.density=parseInt(md[1],10) }
    const ms=p.match(/\b(melody|chords|drums)\b/i); if(ms){ out.style=ms[1].toLowerCase() }
    return out
  }
  const parsed=parsePrompt(prompt)
  K=parsed.key||K; S=parsed.scale||S; T=parsed.style||T; B=parsed.bars||B; D=parsed.density||D
  if(match){const ctx=analyzeContext(); K=ctx.key||K; S=ctx.scale||S; T=ctx.style||T; B=ctx.bars||B; D=ctx.density||D}
  const seedTxt=prompt+'|'+key+'|'+scale+'|'+style+'|'+bars+'|'+density+'|'+Date.now()
  const rng=makeRng(hashSeed(seedTxt))
  setCompVal('comp_density',D)
  const dSeq = D<=2? "x*"+String(4*D) : D<=4? "[x x]*"+String(2*D) : "[x x x]*"+String(D)
  let block=''
  if(model==='local-llm'){
    try{
      const mn=(document.getElementById('comp_model_name')?document.getElementById('comp_model_name').value:'llama3')
      const mt=(document.getElementById('comp_max_tokens')?parseInt(document.getElementById('comp_max_tokens').value||'256',10):256)
      const ctx=document.getElementById('code').value||''
      const sys=`You are a Strudel/Tidal compose assistant. Output ONLY Strudel code. Use documented operators. Align with key=${K}, scale=${S}, style=${T}, bars=${B}, density=${D}. Avoid comments.`
      const promptText=`Prompt: ${prompt}\nContext:\n${ctx}\nOutput:`
      const payload={model:mn,prompt:sys+"\n"+promptText,stream:false}
      try{ payload.options={num_predict:mt} }catch(e){}
      const endpoints=['http://localhost:11534','http://localhost:11434']
      const ms=document.getElementById('modelStatus'); if(ms) ms.textContent='LLM: requesting'
      for(const base of endpoints){
        try{
          const r=await fetch(base+'/api/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
          if(r.ok){
            const j=await r.json()
            const resp=(j.response||'').trim()
            if(resp){
              let code=document.getElementById('code').value
              document.getElementById('code').value=(code?code+'\n':'')+resp
              validateCode()
              audit('llmGenerate',{model:mn,tokens:mt,match,endpoint:base})
              if(ms) ms.textContent='LLM: ok'
              return
            }
          }
        }catch(e){}
      }
      if(ms) ms.textContent='LLM: unavailable'
    }catch(e){}
  }
  if(T==='melody'){
    const base=keyBase(K)
    const degrees=degs(S)
    const steps=[]
    const count=B*4
    for(let i=0;i<count;i++){const di=degrees[Math.floor(rng()*degrees.length)]; const oct=4+(i%8===0?1:0); steps.push(noteName(base,di,oct))}
    const patt=`'${steps.join(' ')}'`
    block=[`/* Compose: ${K} ${S} — ${B} bars */`,`let swing = 0.1`,`${patt} .struct('${dSeq}') .legato(.3) .slow(2) .note() .s('rhodes')`].join('\n')
  } else if(T==='chords'){
    const triads=[[0,4,7],[0,3,7],[0,5,9]]
    const names=[]
    const degrees=degs(S)
    for(let i=0;i<B;i++){const t=triads[Math.floor(rng()*triads.length)]; const di=degrees[Math.floor(rng()*degrees.length)]; const root=noteName(keyBase(K),di,4); names.push(root)}
    const patt=`"${names.join(' ')}"`
    block=[`/* Compose: ${K} ${S} — ${B} bars */`,`let swing = 0.08`,`${patt} .struct('${dSeq}') .slow(2) .s('pad')`].join('\n')
  } else {
    const hits=['bd','hh','sd','cp']
    const barsArr=[]
    for(let i=0;i<B;i++){const a=hits[Math.floor(rng()*hits.length)], b=hits[Math.floor(rng()*hits.length)], c=hits[Math.floor(rng()*hits.length)]; barsArr.push(`[${a} ${b}] [${a} <${b} ${c}>]`) }
    const patt=`"${barsArr.join(' ')}"`
    block=[`/* Compose: ${K} ${S} — ${B} bars */`,`${patt} .struct('${dSeq}') .s('drums')`].join('\n')
  }
  let code=document.getElementById('code').value
  document.getElementById('code').value=(code?code+'\n':'')+block
  validateCode()
  audit('generate',{key:K,scale:S,style:T,bars:B,density:D,match})
}
function copyCode(){
  const code=document.getElementById('code').value
  navigator.clipboard && navigator.clipboard.writeText(code)
}
function downloadCode(){
  const code=document.getElementById('code').value
  const blob=new Blob([code],{type:'text/plain'})
  const a=document.createElement('a')
  a.href=URL.createObjectURL(blob)
  a.download='conductor_section.strudel'
  document.body.appendChild(a)
  a.click()
  URL.revokeObjectURL(a.href)
  a.remove()
}
function setupTabs(plan){
  const tabs=document.getElementById('tabs')
  tabs.innerHTML=''
  if(!plan||!plan.sections){return}
  plan.sections.forEach((s,i)=>{
    const el=document.createElement('div')
    el.className='tab'+(i===0?' active':'')
    el.textContent=s.name+' ('+s.duration_bars+' bars)'
    el.onclick=()=>{
      document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'))
      el.classList.add('active')
      document.getElementById('code').value='/* Section: '+s.name+' — '+s.duration_bars+' bars */\n'
      validateCode()
    }
    tabs.appendChild(el)
  })
}
function setupVisuals(){
  const v=document.getElementById('visuals')
  const index='../../data/processed/indexes/hydra_harness/index.html'
  const iframe=document.createElement('iframe')
  iframe.src=index
  v.appendChild(iframe)
}
function setupAudioAnalyzer(){
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia) return
  navigator.mediaDevices.getUserMedia({audio:true}).then(stream=>{
    const ctx=new (window.AudioContext||window.webkitAudioContext)()
    const src=ctx.createMediaStreamSource(stream)
    const analyser=ctx.createAnalyser()
    analyser.fftSize=1024
    src.connect(analyser)
    const data=new Uint8Array(analyser.frequencyBinCount)
    let lAvg=0, mAvg=0, hAvg=0
    let sceneCand=null, sceneStable=0
    function tick(){
      analyser.getByteFrequencyData(data)
      let sum=0;for(let i=0;i<data.length;i++) sum+=data[i]
      const avg=sum/data.length
      const v=Math.min(255, Math.max(0, Math.round(avg)))
      let low=0, mid=0, high=0
      const L=Math.min(16, data.length), M=Math.min(64, data.length)
      for(let i=0;i<L;i++) low+=data[i]
      for(let i=L;i<M;i++) mid+=data[i]
      for(let i=M;i<data.length;i++) high+=data[i]
      low/=L; mid/=(M-L); high/=Math.max(1,data.length-M)
      const ifr=document.querySelector('#visuals iframe')
      if(!ifr){ requestAnimationFrame(tick); return }
      ifr.style.transform='none'; ifr.style.filter='none'
      if(VISUAL_PRESET==='hue') ifr.style.filter=`hue-rotate(${v}deg) saturate(1.2)`
      else if(VISUAL_PRESET==='scale') ifr.style.transform=`scale(${1+v/500})`
      else if(VISUAL_PRESET==='rotate') ifr.style.transform=`rotate(${v}deg)`
      else if(VISUAL_PRESET==='contrast') ifr.style.filter=`contrast(${1+v/300})`
      else if(VISUAL_PRESET==='luma') ifr.style.filter=`brightness(${1+v/400}) contrast(${1+v/400})`
      else if(VISUAL_PRESET==='saturate') ifr.style.filter=`saturate(${1+v/300})`
      else if(VISUAL_PRESET==='blur') ifr.style.filter=`blur(${Math.min(8, v/50)}px)`
      else if(VISUAL_PRESET==='scene'){
        const a=0.2
        lAvg = lAvg*(1-a) + low*a
        mAvg = mAvg*(1-a) + mid*a
        hAvg = hAvg*(1-a) + high*a
        const mode = SCENE_MODE
        if(mode==='intro'){
          const s=1+lAvg/800
          const rot=Math.min(45, hAvg/4)
          const hue=Math.min(180, Math.round(mAvg))
          ifr.style.transform=`scale(${s}) rotate(${rot}deg)`
          ifr.style.filter=`hue-rotate(${hue}deg) saturate(${1+mAvg/600}) blur(${Math.min(4, lAvg/80)}px)`
        } else if(mode==='groove'){
          const s=1+lAvg/300
          const rot=Math.min(120, hAvg/2)
          const hue=Math.min(270, Math.round(mAvg*1.2))
          ifr.style.transform=`scale(${s}) rotate(${rot}deg)`
          ifr.style.filter=`hue-rotate(${hue}deg) saturate(${1+mAvg/300}) contrast(${1+hAvg/500})`
        } else if(mode==='break'){
          const s=1+lAvg/500
          const rot=Math.min(90, hAvg/3)
          const hue=Math.min(90, Math.round(mAvg/2))
          ifr.style.transform=`scale(${s}) rotate(${rot}deg)`
          ifr.style.filter=`hue-rotate(${hue}deg) saturate(${0.8+mAvg/800}) contrast(${1+hAvg/300}) blur(${Math.min(6, hAvg/60)}px)`
        } else if(mode==='finale'){
          const s=1+lAvg/200
          const rot=Math.min(180, hAvg)
          const hue=Math.min(360, Math.round(mAvg*1.5))
          ifr.style.transform=`scale(${s}) rotate(${rot}deg)`
          ifr.style.filter=`hue-rotate(${hue}deg) saturate(${1.2+mAvg/250}) contrast(${1+hAvg/350})`
        } else {
          const s=1+lAvg/400
          const rot=Math.min(180, hAvg)
          const hue=Math.min(360, Math.round(mAvg*1.5))
          ifr.style.transform=`scale(${s}) rotate(${rot}deg)`
          ifr.style.filter=`hue-rotate(${hue}deg) saturate(${1+mAvg/300}) contrast(${1+hAvg/400})`
          const energy = (lAvg+mAvg+hAvg)/3
          let cand = 'finale'
          if(energy<40) cand='intro'
          else if(energy<90) cand='groove'
          else if(mAvg<lAvg && hAvg<lAvg) cand='break'
          if(cand!==sceneCand){sceneCand=cand;sceneStable=0}
          else sceneStable++
          if(sceneStable>=SCENE_STABILITY && cand!==SCENE_MODE){SCENE_MODE=cand; audit('sceneSwitch',{mode:cand,energy,low:lAvg,mid:mAvg,high:hAvg,stability:SCENE_STABILITY})}
          const sEl=document.getElementById('sceneStatus'); if(sEl) sEl.textContent=SCENE_MODE
        }
      }
      const now=performance.now()
      if(!FPS_LAST) FPS_LAST=now
      const dt=now-FPS_LAST
      FPS_LAST=now
      FPS_AVG = FPS_AVG? FPS_AVG*0.9 + (1000/dt)*0.1 : (1000/dt)
      const fpsEl=document.getElementById('fps'); if(fpsEl) fpsEl.textContent=String(Math.round(FPS_AVG))
      requestAnimationFrame(tick)
    }
    tick()
  }).catch(()=>{})
}
function setupMIDI(){
  if(!navigator.requestMIDIAccess) return
  navigator.requestMIDIAccess().then(access=>{
    let preset=null
    function loadControllerPreset(name){
      const path = name==='launchpad' ? '../editor/presets/controller_launchpad.json'
        : name==='keyboard' ? '../editor/presets/controller_keyboard.json'
        : null
      if(!path) { preset=null; return }
      fetch(path).then(r=>r.ok?r.json():null).then(j=>{preset=j})
    }
    loadControllerPreset(CONTROLLER_PRESET)
    function getCustom(){
      const cp=document.getElementById('controllerPreset').value
      if(cp!=='custom') return null
      const obj={cc:{},notes:{}}
      obj.cc[String(parseInt(document.getElementById('cc_gain').value||'1',10))]='gain'
      obj.cc[String(parseInt(document.getElementById('cc_speed').value||'2',10))]='speed'
      obj.cc[String(parseInt(document.getElementById('cc_shape').value||'3',10))]='shape'
      obj.cc[String(parseInt(document.getElementById('cc_lpf').value||'4',10))]='lpf'
      obj.cc[String(parseInt(document.getElementById('cc_hpf').value||'5',10))]='hpf'
      obj.notes[String(parseInt(document.getElementById('note_hush').value||'60',10))]='hush'
      obj.notes[String(parseInt(document.getElementById('note_xfade').value||'61',10))]='xfade'
      obj.notes[String(parseInt(document.getElementById('note_halftime').value||'62',10))]='halftime'
      return obj
    }
    access.inputs.forEach(input=>{
      input.onmidimessage=(msg)=>{
        const [status, data1, data2]=msg.data
        const type=status&0xf0
        if(type===0xb0){
          const cc=data1, val=data2
          const norm=(cc===1||cc===2)?val/64:val/127
          const custom=getCustom()
          const mapName=(custom&&custom.cc&&custom.cc[String(cc)])||(preset&&preset.cc&&preset.cc[String(cc)])||null
          if(mapName==='gain'||cc===1){document.getElementById('gain').value=(norm*2).toFixed(2);applyControls()}
          else if(mapName==='speed'||cc===2){document.getElementById('speed').value=(0.25+norm*1.75).toFixed(2);applyControls()}
          else if(mapName==='shape'||cc===3){document.getElementById('shape').value=norm.toFixed(2);applyControls()}
          else if(mapName==='lpf'||cc===4){document.getElementById('lpf').value=Math.round(100+norm*9900);applyControls()}
          else if(mapName==='hpf'||cc===5){document.getElementById('hpf').value=Math.round(20+norm*4980);applyControls()}
        } else if(type===0x90 && data2>0){
          const n=data1
          const custom=getCustom()
          const name=(custom&&custom.notes&&custom.notes[String(n)])||(preset&&preset.notes&&preset.notes[String(n)])||null
          if(name==='hush'||n===60) applyMacro('hush')
          else if(name==='xfade'||n===61) applyMacro('xfade')
          else if(name==='halftime'||n===62) applyMacro('halftime')
        }
      }
    })
    document.getElementById('controllerPreset').onchange=(e)=>{
      CONTROLLER_PRESET=e.target.value
      loadControllerPreset(CONTROLLER_PRESET)
    }
  }).catch(()=>{})
}
function setupTopbar(){
  document.getElementById('theme').onchange=(e)=>{
    if(e.target.value==='light') document.body.classList.add('light')
    else document.body.classList.remove('light')
  }
  document.getElementById('visualPreset').onchange=(e)=>{
    VISUAL_PRESET=e.target.value
    const ifr=document.querySelector('#visuals iframe')
    if(ifr){ifr.style.filter='saturate(1)';ifr.style.transform='none'}
    const ifr2=document.querySelector('#visuals iframe')
    if(ifr2){ifr2.style.transition=TRANSITIONS?'transform .2s linear, filter .2s linear':'none'}
    audit('visualPreset',{preset:VISUAL_PRESET})
    const s=document.getElementById('sceneStatus'); if(s && VISUAL_PRESET!=='scene') s.textContent='—'
  }
  const sm=document.getElementById('sceneMode')
  if(sm){
    sm.onchange=(e)=>{
      SCENE_MODE=e.target.value
      const ifr=document.querySelector('#visuals iframe')
      if(ifr){ifr.style.filter='saturate(1)';ifr.style.transform='none'}
      audit('sceneMode',{mode:SCENE_MODE})
      const s=document.getElementById('sceneStatus'); if(s) s.textContent=SCENE_MODE
    }
  }
  const ss=document.getElementById('sceneStability')
  if(ss){
    ss.onchange=(e)=>{
      const v=parseInt(e.target.value,10)||20
      SCENE_STABILITY=v
      audit('sceneStability',{frames:v})
      const st=document.getElementById('stability'); if(st) st.textContent=String(v)+'f'
    }
  }
  const tr=document.getElementById('transitions')
  if(tr){
    tr.onchange=(e)=>{
      TRANSITIONS=!!e.target.checked
      const ifr=document.querySelector('#visuals iframe')
      if(ifr){ifr.style.transition=TRANSITIONS?'transform .2s linear, filter .2s linear':'none'}
      audit('transitions',{enabled:TRANSITIONS})
    }
  }
  document.getElementById('controllerPreset').onchange=(e)=>{
    CONTROLLER_PRESET=e.target.value
    const cp=document.getElementById('controllerPreset').value
    const isCustom=(cp==='custom')
    const ids=['cc_gain','cc_speed','cc_shape','cc_lpf','cc_hpf','note_hush','note_xfade','note_halftime']
    ids.forEach(id=>{const el=document.getElementById(id); if(el) el.disabled=!isCustom})
    if(isCustom){loadCustomMapping()}
    audit('controllerPreset',{preset:CONTROLLER_PRESET})
  }
  document.getElementById('tap').onclick=()=>{
    const now=performance.now()
    TAP_TIMES.push(now)
    if(TAP_TIMES.length>6) TAP_TIMES.shift()
    if(TAP_TIMES.length>=2){
      let sum=0;for(let i=1;i<TAP_TIMES.length;i++) sum+=TAP_TIMES[i]-TAP_TIMES[i-1]
      const avgMs=sum/(TAP_TIMES.length-1)
      const bpm=Math.round(60000/avgMs)
      document.getElementById('bpm').textContent=bpm+' BPM'
      updateCue(bpm)
      audit('tap',{bpm})
    }
  }
}
function updateCue(bpm){
  const code=document.getElementById('code').value
  const m = code.match(/Section:\s*(.+?)\s*—\s*(\d+)\s*bars/)
  if(!m){document.getElementById('cue').textContent='—';return}
  const bars=parseInt(m[2],10)
  if(!bpm||!bars){document.getElementById('cue').textContent='—';return}
  const seconds = (bars*4) * (60/bpm)
  document.getElementById('cue').textContent = Math.round(seconds)+'s'
}
function startCue(){
  if(CUE_TIMER){clearInterval(CUE_TIMER);CUE_TIMER=null}
  const bpmTxt=document.getElementById('bpm').textContent||''
  const m=bpmTxt.match(/(\d+)\s*BPM/)
  const bpm=m?parseInt(m[1],10):0
  const code=document.getElementById('code').value
  const k=code.match(/Section:\s*(.+?)\s*—\s*(\d+)\s*bars/)
  const bars=k?parseInt(k[2],10):0
  if(!bpm||!bars) return
  let remaining=((bars*4) * (60/bpm))
  CUE_TIMER=setInterval(()=>{
    remaining=Math.max(0, remaining-1)
    document.getElementById('cue').textContent=Math.round(remaining)+'s'
    if(remaining<=0){clearInterval(CUE_TIMER);CUE_TIMER=null}
  },1000)
  audit('cueStart',{bpm,bars})
}
function stopCue(){
  if(CUE_TIMER){clearInterval(CUE_TIMER);CUE_TIMER=null}
  audit('cueStop',{})
}
function savePreferences(){
  try{
    const obj={
      theme:document.getElementById('theme').value,
      visual:document.getElementById('visualPreset').value,
      controller:document.getElementById('controllerPreset').value,
      scene:document.getElementById('sceneMode')?document.getElementById('sceneMode').value:'auto',
      stability:document.getElementById('sceneStability')?document.getElementById('sceneStability').value:'20',
      transitions:document.getElementById('transitions')?document.getElementById('transitions').checked:false,
      match:document.getElementById('comp_match')?document.getElementById('comp_match').checked:false,
      model:document.getElementById('comp_model')?document.getElementById('comp_model').value:'deterministic',
      model_name:document.getElementById('comp_model_name')?document.getElementById('comp_model_name').value:'',
      max_tokens:document.getElementById('comp_max_tokens')?document.getElementById('comp_max_tokens').value:'256',
      bpm:document.getElementById('bpm').textContent
    }
    localStorage.setItem('conductor_prefs', JSON.stringify(obj))
  }catch(e){}
  audit('savePreferences',{})
}
function restorePreferences(){
  try{
    const raw=localStorage.getItem('conductor_prefs'); if(!raw) return
    const obj=JSON.parse(raw)
    const th=document.getElementById('theme'); if(th){th.value=obj.theme==='light'?'light':'dark';th.dispatchEvent(new Event('change'))}
    const vp=document.getElementById('visualPreset'); if(vp){vp.value=obj.visual||'none';vp.dispatchEvent(new Event('change'))}
    const sm=document.getElementById('sceneMode'); if(sm){sm.value=obj.scene||'auto'; sm.dispatchEvent(new Event('change'))}
    const ss=document.getElementById('sceneStability'); if(ss){ss.value=String(obj.stability||'20'); ss.dispatchEvent(new Event('change'))}
    const tr=document.getElementById('transitions'); if(tr){tr.checked=!!obj.transitions; tr.dispatchEvent(new Event('change'))}
    const cm=document.getElementById('comp_match'); if(cm){cm.checked=!!obj.match;}
    const mdl=document.getElementById('comp_model'); if(mdl){mdl.value=obj.model||'deterministic'; mdl.dispatchEvent(new Event('change'))}
    const mn=document.getElementById('comp_model_name'); if(mn && typeof obj.model_name==='string'){mn.value=obj.model_name}
    const mt=document.getElementById('comp_max_tokens'); if(mt && obj.max_tokens){mt.value=obj.max_tokens}
    const cp=document.getElementById('controllerPreset'); if(cp){cp.value=obj.controller||'launchpad';cp.dispatchEvent(new Event('change'))}
    const bpm=document.getElementById('bpm'); if(bpm&&obj.bpm) bpm.textContent=obj.bpm
  }catch(e){}
}
function saveCustomMapping(){
  const obj={
    cc:{
      gain:parseInt(document.getElementById('cc_gain').value||'1',10),
      speed:parseInt(document.getElementById('cc_speed').value||'2',10),
      shape:parseInt(document.getElementById('cc_shape').value||'3',10),
      lpf:parseInt(document.getElementById('cc_lpf').value||'4',10),
      hpf:parseInt(document.getElementById('cc_hpf').value||'5',10)
    },
    notes:{
      hush:parseInt(document.getElementById('note_hush').value||'60',10),
      xfade:parseInt(document.getElementById('note_xfade').value||'61',10),
      halftime:parseInt(document.getElementById('note_halftime').value||'62',10)
    }
  }
  try{localStorage.setItem('conductor_custom_mapping', JSON.stringify(obj))}catch(e){}
  audit('saveMapping',obj)
}
function loadCustomMapping(){
  try{
    const raw=localStorage.getItem('conductor_custom_mapping')
    if(!raw) return
    const obj=JSON.parse(raw)
    document.getElementById('cc_gain').value=obj.cc.gain
    document.getElementById('cc_speed').value=obj.cc.speed
    document.getElementById('cc_shape').value=obj.cc.shape
    document.getElementById('cc_lpf').value=obj.cc.lpf
    document.getElementById('cc_hpf').value=obj.cc.hpf
    document.getElementById('note_hush').value=obj.notes.hush
    document.getElementById('note_xfade').value=obj.notes.xfade
    document.getElementById('note_halftime').value=obj.notes.halftime
  }catch(e){}
}
function preflight(code){
  const s=stripComments(stripStrings(code))
  let ok=true; let err=''
  const stack=[]
  for(const ch of s){
    if('([{'.includes(ch)) stack.push(ch)
    else if(')]}'.includes(ch)){
      const last=stack.pop()
      if(!last||'()[]{}'.indexOf(last+ch)<0){ok=false;err='unbalanced brackets';break}
    }
  }
  if(stack.length){ok=false;err='unbalanced brackets'}
  document.getElementById('preflight').textContent=ok?'OK':('Error: '+err)
}
function audit(type,payload){
  const entry={ts:Date.now(),type,payload}
  AUDIT.push(entry)
  try{
    const raw=localStorage.getItem('conductor_audit_log')
    const arr=raw?JSON.parse(raw):[]
    arr.push(entry)
    localStorage.setItem('conductor_audit_log', JSON.stringify(arr))
  }catch(e){}
}
function exportAudit(){
  try{
    const raw=localStorage.getItem('conductor_audit_log')||'[]'
    const blob=new Blob([raw],{type:'application/json'})
    const a=document.createElement('a')
    a.href=URL.createObjectURL(blob)
    a.download='conductor_audit.json'
    document.body.appendChild(a)
    a.click()
    URL.revokeObjectURL(a.href)
    a.remove()
  }catch(e){}
}
async function main(){
  const plan=await loadPlan()
  REGISTRY=await loadRegistry()
  setupTabs(plan)
  setupVisuals()
  setupAudioAnalyzer()
  setupMIDI()
  setupTopbar()
  document.getElementById('apply').onclick=applyControls
  document.getElementById('macro_hush').onclick=()=>applyMacro('hush')
  document.getElementById('macro_xfade').onclick=()=>applyMacro('xfade')
  document.getElementById('macro_halftime').onclick=()=>applyMacro('halftime')
  const mr=document.getElementById('macro_ramp'); if(mr) mr.onclick=()=>applyMacro('ramp')
  const mx=document.getElementById('macro_relax'); if(mx) mx.onclick=()=>applyMacro('relax')
  const ie=document.getElementById('insertExample'); if(ie) ie.onclick=insertExample
  document.getElementById('copy').onclick=copyCode
  document.getElementById('download').onclick=downloadCode
  ;['cc_gain','cc_speed','cc_shape','cc_lpf','cc_hpf','note_hush','note_xfade','note_halftime'].forEach(id=>{
    const el=document.getElementById(id); if(el) el.onchange=saveCustomMapping
  })
  const sm=document.getElementById('saveMap'); if(sm) sm.onclick=saveCustomMapping
  const ea=document.getElementById('exportAudit'); if(ea) ea.onclick=exportAudit
  const gen=document.getElementById('generate'); if(gen) gen.onclick=generatePattern
  const os=document.getElementById('openStrudel'); if(os) os.onclick=()=>{ try{ window.open('https://strudel.cc','_blank'); audit('openStrudel',{}) }catch(e){} }
  const mdl=document.getElementById('comp_model'); if(mdl) mdl.onchange=(e)=>{ const ms=document.getElementById('modelStatus'); if(ms) ms.textContent=(e.target.value==='local-llm'?'LLM: idle':'deterministic') }
  const tm=document.getElementById('testModel'); if(tm) tm.onclick=async ()=>{
    const ms=document.getElementById('modelStatus'); if(ms) ms.textContent='LLM: ping'
    const endpoints=['http://localhost:11534','http://localhost:11434']
    for(const base of endpoints){
      try{
        const r=await fetch(base+'/api/tags',{method:'GET'})
        if(r.ok){ const j=await r.json(); if(ms) ms.textContent='LLM: ok ('+((j.models&&j.models.length)||'0')+')'; audit('llmTest',{ok:true,count:(j.models||[]).length,endpoint:base}); return }
      }catch(e){}
    }
    if(ms) ms.textContent='LLM: unavailable'
    audit('llmTest',{ok:false})
  }
}
main()
window.addEventListener('load', ()=>{
  restorePreferences()
  const sc=document.getElementById('startCue'); if(sc) sc.onclick=startCue
  const st=document.getElementById('stopCue'); if(st) st.onclick=stopCue
  const th=document.getElementById('theme'); if(th) th.addEventListener('change', savePreferences)
  const vp=document.getElementById('visualPreset'); if(vp) vp.addEventListener('change', savePreferences)
  const sm=document.getElementById('sceneMode'); if(sm) sm.addEventListener('change', savePreferences)
  const ss=document.getElementById('sceneStability'); if(ss) ss.addEventListener('change', savePreferences)
  const tr=document.getElementById('transitions'); if(tr) tr.addEventListener('change', savePreferences)
  const cm=document.getElementById('comp_match'); if(cm) cm.addEventListener('change', savePreferences)
  const mdl=document.getElementById('comp_model'); if(mdl) mdl.addEventListener('change', savePreferences)
  const mn=document.getElementById('comp_model_name'); if(mn) mn.addEventListener('change', savePreferences)
  const mt=document.getElementById('comp_max_tokens'); if(mt) mt.addEventListener('change', savePreferences)
  const cp=document.getElementById('controllerPreset'); if(cp) cp.addEventListener('change', savePreferences)
})
