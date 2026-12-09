// For the finished stdio invocation only; never opens a network connection.
import assert from "node:assert/strict";
import {variants,transport} from "./fixtures.mjs";
const v=variants[process.env.ONLY_FIXTURE];assert(v);
const calls=[];globalThis.fetch=transport(v,calls);
process.on("exit",()=>{process.stderr.write(JSON.stringify({interceptedGets:calls.length})+"\n")});
