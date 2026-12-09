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
  expect(new Set(combinationsList.map(x=>JSON.stringify([x.scope,x.reader,x.variants]))).size===121,"unique contextual paths");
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
    const parsed=rules.map(rule=>rule.split(" ")),allowed=["imala","taqlil","fath","no_imala","no_taqlil","idgham","no_idgham","izhar"];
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
  return {checks:n,reference_comparisons:cases.length+paths.length,distinct_cases:new Set([...cases,...paths].map(t=>t.test)).size,inventory_comparisons:matrixChecks};
}
if(typeof module!=="undefined") module.exports=checks;
