const http = require("http");
const https = require("https");
const { URL } = require("url");
function client(u){ return u.protocol === "https:" ? https : http; }
function absolute(base, value){ try { return new URL(value, base).toString(); } catch(e){ return value; } }
module.exports = function(req,res){
  res.setHeader("Access-Control-Allow-Origin","*");
  res.setHeader("Access-Control-Allow-Headers","Range,Content-Type");
  const target=String((req.query&&req.query.u)||"");
  if(!/^https?:\/\//i.test(target)) return res.status(400).send("url invalida");
  const u=new URL(target); const headers={"User-Agent":"Mozilla/5.0 Chrome/124 Safari/537.36"};
  if(req.headers.range) headers.Range=req.headers.range;
  const r=client(u).get(u,{headers},up=>{
    const ct=String(up.headers["content-type"]||""); const isM3u=/mpegurl|\.m3u8(?:$|\?)/i.test(ct+" "+u.pathname);
    if(isM3u){let data="";up.setEncoding("utf8");up.on("data",x=>data+=x);up.on("end",()=>{const out=data.split(/\r?\n/).map(line=>{if(!line||line[0]==="#"){return line.replace(/URI="([^"]+)"/g,(m,v)=>`URI="/api/proxy?u=${encodeURIComponent(absolute(u,v))}"`);}return `/api/proxy?u=${encodeURIComponent(absolute(u,line.trim()))}`}).join("\n");res.setHeader("Content-Type","application/vnd.apple.mpegurl");res.status(200).send(out);});return;}
    res.statusCode=up.statusCode||200; ["content-type","content-length","content-range","accept-ranges"].forEach(h=>{if(up.headers[h])res.setHeader(h,up.headers[h]);}); up.pipe(res);
  });
  r.on("error",e=>{if(!res.headersSent)res.status(502).send("proxy error")}); r.setTimeout(20000,()=>r.destroy());
};
