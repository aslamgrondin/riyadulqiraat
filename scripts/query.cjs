const fs=require("node:fs"),path=require("node:path"),pilot=require("./pilot.js"),checks=require("../tests/check.js");
const root=path.resolve(__dirname,".."), files={};
for(const dir of ["registry","data/canonical","sources","tests"]) {
  for(const file of fs.readdirSync(path.join(root,dir)).filter(x=>/\.jsonl?$/.test(x))){
    files[dir+"/"+file]=fs.readFileSync(path.join(root,dir,file),"utf8");
  }
}
for (const name of ["registry/book_conventions/budur-al-qadi.json","schemas/schema.sql","state/issues.jsonl"])
  files[name]=fs.readFileSync(path.join(root,name),"utf8");
const q=process.argv[2];
if(q==="export"){
  const out=require("./export.js")(files,pilot);
  for(const [name,data] of Object.entries(out)){
    const dest=path.join(root,"exports","js",name);
    fs.mkdirSync(path.dirname(dest),{recursive:true});
    fs.writeFileSync(dest,data,"utf8");
  }
  console.log(Object.keys(out).length+" files"); process.exit(0);
}
if(q==="compare"){
  console.log(JSON.stringify(pilot(files).compare(JSON.parse(process.argv[3])),null,2));
  process.exitCode=0;
} else console.log(JSON.stringify(q==="combinations"?pilot(files).combinations():q==="test"?checks(files,pilot):q?pilot(files).query(JSON.parse(q)):pilot(files).metrics,null,2));
