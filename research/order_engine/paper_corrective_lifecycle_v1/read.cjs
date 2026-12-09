'use strict';
const fs=require('node:fs'),path=require('node:path'),{createPublicKey}=require('node:crypto'),{pathToFileURL}=require('node:url'),{DatabaseSync}=require('node:sqlite'),{require:load}=require('tsx/cjs/api');
const {readPaperExecutionOriginal}=load('../../../receiver/core/paper-execution-original.ts',__filename);
const d=path.resolve(process.argv[2]),name=process.argv[3]||'original';if(!['original','approved','held'].includes(name))throw Error('unknown enrolled fixture query');
const q=JSON.parse(fs.readFileSync(path.join(d,'read-'+name+'.json')));
const u=pathToFileURL(path.join(d,name==='held'?'held-cut.sqlite':'paper.sqlite'));u.search='mode=ro&immutable=1';
const db=new DatabaseSync(u.href,{readOnly:true,allowExtension:false});
try{const r=readPaperExecutionOriginal(db,{...q,trustedPublicKey:createPublicKey(fs.readFileSync(path.join(d,'source-public.pem')))});console.log(JSON.stringify(r,null,2));if(r.status==='unavailable')process.exitCode=2}finally{db.close()}
