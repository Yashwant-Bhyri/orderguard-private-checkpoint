import { readFileSync } from 'node:fs';
import { select } from '../scoped_recipient/gate.mjs';
const {cells,ticket,issued} = JSON.parse(readFileSync(0,'utf8'));
const selected=select(cells,ticket,issued);
process.stdout.write(JSON.stringify(selected === null ? null : selected.toString('utf8')));
