// Local synthetic-only inquiry persistence; no network or personal data.
function saveInquiry(storage, input) {
 if (!input || !/^[A-Za-z0-9_-]{1,64}$/.test(input.id||"") || !["cart","store"].includes(input.model)) return {ok:false,error:"invalid"};
 try {
 const raw=storage.getItem("xp-test-inquiries");
 const rows=raw===null?[]:JSON.parse(raw);
 if(!Array.isArray(rows)) throw Error("corrupt");
 if(rows.some(r=>r.id===input.id)) return {ok:true,duplicate:true};
 storage.setItem("xp-test-inquiries",JSON.stringify([...rows,{id:input.id,model:input.model}]));
 return {ok:true,duplicate:false};
 } catch(e){return {ok:false,error:"storage",retry:true};}
}
function testInquiry(){
 let raw=null, fail=false;
 const storage={getItem:()=>raw,setItem:(k,v)=>{if(fail)throw Error("quota");raw=v}};
 const a={id:"synthetic-1",model:"cart"}, b={id:"synthetic-2",model:"store"};
 const results=[];
 function check(name,ok){results.push({name,ok});if(!ok)throw Error(name)}
 check("save",saveInquiry(storage,a).ok);
 check("persist",JSON.parse(raw).length===1);
 check("duplicate",saveInquiry(storage,a).duplicate&&JSON.parse(raw).length===1);
 check("invalid",!saveInquiry(storage,{id:"",model:"cart"}).ok);
 fail=true;check("error",saveInquiry(storage,b).retry&&JSON.parse(raw).length===1);
 fail=false;check("retry",saveInquiry(storage,b).ok&&JSON.parse(raw).length===2);
 raw="bad";check("corrupt",saveInquiry(storage,a).retry&&raw==="bad");
 return results;
}
if(typeof module!=="undefined")module.exports={saveInquiry,testInquiry};
