import { DatabaseSync } from 'node:sqlite';
import {writeSync} from 'node:fs';
import {ReceiverCore} from '../../../../receiver/core/receiver-core.ts';
if (!process.permission || process.permission.has('net')) throw Error('disabled network required');
const [mode,path]=process.argv.slice(2);
const mandate={symbols:['AAPL'],sides:['buy'],maxOrderNotionalUsd:500,maxDailyNotionalUsd:500,priceBandPct:0,expiresAt:'2050-01-01T00:00:00.000Z',referencePrices:{AAPL:25}};
const core=new ReceiverCore({mandateId:'offline-audit',mandate,ledgerPath:path,now:()=>Date.parse('2026-12-01T12:00:00.000Z')});
const prop={clientOrderId:'test-fill',symbol:'AAPL',side:'buy',quantity:10,limitPrice:25};
if (mode==='pre'||mode==='post') {
  const orig=DatabaseSync.prototype.exec;
  DatabaseSync.prototype.exec=function(sql) {
    if (sql!=='COMMIT') return orig.call(this,sql);
    if(mode==='post') orig.call(this,sql);
    const rows=this.prepare('SELECT client_order_id, quantity, notional_cents, status FROM orders ORDER BY seq').all();
    const ev=this.prepare('SELECT type FROM events ORDER BY seq').all();
    writeSync(1,JSON.stringify({mode,pid:process.pid,inTx:this.isTransaction,rows,ev})+'\n');
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0);
    throw Error('unblocked unexpectedly');
  };
  await core.propose(prop); throw Error('COMMIT not reached');
}
const d=mode==='retry'||mode==='changed'?await core.propose({...prop,quantity:mode==='retry'?10:11}):null;
const out={d,hashVerified:core.verifyLedger().ok,used:core.snapshot().usedNotionalUsd,n:core.orders().length,ev:core.events().length};
core.close();process.stdout.write(JSON.stringify(out)+'\n');
