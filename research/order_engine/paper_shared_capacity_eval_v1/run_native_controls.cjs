// Load the checkout's existing tests unchanged using the already-installed sibling tsx packages.
// Invoke only with the documented --test-name-pattern in a network-denied sandbox.
const {require: load} = require('tsx/cjs/api');
load('../../../receiver/test/ledger.test.ts', __filename);
