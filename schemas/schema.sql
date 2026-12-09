PRAGMA foreign_keys=ON;
PRAGMA user_version=300;
CREATE TABLE persons(id TEXT PRIMARY KEY, name_ar TEXT NOT NULL, detail TEXT NOT NULL);
CREATE TABLE readings(id TEXT PRIMARY KEY, person_id TEXT NOT NULL REFERENCES persons, name_ar TEXT NOT NULL);
CREATE TABLE narrations(id TEXT PRIMARY KEY, person_id TEXT NOT NULL REFERENCES persons, reading_id TEXT NOT NULL REFERENCES readings, name_ar TEXT NOT NULL);
CREATE INDEX reader_parent ON narrations(reading_id);
CREATE TABLE transmission_paths(id TEXT PRIMARY KEY, narration_id TEXT REFERENCES narrations, detail TEXT NOT NULL);
CREATE TABLE reader_groups(id TEXT PRIMARY KEY,name_ar TEXT NOT NULL,locator TEXT NOT NULL);
CREATE TABLE group_members(group_id TEXT REFERENCES reader_groups, reading_id TEXT REFERENCES readings,PRIMARY KEY(group_id,reading_id));
CREATE TABLE reader_symbols(scheme TEXT,role_id TEXT,symbol TEXT,PRIMARY KEY(scheme,role_id),UNIQUE(scheme,symbol));
CREATE TABLE books(id TEXT PRIMARY KEY, title_ar TEXT,author_ar TEXT);
CREATE TABLE book_editions(id TEXT PRIMARY KEY,book_id TEXT REFERENCES books,metadata TEXT NOT NULL);
CREATE TABLE book_conventions(id TEXT PRIMARY KEY,edition_id TEXT REFERENCES book_editions,detail TEXT NOT NULL);
CREATE TABLE quran_words(location TEXT PRIMARY KEY, surah INTEGER NOT NULL, ayah INTEGER NOT NULL, position INTEGER NOT NULL,
 original TEXT,kind TEXT NOT NULL,search_key TEXT,UNIQUE(surah,ayah,position));
CREATE INDEX word_search ON quran_words(search_key);
CREATE TABLE book_passages(id TEXT PRIMARY KEY,edition_id TEXT NOT NULL REFERENCES book_editions,section TEXT NOT NULL,
 page INTEGER NOT NULL CHECK(page>0),topic TEXT,locator TEXT NOT NULL,source_url TEXT NOT NULL,local_text TEXT, raw_record TEXT NOT NULL);
CREATE TABLE categories(id TEXT PRIMARY KEY,parent TEXT REFERENCES categories);
CREATE TABLE assertions(id TEXT PRIMARY KEY,passage_id TEXT NOT NULL REFERENCES book_passages,category TEXT NOT NULL REFERENCES categories,
 scope TEXT NOT NULL,status TEXT NOT NULL);
CREATE INDEX category_lookup ON assertions(category);
CREATE TABLE quran_anchors(id TEXT PRIMARY KEY REFERENCES assertions,kind TEXT NOT NULL,boundary TEXT);
CREATE TABLE anchor_members(anchor_id TEXT REFERENCES quran_anchors,rank INTEGER,location TEXT NOT NULL REFERENCES quran_words,
 PRIMARY KEY(anchor_id,rank), UNIQUE(anchor_id,location));
CREATE INDEX by_location ON anchor_members(location);
CREATE TABLE passage_references(origin TEXT REFERENCES book_passages,target TEXT REFERENCES book_passages,CHECK(origin<>target),PRIMARY KEY(origin,target));
CREATE TABLE mentions(id TEXT PRIMARY KEY,passage_id TEXT REFERENCES book_passages,raw TEXT NOT NULL,role_id TEXT NOT NULL,kind TEXT NOT NULL,source_offset INTEGER);
CREATE TABLE mention_resolutions(mention_id TEXT REFERENCES mentions,narration_id TEXT REFERENCES narrations,PRIMARY KEY(mention_id,narration_id));
CREATE TABLE reading_variants(id TEXT PRIMARY KEY,assertion_id TEXT NOT NULL REFERENCES assertions,ar TEXT NOT NULL,fr TEXT NOT NULL,
 context TEXT NOT NULL CHECK(context IN ('wasl','waqf','both','ibtida','transition')),facets TEXT NOT NULL);
CREATE TABLE variant_operations(variant_id TEXT REFERENCES reading_variants,rank INTEGER,op TEXT NOT NULL,PRIMARY KEY(variant_id,rank));
CREATE INDEX by_op ON variant_operations(op);
CREATE TABLE variant_attributions(variant_id TEXT NOT NULL REFERENCES reading_variants,reader TEXT NOT NULL REFERENCES narrations,
 mention_id TEXT NOT NULL,PRIMARY KEY(variant_id,reader),FOREIGN KEY(mention_id,reader) REFERENCES mention_resolutions);
CREATE INDEX by_reader ON variant_attributions(reader);
CREATE TABLE reading_constraints(variant_id TEXT REFERENCES reading_variants,target TEXT REFERENCES quran_words,details TEXT NOT NULL,PRIMARY KEY(variant_id,target));
CREATE TABLE coverage(location TEXT PRIMARY KEY REFERENCES quran_words,coverage_status TEXT NOT NULL,mention_status TEXT NOT NULL,application_status TEXT NOT NULL);
CREATE TABLE annotations(id TEXT PRIMARY KEY,passage_id TEXT REFERENCES book_passages,variant_id TEXT REFERENCES reading_variants,metadata TEXT NOT NULL);
CREATE TABLE issues(id TEXT PRIMARY KEY,detail TEXT NOT NULL);
CREATE TABLE validation_history(id TEXT PRIMARY KEY,variant_id TEXT REFERENCES reading_variants,detail TEXT NOT NULL);
CREATE TABLE import_runs(id TEXT PRIMARY KEY,detail TEXT NOT NULL);
CREATE VIEW associations AS
 SELECT p.id passage_id,p.topic,p.page,p.locator,p.source_url,a.category,a.scope,a.status,v.id variant_id,v.ar,v.fr,v.context,v.facets,
 t.reader,n.reading_id,m.id mention_id,m.kind,m.raw
 FROM variant_attributions t JOIN reading_variants v ON t.variant_id=v.id JOIN assertions a ON v.assertion_id=a.id
 JOIN book_passages p ON p.id=a.passage_id JOIN narrations n ON n.id=t.reader JOIN mentions m ON t.mention_id=m.id;
CREATE VIEW word_associations AS SELECT w.location,x.* FROM associations x JOIN anchor_members w ON w.anchor_id=x.passage_id;
CREATE TABLE general_mentions(passage_id TEXT REFERENCES book_passages,role_id TEXT,detail TEXT NOT NULL,PRIMARY KEY(passage_id,role_id));
CREATE TABLE local_combinations(id TEXT PRIMARY KEY,scope TEXT NOT NULL,reader TEXT REFERENCES narrations,pages TEXT NOT NULL);
CREATE TABLE combination_members(combination_id TEXT REFERENCES local_combinations,rank INTEGER,variant_id TEXT REFERENCES reading_variants,PRIMARY KEY(combination_id,rank));
