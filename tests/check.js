function checks(files,engine) {
  const cases=JSON.parse(files["tests/expected.json"]),paths=[];
  for (const f of Object.keys(files).filter(k=>/^tests\/reference_.*\.json$/.test(k)).sort()) {
    const data=JSON.parse(files[f]);
    cases.push(...(data.checks||[]),...(data.probes||[]));
    paths.push(...(data.paths||[]));
  }
  let n=0;
  function expect(ok,id) {if(!ok)throw new Error(id);n++}
  const e=engine(files), q=opts=>e.query(opts).associations;
  for(const t of cases)expect(q(t).map(x=>x.variant_id).join()===t.expected.join(),t.test);
  expect(q({word:"2:6:6",reader:"warsh-an-nafi",all:["tashil.2","ibdal.2"]}).length===0,"cross-option");
  expect(q({word:"2:6:6",category:"hamza.double",all:["tahqiq.1","tashil.2"],not:["idkhal"]}).length===4,"ordered double hamza");
  expect(q({word:"2:6:6",category:"hamza.double",reader:"warsh-an-nafi",any:["tashil.2","ibdal.2"]}).length===2,"OR");
  expect(q({reader:"ashab",word:"2:2:6",category:"imala"}).length===6,"group");
  expect(q({reader:"nafi",word:"1:4:1",category:"farsh"}).length===2,"imam");
  expect(q({word:"2:4:2",mode:"mentions"}).length===0&&q({word:"2:4:2",mode:"references"}).length>0,"references");
  expect(e.query({word:"1:1:4"}).coverage_status==="not_processed","unprocessed");
  expect(e.query({word:"9:1:1"}).coverage_status==="outside_pilot","unknown");
  expect(e.query({word:"2:8:11"}).related_constraints.includes("b4-badal-pair")&&!e.index["2:8:11"].includes("b4-badal-pair"),"constraint target");
  expect(q({word:"2:8:8",category:"madd.badal"}).reduce((s,x)=>s+x.facets.allowed_arid.length,0)===6,"six permitted pairs");
  expect(q({word:"2:8:8",category:"sakt",reader:"khallad-an-hamza",facets:{khulf:true},all:["sakt"]}).length===1,"khulf");
  expect(q({word:"2:2:5",passage:"b5-kabir1"}).length===1&&q({word:"2:2:6",passage:"b5-kabir1"}).length===1,"both boundary members");
  const path="data/canonical/budur-0003.jsonl";
  for(const [old,value] of [['"ref":"b3-yuminun"','"ref":"b3-yuminun2"'],['"ref":"b3-yuminun"','"ref":"missing"'],['"2:3:7"','"2:3:99"'],['"warsh-an-nafi"','"unknown"']]) {
    let rejected=false;
    try{engine({...files,[path]:files[path].replace(old,value)})}catch(err){rejected=true}
    expect(rejected,value);
  }
  expect(e.records.length>=129 && e.rows.length>=1653,"scope");
  expect(e.index["2:25:34"].includes("b6c-rub-end"),"end of first rub");
  expect(e.metrics.qul_locations>=451 && e.metrics.annotated_locations>=107,"anchors");
  for(const word of ["2:26:37","2:26:38"]) {
    expect(e.query({word,category:"madd.munfasil"}).unattributed_passages.some(p=>p.id==="b7-bi-illa"),"classification");
    expect(!e.query({word,reader:"hafs-an-asim"}).unattributed_passages.length,"reader scope");
  }
  expect(e.query({word:"2:26:37",context:"waqf"}).unattributed_passages.length===0,"waqf scope");
  expect(e.query({word:"2:26:37",context:"wasl"}).unattributed_passages.length===1,"wasl scope");
  const family=engine(files);
  const combinationsList=family.combinations();
  const counts=[["qalun-an-nafi",18],["warsh-an-nafi",18],["bazzi-an-ibn-kathir",6],["qunbul-an-ibn-kathir",6],
                ["ibn-wardan-an-abu-jafar",3],["ibn-jammaz-an-abu-jafar",3],["ruways-an-yaqub",3],["susi-an-abu-amr",6],["duri-an-abu-amr",9]];
  for(const [reader,num] of counts)expect(combinationsList.filter(x=>x.scope==="2:31:12-13_to_15"&&x.reader===reader).length===num,"2:31 "+reader);
  for(const [reader,num] of [["khalaf-an-hamza",13],["khallad-an-hamza",13],["hisham-an-ibn-amir",5]])
    expect(combinationsList.filter(x=>x.scope==="2:31:12_waqf"&&x.reader===reader).length===num,"waqf "+reader);
  expect(new Set(combinationsList.map(x=>JSON.stringify([x.scope,x.reader,x.variants]))).size===147,"unique contextual paths");
  const stops=q({reader:"khalaf-an-hamza",passage:"b8a-haulai-waqf",context:"waqf"});
  expect(!stops.some(r=>r.ops.includes("tashil.1")&&r.ops.includes("tashil.2")&&r.facets.inner_length!==r.facets.final_length),"excluded lengths");
  const pairset=id=>q({reader:"warsh-an-nafi",passage:id,context:"wasl"}).map(r=>[r.facets.length,r.facets.method].join("/")).sort().join(",");
  for(const id of ["b8b-liadam-aba","b8b-talaqqa-badal"])
    expect(pairset(id)==="ishba/fath,ishba/taqlil,qasr/fath,tawassut/taqlil","badal and imala "+id);
  expect(!q({word:"2:33:7",reader:"hamza",mode:"mentions",passage:"b8b-biasma-repeat"}).length,"repeated form 2:33");
  expect(!q({word:"2:35:2",reader:"hamza",mode:"mentions",passage:"b8b-yaadam-repeat"}).length,"repeated call 2:35");
  expect(q({word:"2:40:2",reader:"warsh-an-nafi",category:"madd.badal"}).every(r=>r.ops.includes("no_badal")),"exception 2:40");
  expect(!q({passage:"b8c-rub-end"}).length&&e.index["2:43:7"].includes("b8c-rub-end"),"structural marker 2:43");
  for(const [word,reader] of [["2:31:3","warsh-an-nafi"],["2:31:3","khallad-an-hamza"],["2:33:2","warsh-an-nafi"],["2:33:16","warsh-an-nafi"],["2:33:16","khalaf-an-hamza"]]){
    const res=e.query({word,reader,mode:"mentions"});
    expect(res.general_mentions.length===1 && !res.associations.length,"name without local operation "+word+" "+reader);
  }
  expect(!e.query({word:"2:31:3",reader:"hafs-an-asim"}).general_mentions.length,"unmentioned narration");
  const supplement=JSON.parse(files["tests/reference_008.json"]);
  for(const t of paths)expect(combinationsList.filter(x=>x.scope===t.scope&&x.reader===t.reader).length===t.count,t.test);
  const matrix=JSON.parse(files["tests/inventory.json"]);
  let matrixChecks=0;
  for(const [passage,keys,when,...rules] of matrix.cases){
    const words=keys.split(" "),word=words[0],source=e.records.find(p=>p.id===passage);
    expect(source.words.join(" ")===keys,"anchor "+passage);
    const parsed=rules.map(rule=>rule.split(" ")),allowed=["imala","taqlil","fath","no_imala","no_taqlil","idgham","no_idgham","izhar","ikhfa","ghunna"];
    for(const [i,reader] of matrix.readers.entries())for(const context of ["wasl","waqf"]){
      const expected=(when==="both"||when===context?parsed.filter(([, ...ids])=>ids.includes(String(i+1))).map(([op])=>op):[]).sort();
      const results=q({passage,word,reader,context});
      const actual=Array.from(new Set(results.flatMap(r=>r.ops).filter(o=>allowed.includes(o)))).sort();
      expect(actual.join()===expected.join()&&Boolean(results.length)===Boolean(expected.length),[passage,reader,context,actual,expected].join(" | "));
      matrixChecks++;
    }
  }
  const joins=q({passage:"b8d-haythu",reader:"susi-an-abu-amr",context:"wasl"});
  expect(joins.map(x=>x.ops.join("+")).sort().join()===[...["sukun","ishmam"].flatMap(m=>["qasr","tawassut","madd"].map(l=>"idgham+"+m+"+"+l)),"idgham+rawm+qasr"].sort().join(),"seven forms 2:35:10");
  const nahnu=q({passage:"b8d-nahnu",reader:"susi-an-abu-amr",context:"wasl"});
  expect(nahnu.length===3&&nahnu.every(x=>x.facets.letters.join("")==="نن")&&nahnu.filter(x=>x.facets.technical_term==="ikhtilas").length===1,"nun only 2:30:18");
  expect(e.query({word:"2:43:7"}).unattributed_passages.some(x=>x.id==="b8c-rub-end"),"structural marker returned");
  for(const n of [21,22,23,60,86,87,88,89,90,91]){
    const {word,reader}=supplement.cases[n-1];
    const res=e.query({word,reader,mode:"mentions"});
    expect(res.general_mentions.length===1&&res.associations.length===0,"general "+n);
  }
  for(const i of [21,22,23,86,87,88,89,90,91]){
    const {word,reader,context}=supplement.cases[i-1];
    expect(e.query({word,reader,context,mode:"mentions"}).general_mentions.length===1,"context of reminder "+i);
  }
  expect(e.query({reader:"warsh-an-nafi",word:"2:33:2",context:"wasl"}).general_mentions.length===0,"unspecified local context");
  const warsh31=combinationsList.filter(x=>x.scope==="2:31:12-13_to_15"&&x.reader==="warsh-an-nafi");
  for(let i=1;i<=3;i++)expect(warsh31.filter(c=>c.variants.includes("b8a-adam.v"+i)&&c.variants.includes("b8a-anbiuni-badal.v"+i)).length===(4-i)*3,"equal badal and length "+i);
  const known=new Set(e.rows.map(r=>r.reader+"#"+r.variant_id));
  expect(combinationsList.every(c=>c.variants.every(v=>known.has(c.reader+"#"+v))),"membership of each path");
  const junction={passage:"b9d-nara-wasl",reader:"susi-an-abu-amr",context:"wasl"};
  expect(q(junction).map(r=>r.ops.join("+")).sort().join()==="fath+tafkhim,imala+tafkhim,imala+tarqiq","three forms 2:55");
  expect(!q({...junction,all:["fath","tarqiq"]}).length,"forbidden couple 2:55");
  expect(combinationsList.filter(x=>x.scope==="2:55:8+9"&&x.reader===junction.reader).length===3,"paths 2:55");
  expect(e.query({word:"2:59:18"}).unattributed_passages.some(x=>x.id==="b9c-rub-end"),"third rub marker");
  expect(!q({word:"2:45:5",context:"waqf",reader:"warsh-an-nafi",all:["naql"]}).length,"no naql before join");
  expect(q({word:"2:45:6",context:"waqf",reader:"warsh-an-nafi",all:["naql"]}).length===1,"naql through illa");
  expect(!q({word:"2:54:20",reader:"susi-an-abu-amr",mode:"mentions",category:"hamza.single"}).length,"second occurrence distinction");
  expect(!q({word:"2:54:13",reader:"susi-an-abu-amr",all:["ibdal"]}).length,"exception 2:54");
  expect(!q({word:"2:58:9",reader:"khallad-an-hamza",context:"wasl",mode:"references"}).length,
         "derived rule stays out of the reference-only search");
  const warsh="warsh-an-nafi";
  const starts={word:"2:71:18",reader:warsh,context:"ibtida",category:"madd.badal"};
  expect(q({...starts,facets:{entry:"lam"}}).map(r=>r.facets.harakat).join()==="2","lam only");
  expect(q({...starts,facets:{entry:"hamzat_wasl"}}).map(r=>r.facets.harakat).join()==="2,4,6","hamzat al-wasl");
  expect(q({...starts,reader:"ibn-wardan-an-abu-jafar"}).length===0,"no transfer from Warsh");
  for(const reader of matrix.readers) {
    const result=q({reader,word:"2:74:7",category:"ha.vowel"});
    const corrected=![1,5,6,13,14,15,16].includes(matrix.readers.indexOf(reader)+1);
    expect(result.length===1 && result[0].ops.join()===(corrected?"kasra.ha":"sukun.ha")
      && (result[0].kind==="editorial_correction")===corrected,"erratum 2 "+reader);
  }
  expect(!q({word:"2:74:7",reader:"hafs-an-asim",mode:"mentions"}).length,"separate appendix");
  expect(e.query({word:"2:74:37"}).unattributed_passages.some(p=>p.id==="b10c-rub-end"),"fourth rub marker");
  for(const word of ["2:61:41","2:61:52"])
    expect(e.query({word,reader:warsh,category:"madd.badal"}).general_mentions.length===1 &&
           !e.query({word,reader:warsh,category:"madd.badal",context:"wasl"}).general_mentions.length,"unquantified badal "+word);
  const pair86={reader:warsh,passage:"b11c-dunya-badal"};
  for(const [word,context,joined] of [["2:86:5","waqf",false],["2:86:6","waqf",true],["2:86:5","wasl",true],
                                       ["2:86:6","wasl",true],["2:85:38","wasl",false],["2:86:6","ibtida",false]]){
    const pairs=q({...pair86,word,context}).map(r=>r.facets.method+"/"+r.facets.harakat);
    expect(pairs.join()===(joined?"fath/2,fath/6,taqlil/4,taqlil/6":""),"pairs "+word+context);
  }
  for(const reader of ["ruways-an-yaqub","rawh-an-yaqub"])for(const mode of ["mentions","references","all"]){
    const opts={reader,mode,category:"ha.vowel"};
    expect(q({...opts,word:"2:79:5"}).length===Number(mode==="all") &&
           q({...opts,word:"2:79:20"}).length===1,"prefix "+reader+mode);
  }
  expect(e.query({word:"2:91:30"}).unattributed_passages.some(p=>p.id==="b11c-rub-end"),"fifth rub marker");
  const compareAt=(word,reader,context,against)=>e.compare({word,reader,context,against}).items;
  for(const [word,who,context,status,other] of [
    ["2:93:17","ruways-an-yaqub","wasl","different_ops"],
    ["2:93:17","ruways-an-yaqub","waqf","same_ops"],
    ["2:93:22","duri-an-abu-amr","wasl","overlapping_ops","susi-an-abu-amr"],
    ["2:96:23",warsh,"wasl","insufficient_evidence"],
    ["2:96:23","qalun-an-nafi","wasl","insufficient_evidence"],
    ["2:97:5","shuba-an-asim","wasl","different_ops"]])
    expect(compareAt(word,who,context,other)[0].comparison===status,"compare "+word+context);
  for(const reader of ["all","hamza","unknown","hafs-an-asim"]){
    let rejected=false;
    try{compareAt("2:97:5",reader,"wasl")}catch{rejected=true}
    expect(rejected,"ambiguous or identical transmission "+reader);
  }
  for(const word of ["2:105:25","2:106:1"]){
    const x={word,reader:"susi-an-abu-amr",passage:"b12d-azim"};
    expect(q({...x,context:"wasl"}).length===1&&!q({...x,context:"waqf"}).length,"cross-quarter "+word);
  }
  for(const reader of matrix.readers){
    const x={word:"2:105:11",reader,passage:"b12c-an-yunazzala"};
    expect(!q({...x,mode:"references"}).length&&!q({...x,context:"waqf"}).length,"inference "+reader);
    expect(q({...x,context:"wasl"})[0].ops.join()==="idgham,"+(reader==="khalaf-an-hamza"?"no_ghunna":"ghunna"),
           "derived idgham "+reader);
  }
  expect(!e.compare({word:"2:98:7",reader:"shuba-an-asim",mode:"mentions",context:"wasl"}).items.length,"repeated name");
  expect(e.query({word:"2:105:25"}).unattributed_passages.some(p=>p.id==="b12c-rub-end"),"sixth rub marker");
  const pairs13=[
    ["b13a-badal-lin","2:106:4","2:106:18","badal_harakat","lin_harakat","2/4,4/4,6/4,6/6"],
    ["b13c-dunya-badal","2:114:24","2:114:28","method","harakat","fath/2,fath/6,taqlil/4,taqlil/6"]
  ];
  for(const [passage,a,b,x,y,pairs] of pairs13){
    for(const word of [a,b])for(const context of ["wasl","waqf","ibtida"]){
      const values=q({reader:warsh,passage,word,context}).map(r=>r.facets[x]+"/"+r.facets[y]);
      expect(values.join()===(context==="wasl"||(context==="waqf"&&word===b)?pairs:""),passage+word+context);
    }
  }
  for(const word of ["2:113:24","2:113:25"]){
    const reader="susi-an-abu-amr";
    expect(q({word,reader,context:"wasl"}).map(r=>r.ops.join()).join()==="ikhfa,ghunna","mim "+word);
    expect(!q({word,reader,context:"waqf"}).length,"mim stop "+word);
  }
  const preferred=q({word:"2:117:11",context:"waqf",all:["rawm"]});
  expect(preferred.length===18&&preferred.every(r=>r.facets.recommended===true),"recommended rawm");
  const stop109=q({word:"2:109:27",context:"waqf",passage:"b13b-biamrihi"});
  expect(stop109.length===4&&stop109.every(r=>r.facets.rawm_on_ha_requires==="no_sila"),"conditional sila");
  for(const context of ["wasl","waqf"]){
    expect(q({reader:"susi-an-abu-amr",word:"2:106:6",context,all:["tahqiq","no_ibdal"]}).length===1,"exception "+context);
    expect(e.query({word:"2:112:8",context}).unattributed_passages.length===(context==="wasl"?1:0),"sila "+context);
    expect(q({word:"2:123:10",context,all:["ya"]}).length===20,"ya "+context);
  }
  for(const word of ["2:109:32","2:113:6","2:113:12"])for(const mode of ["mentions","references","all"]){
    const found=q({word,context:"waqf",mode,reader:"hisham-an-ibn-amir"});
    expect(found.length===(mode==="all"?4:0)&&found.every(r=>r.facets.tanwin===false),"shay "+word+mode);
  }
  expect(e.query({word:"2:123:18"}).unattributed_passages.some(p=>p.id==="b13c-rub-end"),"seventh rub marker");
  expect(e.query({word:"2:142:1"}).coverage_status==="outside_pilot","end of coverage");
  const eightWarsh={reader:warsh,passage:"b14b-badal-dhat-ya"};
  for(const n of [2,16,17,18,20,21])for(const context of ["wasl","waqf"]){
    const rows=q({...eightWarsh,word:"2:136:"+n,context});
    const values=rows.map(({facets:f})=>[f.harakat,f.method,f.allowed_arid.length].join("/"));
    expect(values.join()===(context==="wasl"||n===21?"2/fath/3,4/taqlil/2,6/fath/1,6/taqlil/1":""),"badal 136 "+n+context);
  }
  for(const [reader,num] of [["khalaf-an-hamza",5],["khallad-an-hamza",3]]){
    const opts={reader,word:"2:140:14",context:"waqf"};
    expect(q({...opts,facets:{entry:"isolated"}}).length===2,"isolated "+reader);
    expect(q({...opts,facets:{entry:"joined"}}).length===num,"joined "+reader);
    expect(!q({...opts,all:["naql","tahqiq.2"]}).length,"forbidden naql "+reader);
    expect(!q({...opts,word:"2:140:13"}).length,"qul stop "+reader);
  }
  for(const key of "124:3 125:10 125:14 126:3 127:3 130:5 132:3 133:20 135:10 136:10 140:4".split(" ")){
    const list=q({word:"2:"+key,passage:"b14a-ibrahim-"+key.replace(":","-")});
    expect(list.length===21&&new Set(list.map(r=>r.reader)).size===20,"ibrahim "+key);
  }
  expect(q({word:"2:140:14",reader:warsh,context:"wasl",all:["tahqiq.1"]}).length===0,"Warsh naql");
  expect(e.query({word:"2:141:15"}).unattributed_passages.some(p=>p.id==="b14c-rub-end"),"eighth rub marker");
  return {checks:n,reference_comparisons:cases.length+paths.length,distinct_cases:new Set([...cases,...paths].map(t=>t.test)).size,inventory_comparisons:matrixChecks};
}
if(typeof module!=="undefined") module.exports=checks;
