'use strict';
// Local test files only; no bridge/server test and no HTTP. Point NODE_PATH at installed tsx.
const {require:load}=require('tsx/cjs/api');
for(const t of ['core','ledger','portfolio-limits'])load('../../../receiver/test/'+t+'.test.ts',__filename);
