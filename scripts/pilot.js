/* Locally sourced combinations, not a general recitation path engine. */
function combinations(engine) {
  const {query}=engine;
  const get=(reader,passage,context)=>query({reader,passage,context}).associations;
  const out=[];
  function append(scope,reader,items) {
    out.push({scope,reader,variants:items.map(x=>x.variant_id),pages:[...new Set(items.map(x=>x.page))]});
  }
  for(const reader of ["qalun-an-nafi","warsh-an-nafi","bazzi-an-ibn-kathir","qunbul-an-ibn-kathir",
                       "ibn-wardan-an-abu-jafar","ibn-jammaz-an-abu-jafar","ruways-an-yaqub","susi-an-abu-amr","duri-an-abu-amr"]) {
    const link=get(reader,"b8a-haulai-in","wasl");
    const stop=get(reader,"b8a-sadiqin","waqf");
    const mim=get(reader,"b8a-kuntum","wasl");
    const b1=get(reader,"b8a-adam","wasl"), b2=get(reader,"b8a-anbiuni-badal","wasl");
    for(const l of link) for(const end of stop) {
      if(reader==="qalun-an-nafi") {
        if(l.facets.method!=="main_text"||!l.facets.arid_choices.includes(end.facets.length))continue;
        for(const m of mim)if(l.facets.mim_choices.includes(m.ops[0]==="sukun.mim"?"sukun":m.ops[0]))
          append("2:31:12-13_to_15",reader,[m,l,end]);
      } else if(reader==="warsh-an-nafi") {
        for(const first of b1)for(const second of b2) {
          if(first.facets.length!==second.facets.length)continue;
          if(!first.facets.allowed_arid.includes(end.facets.length)||!second.facets.allowed_arid.includes(end.facets.length))continue;
          if(!end.facets.allowed_badal.includes(first.facets.length))continue;
          append("2:31:12-13_to_15",reader,[first,second,l,end]);
        }
      } else append("2:31:12-13_to_15",reader,[l,end]);
    }
  }
  for(const reader of ["khalaf-an-hamza","khallad-an-hamza","hisham-an-ibn-amir"])
    for(const stop of get(reader,"b8a-haulai-waqf","waqf"))append("2:31:12_waqf",reader,[stop]);
  for(const [id,scope] of [["b8b-liadam-aba","2:34:5+9"],["b8b-talaqqa-badal","2:37:1+2"]])
    for(const choice of get("warsh-an-nafi",id,"wasl"))append(scope,"warsh-an-nafi",[choice]);
  for(const path of get("susi-an-abu-amr","b9d-nara-wasl","wasl"))
    append("2:55:8+9","susi-an-abu-amr",[path]);
  const warsh="warsh-an-nafi";
  for(const join of get(warsh,"b10c-qalu-alan","wasl"))
    for(const choice of get(warsh,"b10c-alan-badal","wasl"))
      append("2:71:17+18_wasl",warsh,[join,choice]);
  for(const start of get(warsh,"b10c-alan-badal","ibtida"))
    append("2:71:18_ibtida",warsh,[start]);
  for(const [scope,pid] of [["2:86:5+6","b11c-dunya-badal"],["2:106:4+18","b13a-badal-lin"],
                           ["2:114:24+28","b13c-dunya-badal"]])
    for(const pair of get(warsh,pid,"wasl")) append(scope,warsh,[pair]);
  for(const stop of get(warsh,"b14a-musalla","waqf"))
    append("2:125:11_waqf",warsh,[stop]);
  for(const choice of get(warsh,"b14b-badal-dhat-ya","wasl"))
    append("2:136:2+16+17+18+20+21",warsh,[choice]);
  for(const reader of ["khalaf-an-hamza","khallad-an-hamza"])
    for(const stop of get(reader,"b14c-qul-waqf","waqf"))
      append("2:140:13+14_waqf",reader,[stop]);
  for(const pair of get(warsh,"b16b-abaahum-shayan","wasl"))
    append("2:170:17+20",warsh,[pair]);

  // A summary selects one realization at each linked word, never a free product.
  function unique(matches,pid) {
    if(matches.length!==1)throw new Error(pid+": expected one matching local reading, got "+matches.length);
    return matches[0];
  }
  for(const [scope,pid,targets] of [
    ["2:177:12+15+18+19+24+25+34_wasl","b17a-badal-dhat",["b17d-qurba","b17d-yatama"]],
    ["2:178:3+13+14+20_wasl","b17b-badal-dhat-lin",["b17d-untha","b17d-bil-untha"]]
  ]) {
    for(const summary of get(warsh,pid,"wasl")) {
      const linked=targets.map(target=>unique(get(warsh,target,"wasl")
        .filter(x=>x.ops.includes(summary.facets.dhat_ya)),target));
      append(scope,warsh,[summary,...linked]);
    }
  }
  const qalun="qalun-an-nafi";
  for(const summary of get(qalun,"b17c-qalun-six","wasl")) {
    const linked=["b17c-dai","b17c-daan"].map(pid=>unique(get(qalun,pid,"wasl")
      .filter(x=>x.facets.choice===summary.facets.ya),pid));
    append("2:186:9+10+11+16+17_wasl",qalun,[summary,...linked]);
  }
  for(const reader of ["khalaf-an-hamza","khallad-an-hamza"]) {
    for(const previous of ["isolated","no_sakt","sakt"]) {
      if(previous==="sakt"&&reader!=="khalaf-an-hamza")continue;
      const scope="2:184:13_waqf_"+(previous==="isolated"?"":"after_")+previous;
      for(const stop of get(reader,"b17e-ayyam-ukhar","waqf")) {
        const allowed=stop.facets.previous;
        if(allowed.includes(previous)||(previous==="sakt"&&allowed.includes("sakt_if_khalaf")))
          append(scope,reader,[stop]);
      }
    }
  }
  for(const reader of ["hisham-an-ibn-amir","khalaf-an-hamza","khallad-an-hamza"]) {
    for(const stop of get(reader,"b17a-basa-finale","waqf")) {
      const medial=unique(get(reader,"b17a-basa-mediane","waqf"),"b17a-basa-mediane");
      append("2:177:42_waqf",reader,[stop,medial]);
    }
  }
  // Rawm is shared. These are four school memberships for three realizations.
  const susi="susi-an-abu-amr";
  for(const school of [1,2])
    for(const option of get(susi,"b17d-shahr-ramadan","wasl"))
      if(option.facets.schools.includes(school))
        append("2:185:1-2_wasl_school_"+school,susi,[option]);
  // Keep the two links in 2:200 independent.
  for(const pair of get(warsh,"b18b-badal-dhikra","wasl")) {
    const ra=unique(get(warsh,"b18b-dhikra","wasl").filter(x=>
      x.variant_id===pair.facets.ra_variant && x.facets.ra===pair.facets.ra &&
      x.facets.allowed_badal.includes(pair.facets.badal_harakat)),"b18b-dhikra");
    append("2:200:7+10",warsh,[pair,ra]);
  }
  for(const [verse,scope] of [[200,"2:200:18+22"],[201,"2:201:7+10"]]) {
    const pid="b18d-dunya-"+verse;
    for(const badal of get(warsh,"b18e-akhira-badal-"+verse,"wasl"))
      for(const method of badal.facets.allowed_when_linked) {
        const dunya=unique(get(warsh,pid,"wasl").filter(x=>x.ops.includes(method)),pid);
        append(scope,warsh,[dunya,badal]);
      }
  }
  return out;
}
/* Portable query engine. No I/O, network, or dependency. */
function pilot(files) {
  "use strict";
  const parse = path => JSON.parse(files[path]);
  const reg = parse("registry/readers.json");
  const groups = parse("registry/reader_groups.json").groups;
  const symbols = parse("registry/reader_symbols.json").symbols;
  const locations = parse("sources/qul.json").verified_locations;
  const records = Object.keys(files).filter(p => /^data\/canonical\/budur-\d+[a-z]?\.jsonl$/.test(p))
    .sort().flatMap(p=>files[p].trim().split(/\r?\n/).map(x=>JSON.parse(x)));
  const unique = a=>[...new Set(a)];
  const check=(test,why)=>{if(!test)throw new Error(why)};
  const roles=reg.narrations.map(n=>n.id), byId = new Map(records.map(a=>[a.id,a]));
  const maps = new Map(roles.map(x=>[x,[x]]));
  for (const i of reg.readings) {
    const children=reg.narrations.filter(n=>n.reading_id===i.id).map(n=>n.id);
    check(children.length===2,i.id);
    maps.set(i.id,children);
  }
  for(const g of groups)maps.set(g.id,g.reading_ids.flatMap(i=>maps.get(i)));
  maps.set("all",roles);
  const known = id=>{check(maps.has(id),"Unknown reader "+id);return maps.get(id)};
  check(roles.length===20&&unique(roles).length===20&&reg.readings.length===10,"readers");
  check(byId.size===records.length&&records.length,"duplicate passage");
  check(unique(locations).length===locations.length,"duplicate location");
  const sourceURL=p=>p.source_url||"https://quranpedia.app/books/b57/"+p.section+".html";
  const rows=[],mentions=[],refs=[],targets={},index=Object.fromEntries(locations.map(x=>[x,[]]));
  const key=w=>w.split(":").reduce((s,n)=>s*1000+Number(n),0);
  for (const p of records) {
    check(!p.source_url || /^https:\/\/shamela\.ws\/book\/57\/\d+$/.test(p.source_url),p.id+" source");
    check(p.page>0&&p.locator&&p.topic&&/^s\d+$/.test(p.section),p.id);
    check(p.words.every((w,i)=>index[w]&&(!i||key(w)>key(p.words[i-1]))),p.id+" anchor");
    check(p.words.length||["surah_boundary","global","unresolved"].includes(p.kind),p.id+" kind");
    if (p.ref) {
      const seen=new Set([p.id]);
      for(let next=p.ref;next;next=byId.get(next).ref) {
        check(byId.has(next)&&!seen.has(next),"cycle/orphan "+next);seen.add(next);
      }
      refs.push([p.id,p.ref]);
    }
    for (const w of p.words)index[w].push(p.id);
    const pos = new Set(p.variants.flatMap(v=>v.mentions).filter(m=>m[1]!=="rest").flatMap(m=>known(m[1])));
    const remaining = roles.filter(id=>!pos.has(id));
    const local = new Map();
    for(const [j,v] of p.variants.entries()) {
      check(v.ops.length&&v.fr&&v.ar&&v.mentions.length&&["wasl","waqf","both","ibtida","transition"].includes(v.context),p.id);
      const vid=p.id+".v"+(j+1);
      const ids=[];
      for(const [raw,id] of v.mentions) {
        const members=id==="rest"?remaining:known(id);
        check(raw&&members.length&&(id!=="rest"||pos.size>0),p.id+" complement");
        const corrected=Object.prototype.hasOwnProperty.call(v.facets||{},"correction");
        const erratum=v.facets?.correction;
        if(corrected)check(erratum&&Number.isInteger(erratum.item)&&erratum.item>0
          &&erratum.parallel_url==="https://quranpedia.app/books/b57/s35.html"
          &&erratum.authorial===false&&erratum.main_page===p.page
          &&v.ops.includes(erratum.corrected)&&!v.ops.includes(erratum.reported)
          &&!v.facets.derived&&!v.facets.evidence_kind,"invalid editorial correction");
        const kind=corrected?"editorial_correction":v.facets?.evidence_kind==="explicit_named"&&p.ref_kind==="comparison"?"explicit_named":v.facets?.derived?"general_rule_application":p.ref?"resolved_cross_reference":p.derivation||
          (id==="rest"?"contextual_complement":id==="all"||groups.some(g=>g.id===id)?"collective":"explicit_named");
        const mk=JSON.stringify([raw,id,kind]);
        if(!local.has(mk)){
          const m={id:p.id+".m"+(local.size+1),passage_id:p.id,raw,role:id,kind,members,offset:null};
          local.set(mk,m);mentions.push(m);
        }
        for(const reader of members) {
          check(!ids.includes(reader),"duplicate attribution "+vid);ids.push(reader);
          rows.push({passage_id:p.id,variant_id:vid,reader,mention_id:local.get(mk).id,kind});
        }
      }
      const target=v.facets?.waqf_target;
      if(target){check(index[target],"unknown constraint target");(targets[target]??=new Set()).add(p.id)}
    }
  }
  // A named reminder can lack a local operation. Keep its scope outside the links to variants.
  const generalMentions=[];
  for(const p of records)for(const role of p.mentioned_roles||p.named_scope||[]) {
    const members=known(role);
    generalMentions.push({passage_id:p.id,words:p.words,role,members,topic:p.topic,category:p.category,
      notice_context:p.notice_context||null,page:p.page,locator:p.locator,source_url:sourceURL(p),note:p.note||null,issue:p.issue||null});
  }
  const projections=Object.fromEntries(Object.entries(targets).map(([k,v])=>[k,[...v]]));
  const symbolById=Object.fromEntries(symbols.map(x=>[x.role_id,{scheme:x.scheme,symbol:x.symbol}]));
  function query({word,reader,category,passage,boundary,context,mode="all",all=[],any=[],not=[],facets={},source,book,edition}={}) {
    if(reader)known(reader);
    check(["all","mentions","references"].includes(mode),"mode");
    const result=[];
    for (const row of rows) {
      const p=byId.get(row.passage_id),v=p.variants[Number(row.variant_id.split(".v").pop())-1];
      if(book&&book!=="budur-al-qadi"||edition&&edition!=="budur-1981")continue;
      if(word&&!p.words.includes(word)||reader&&!known(reader).includes(row.reader)||passage&&p.id!==passage)continue;
      if(boundary&&String(p.boundary)!==String(boundary))continue;
      if(category&&category!==p.category&&!p.category.startsWith(category+"."))continue;
      if(context&&context!==v.context&&!(v.context==="both"&&["wasl","waqf"].includes(context)))continue;
      if(context==="waqf"&&word&&v.facets?.requires_join&&word!==v.facets.waqf_target)continue;
      if(mode==="mentions"&&["resolved_cross_reference","editorial_correction"].includes(row.kind)||mode!=="all"&&row.kind==="general_rule_application")continue;
      if(source&&row.kind!==source)continue;
      if(!all.every(x=>v.ops.includes(x))||any.length&&!any.some(x=>v.ops.includes(x))||not.some(x=>v.ops.includes(x)))continue;
      if(!Object.entries(facets).every(([k,x])=>v.facets?.[k]===x))continue;
      result.push({...row,words:p.words,topic:p.topic,category:p.category,context:v.context,
        ops:v.ops,facets:v.facets||{},page:p.page,ref:p.ref||null,ar:v.ar,fr:v.fr,display:symbolById[row.reader],
        note:p.note||null,issue:p.issue||null,locator:p.locator,source_url:sourceURL(p)});
    }
    // Structural notes and classifications without a reader never create attributions.
    const unassigned=reader||source||all.length||any.length||not.length||Object.keys(facets).length||
      (book&&book!=="budur-al-qadi")||(edition&&edition!=="budur-1981") ? [] :
      records.filter(p=>!p.variants.length && (!word||p.words.includes(word)) && (!passage||p.id===passage) &&
        (!category||p.category===category||p.category.startsWith(category+".")) &&
        (!boundary||String(p.boundary)===String(boundary)) && (!context||p.notice_context===context||p.notice_context==="both"&&["wasl","waqf"].includes(context)))
        .map(p=>({...p,source_url:sourceURL(p)}));
    const general=source||boundary||all.length||any.length||not.length||Object.keys(facets).length||
      (book&&book!=="budur-al-qadi")||(edition&&edition!=="budur-1981") ? [] :
      generalMentions.filter(m=>(!context||m.notice_context===context||m.notice_context==="both"&&["wasl","waqf"].includes(context))&&(!reader||known(reader).some(r=>m.members.includes(r)))&&(!word||m.words.includes(word))&&
        (!passage||m.passage_id===passage)&&(!category||m.category===category||m.category.startsWith(category+".")));
    return {general_mentions:general,unattributed_passages:unassigned,coverage_status:word?(!index[word]?"outside_pilot":index[word].length?"partial":"not_processed"):"partial",
      scientifically_validated:false,related_constraints:word?projections[word]||[]:[],
      associations:result.sort((a,b)=>key(a.words[0]||"0")-key(b.words[0]||"0"))};
  }
  // Compare complete options within each passage, never an aggregate of readers.
  function compare({word,reader,against="hafs-an-asim",context,mode="all",passage,category,...extra}) {
    check(!Object.keys(extra).length,"unsupported comparison filter");
    check(typeof word==="string" && /^[1-9][0-9]{0,2}:[1-9][0-9]{0,2}:[1-9][0-9]{0,2}$/.test(word),"word");
    check(["wasl","waqf","ibtida"].includes(context),"comparison context");
    check(["all","mentions","references"].includes(mode),"comparison mode");
    const readers=reg.narrations.map(n=>n.id);
    check(reader!==against && readers.includes(reader) && readers.includes(against),"two distinct transmissions required");
    const data=query({word,context,mode,passage,category}), groups=new Map();
    for(const row of data.associations) {
      const {passage_id,topic,words,page,category,source_url,variant_id,ops,facets,kind,ar,fr}=row;
      if(!groups.has(passage_id))
        groups.set(passage_id,{passage_id,topic,words,page,category,source_url,left:[],right:[]});
      const part=groups.get(passage_id);
      if(row.reader===reader)part.left.push({variant_id,ops,facets,kind,ar,fr});
      if(row.reader===against)part.right.push({variant_id,ops,facets,kind,ar,fr});
    }
    const items=[...groups.keys()].sort().map(k=>groups.get(k));
    for(const item of items) {
      const [a,b]=[item.left,item.right].map(options=>new Set(options.map(r=>JSON.stringify(r.ops))));
      const shared=[...a].filter(v=>b.has(v)).length;
      item.comparison=!a.size||!b.size?"insufficient_evidence":
        shared===a.size&&shared===b.size?"same_ops":shared?"overlapping_ops":"different_ops";
    }
    return {word,context,mode,reader,against,coverage_status:data.coverage_status,scientifically_validated:false,
      items,comparison_basis:"ordered_operations_per_passage"};
  }
  const metrics={surah_starts:parse("sources/inventory.json").surahs.length,qul_locations:locations.length,
    verses:unique(locations.map(x=>x.split(":").slice(0,2).join(":"))).length,qul_texts:0,
    annotated_locations:Object.values(index).filter(x=>x.length).length,records:records.length,
    with_variants:records.filter(p=>p.variants.length).length,variants:records.reduce((n,p)=>n+p.variants.length,0),
    evidence_mentions:mentions.length,role_attributions:rows.length,references:refs.length,
    general_mentions:generalMentions.length,source_issues:records.filter(p=>p.issue).length,human_reviews:0,complete_book:false};
  return {generalMentions,compare,combinations:()=>combinations({query}),query,records,index,refs,mentions,rows,metrics,related_constraints:projections};
}
if (typeof module!=="undefined") module.exports=pilot;
