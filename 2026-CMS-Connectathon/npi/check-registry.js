#!/usr/bin/env node
'use strict';
// node npi/check-registry.js   run by hand only. Asks the public NPI Registry about each of our test NPIs.
// Only the number is sent. "No match" is the wanted answer; anything that is not an answer is "not checked".
const { load } = require('./npi');

/** 'match', 'no match', or 'not checked: why'. */
async function look(npi, ask = fetch) {
  try {
    const answer = await ask(`https://npiregistry.cms.hhs.gov/api/?version=2.1&number=${npi}`, { signal: AbortSignal.timeout(20000) });
    if (!answer.ok) return `not checked: HTTP ${answer.status}`;
    const count = (await answer.json()).result_count;
    if (!Number.isInteger(count)) return 'not checked: the answer has no result count';
    return count === 0 ? 'no match' : 'match';
  } catch (e) {
    return `not checked: ${e.cause?.code || e.message}`;
  }
}

async function main() {
  const total = { match: 0, 'no match': 0, 'not checked': 0 };
  for (const p of load().providers) {
    const result = await look(p.npi);
    total[result.split(':')[0]] += 1;
    if (result !== 'no match') console.log(`${p.npi} ${p.key}: ${result === 'match' ? 'MATCH: this number belongs to a real provider' : result}`);
  }
  console.log(`${total['no match']} no match, ${total.match} match, ${total['not checked']} not checked.`);
  process.exitCode = total.match || total['not checked'] ? 1 : 0;
}

module.exports = { look };
if (require.main === module) main();
