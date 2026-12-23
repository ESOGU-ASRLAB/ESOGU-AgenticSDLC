const [port,...urls]=process.argv.slice(2), z=ms=>new Promise(r=>setTimeout(r,ms));
for(const u of urls){
 const [name,url]=u.split('=');
 const t=await (await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent(url)}`,{method:'PUT'})).json();
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let id=0; const p=new Map(); ws.onmessage=m=>{const d=JSON.parse(m.data); if(d.id){p.get(d.id)(d.result);p.delete(d.id)}};
 const ev=async e=>{const i=++id; const r=await new Promise(res=>{p.set(i,res);ws.send(JSON.stringify({id:i,method:'Runtime.evaluate',params:{expression:`(async()=>{${e}})()`,awaitPromise:true,returnByValue:true}}))}); return r.exceptionDetails?('EXC '+(r.exceptionDetails.exception?.description||'')):r.result.value};
 await z(3500); const o={name};
 const vis="const v=[...document.querySelectorAll('#intake button')].at(-1);", msg="return document.getElementById('message').textContent;";
 o.createVisible_readOnly=await ev(vis+"return v.checkVisibility();");
 o.message_after_refusal=await ev("const f=document.getElementById('intake');f.elements.project.value='probe-x';f.elements.title.value='p';f.elements.brief.value='p';f.requestSubmit();await new Promise(r=>setTimeout(r,1500));"+msg);
 o.after_same_section=await ev("document.getElementById('nav-workspace').click();await new Promise(r=>setTimeout(r,500));"+msg);
 o.after_chat=await ev("document.getElementById('nav-chat').click();await new Promise(r=>setTimeout(r,500));"+msg);
 o.after_back=await ev("document.getElementById('nav-workspace').click();await new Promise(r=>setTimeout(r,1200));"+msg);
 o.createVisible_ifWritable=await ev("const d=await (await request('/api/overview?project=')).json();const ro=d.read_only_mode;d.read_only_mode=false;displayOverview(d);"+vis+"const a=v.checkVisibility();d.read_only_mode=ro;displayOverview(d);return {overviewReadOnly:ro,visible:a};");
 console.log(JSON.stringify(o,null,1)); ws.close();
}
