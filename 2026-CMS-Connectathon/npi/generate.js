#!/usr/bin/env node
'use strict';
// node npi/generate.js individual|organization   prints the next unused test NPI
const { next, load } = require('./npi');
const type = { individual: 1, organization: 2 }[process.argv[2]];
if (!type) { console.error('Usage: node generate.js individual|organization'); process.exit(2); }
console.log(next(type, load().providers));
console.error('Add it to registry.json before you use it: until then it stays "the next one".');
