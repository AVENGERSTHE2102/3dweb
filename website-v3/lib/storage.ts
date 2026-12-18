import {DatabaseSync} from 'node:sqlite'
import {randomUUID,createHash} from 'node:crypto'
import {mkdirSync} from 'node:fs'
import path from 'node:path'
import type {Lead} from './schema'
const hash=(v:string)=>createHash('sha256').update(v).digest('hex')
let db:DatabaseSync|undefined
function store(){
 if(db)return db
 if(process.env.VERCEL||process.env.AWS_LAMBDA_FUNCTION_NAME|| (process.env.SITE_URL&&!process.env.LEAD_VOLUME))throw Error('Persistent volume required')
 const dir=path.resolve(process.env.LEAD_VOLUME||'.data')
 if(dir===path.resolve('public')||dir.startsWith(path.resolve('public')+path.sep))throw Error('Unsafe configuration')
 mkdirSync(dir,{recursive:true,mode:0o700})
 const d=new DatabaseSync(path.join(dir,'leads.sqlite'))
 d.exec(`PRAGMA busy_timeout=4000; PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;
 CREATE TABLE IF NOT EXISTS leads(id TEXT PRIMARY KEY,created INTEGER NOT NULL,signature TEXT NOT NULL,payload TEXT NOT NULL,delivered INTEGER DEFAULT 0);
 CREATE INDEX IF NOT EXISTS recent ON leads(signature,created);
 CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY,digest TEXT NOT NULL,created INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS limits(bucket TEXT PRIMARY KEY,count INTEGER NOT NULL,expires INTEGER NOT NULL);`)
 db=d;return d
}
export function allowed(client:string){
 const d=store(), now=Date.now(),slot=Math.floor(now/600000)
 d.prepare('DELETE FROM limits WHERE expires<?').run(now)
 const row=d.prepare('INSERT INTO limits VALUES(?,1,?) ON CONFLICT(bucket) DO UPDATE SET count=count+1 RETURNING count').get(hash(slot+client),(slot+1)*600000)
 return Number(row?.count)<=12
}
export function save(lead:Lead){
 const d=store(),now=Date.now()
 const digest=hash(JSON.stringify(lead)),sig=hash(lead.mobile.replace(/^\+/,'')+'|'+lead.interest+'|'+lead.office+'|'+lead.floor)
 d.exec('BEGIN IMMEDIATE')
 try{
  const prev=d.prepare('SELECT digest FROM requests WHERE id=?').get(lead.requestId)
  if(prev){d.exec('ROLLBACK');return prev.digest===digest}
  d.prepare('DELETE FROM requests WHERE created<?').run(now-86400000)
  if(!d.prepare('SELECT 1 FROM leads WHERE signature=? AND created>?').get(sig,now-900000)){
   d.prepare('INSERT INTO leads(id,created,signature,payload) VALUES(?,?,?,?)').run(randomUUID(),now,sig,JSON.stringify(lead))
  }
  d.prepare('INSERT INTO requests VALUES(?,?,?)').run(lead.requestId,digest,now)
  d.exec('COMMIT');return true
 }catch{d.exec('ROLLBACK');throw Error('Unavailable')}
}