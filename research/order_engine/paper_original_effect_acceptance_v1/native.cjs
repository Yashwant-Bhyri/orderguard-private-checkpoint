'use strict';
// Public read path only. The caller supplies public bindings independently of the queried DB.
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const {createPublicKey}=require('node:crypto'),{DatabaseSync}=require('node:sqlite');
const {readPaperExecutionOriginal}=require('tsx/cjs/api').require('../../../receiver/core/paper-execution-original.ts',__filename);
const d=path.join(__dirname,'../paper_corrective_lifecycle_v1/original-v1');
const {file,publicKey,query}=JSON.parse(fs.readFileSync(0,'utf8'));
if(!['paper.sqlite','held-cut.sqlite','legacy.sqlite'].includes(file) || !['source-public.pem','mandate-signer.pem'].includes(publicKey)) throw Error('unknown fixture');
const p=pathToFileURL(path.join(d,file));p.search='mode=ro&immutable=1';
const db=new DatabaseSync(p.href,{readOnly:true,allowExtension:false});
try{
 db.exec('PRAGMA query_only=ON;PRAGMA trusted_schema=OFF');
 const out=readPaperExecutionOriginal(db,{...query,trustedPublicKey:createPublicKey(fs.readFileSync(path.join(d,publicKey)))});
 console.log(JSON.stringify(out));
} finally {db.close()}
