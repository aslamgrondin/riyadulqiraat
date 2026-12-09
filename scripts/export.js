/* Snapshot exports. Compiles the same set of curated records as pilot.js. */
function snapshot(files,pilot) {
  const d=pilot(files),j=JSON.stringify,parse=path=>JSON.parse(files[path]);
  const reg=parse("registry/readers.json"),g=parse("registry/reader_groups.json").groups,
      b=parse("sources/budur.json"),out={},t={};
  function insert(name,...row){(t[name]??=[]).push(row)}
  for(const p of reg.persons)insert("persons",p.id,p.name_ar,j(p));
  for(const i of reg.readings)insert("readings",i.id,i.person_id,i.name_ar);
  for(const n of reg.narrations)insert("narrations",n.id,n.person_id,n.reading_id,n.name_ar);
  for(const p of reg.transmission_paths)insert("transmission_paths",p.id,p.narration_id,j(p));
  for(const x of g)insert("reader_groups",x.id,x.name_ar,x.locator);
  for(const x of g)for(const id of x.reading_ids)insert("group_members",x.id,id);
  for(const x of parse("registry/reader_symbols.json").symbols)insert("reader_symbols",x.scheme,x.role_id,x.symbol);
  insert("books",b.book_id,b.title_ar,b.author_ar);
  insert("book_editions",b.edition_id,b.book_id,j(b));
  for(const c of parse("registry/book_conventions/budur-al-qadi.json").conventions)insert("book_conventions",c.id,b.edition_id,j(c));
  for(const [w,arr] of Object.entries(d.index))insert("quran_words",w,...w.split(":").map(Number),null,"word",null);
  const cats=parse("registry/ontology.json").categories;
  for(const c of cats)insert("categories",c.id,c.parent);
  for(const p of d.records) {
    insert("book_passages",p.id,b.edition_id,p.section,p.page,p.topic,p.locator,p.source_url||"https://quranpedia.app/books/b57/"+p.section+".html",null,j(p));
    insert("assertions",p.id,p.id,p.category,"shatibiyya-durra",p.issue?"unresolved":"extracted");
    insert("quran_anchors",p.id,p.kind,p.boundary?j(p.boundary):null);
    p.words.forEach((w,i)=>insert("anchor_members",p.id,i,w));
    if(p.issue)insert("issues",p.id,p.issue);
    p.variants.forEach((v,i)=>{
      const vid=p.id+".v"+(i+1);
      insert("reading_variants",vid,p.id,v.ar,v.fr,v.context,j(v.facets||{}));
      v.ops.forEach((op,k)=>insert("variant_operations",vid,k,op));
      if(v.facets?.waqf_target)insert("reading_constraints",vid,v.facets.waqf_target,j(v.facets));
    });
  }
  for(const [x,y] of d.refs)insert("passage_references",x,y);
  for(const m of d.mentions){
    insert("mentions",m.id,m.passage_id,m.raw,m.role,m.kind,null);
    for(const id of m.members)insert("mention_resolutions",m.id,id);
  }
  for(const r of d.rows)insert("variant_attributions",r.variant_id,r.reader,r.mention_id);
  for(const m of d.generalMentions)insert("general_mentions",m.passage_id,m.role,j(m));
  for (const [i,c] of d.combinations().entries()){
    const id="combo-"+(i+1);
    insert("local_combinations",id,c.scope,c.reader,j(c.pages));
    c.variants.forEach((v,k)=>insert("combination_members",id,k,v));
  }
  for(const [w,a] of Object.entries(d.index))insert("coverage",w,a.length?"partial":"not_processed",a.length?"indexed":"unknown","not_exhaustive");
  for(const line of files["state/issues.jsonl"].trim().split("\n")){
    const issue=JSON.parse(line);
    if(!d.records.some(p=>p.id===issue.id))insert("issues",issue.id,issue.detail);
  }
  const quote=x=>x===null?"NULL":typeof x==="number"?String(x):"'"+x.replaceAll("'","''")+"'";
  let sql=files["schemas/schema.sql"]+"\nBEGIN TRANSACTION;\n";
  for(const [table,rows] of Object.entries(t))for(const row of rows)
    sql+="INSERT INTO "+table+" VALUES ("+row.map(quote).join(",")+");\n";
  out["pilot.sql"]=sql+"COMMIT;\nPRAGMA foreign_key_check;\nPRAGMA integrity_check;\n";
  const safe=x=>{let s=String(x??"");return '"'+(/^\s*[=+@-]/.test(s)?"'":"")+s.replaceAll('"','""')+'"'};
  const csv=rows=>rows.map(r=>r.map(safe).join(",")).join("\r\n")+"\r\n";
  for(const [name,fields] of Object.entries({variant_attributions:["variant_id","reader","mention_id"],anchor_members:["anchor_id","rank","location"],mentions:["id","passage_id","raw","role_id","kind","source_offset"],reading_variants:["id","assertion_id","ar","fr","context","facets"],passage_references:["origin","target"],general_mentions:["passage_id","role_id","detail"],local_combinations:["id","scope","reader","pages"],combination_members:["combination_id","rank","variant_id"]}))
    out["csv/"+name+".csv"]=csv([fields,...t[name]]);
  out["review.csv"]=csv([["passage_id","locations","variant_id","reader","fr","page","proof","issue","proposal","decision"],
    ...d.query().associations.map(x=>[x.passage_id,x.words.join(" "),x.variant_id,x.reader,x.fr,x.page,x.source_url,x.issue,"",""])]);
  out["word_locations.json"]=j(d.index);
  out["related_constraints.json"]=j(d.related_constraints);
  out["passages.json"]=j(Object.fromEntries(d.records.map(p=>[p.id,p])));
  out["passages.jsonl"]=d.records.map(p=>j(p)).join("\n")+"\n";
  out["readers.json"]=j(reg);
  out["attributions.json"]=j(d.rows);
  out["mentions.json"]=j(d.mentions);
  for(const field of ["category","reader"]){
    const idx={};for(const r of d.query().associations)(idx[r[field]]??=new Set()).add(r.variant_id);
    out[field+"_index.json"]=j(Object.fromEntries(Object.entries(idx).map(([k,v])=>[k,[...v]])));
  }
  for(const s of new Set(Object.keys(d.index).map(w=>w.split(":")[0]))){
    const words=Object.fromEntries(Object.entries(d.index).filter(([w])=>w.startsWith(s+":")));
    const ids=new Set(Object.values(words).flat());
    out["surahs/"+s.padStart(3,"0")+".json"]=j({coverage:"partial",word_locations:words,passages:Object.fromEntries(d.records.filter(p=>ids.has(p.id)).map(p=>[p.id,p]))});
  }
  out["boundaries.json"]=j(d.records.filter(p=>p.kind==="surah_boundary"));
  out["general_mentions.json"]=j(d.generalMentions);
  out["combinations.json"]=j(d.combinations());
  return out;
}
if(typeof module!=="undefined") module.exports=snapshot;
