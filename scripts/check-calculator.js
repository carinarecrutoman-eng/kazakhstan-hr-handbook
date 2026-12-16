const assert = require('node:assert/strict');
const {budgetTotal} = require('../assets/calculator.js');
assert.equal(budgetTotal(10, 12.34), 123.4);
assert.equal(budgetTotal(3, 0.1), 0.3);
for (const [q,r] of [[-1,5],[0,5],[1.5,5],[1,-5],[1,0],[NaN,1],[1,Infinity],[1000001,1],[1000000,1000000000]]) assert.equal(budgetTotal(q,r), null);
console.log('PASS: calculator decimals, invalid inputs and safe numeric bounds');
