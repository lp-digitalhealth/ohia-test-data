'use strict';
// The NPI rules, in one place. Node only, no dependencies.
const fs = require('fs');
const path = require('path');

const REGISTRY = path.join(__dirname, 'registry.json');
const NPI_SYSTEM = 'http://hl7.org/fhir/sid/us-npi';
const PREFIX = { 1: '21', 2: '29' }; // our convention, not a CMS rule

/** The Luhn check digit of 9 digits, with 80840 in front. */
function checkDigit(payload) {
  if (typeof payload !== 'string' || !/^\d{9}$/.test(payload)) throw new Error(`an NPI payload is a string of 9 digits, not ${payload}`);
  let total = 0;
  [...`80840${payload}`].reverse().forEach((c, i) => {
    let d = Number(c);
    if (i % 2 === 0) { d *= 2; if (d > 9) d -= 9; }
    total += d;
  });
  return String((10 - (total % 10)) % 10);
}

/** A string of 10 digits whose last digit is the check digit. */
const isValid = (npi) => typeof npi === 'string' && /^\d{10}$/.test(npi) && checkDigit(npi.slice(0, 9)) === npi[9];

/** 1 or 2 by our numbering convention, or null. */
const typeOf = (npi) => (npi.startsWith(PREFIX[1]) ? 1 : npi.startsWith(PREFIX[2]) ? 2 : null);

/** The test NPI with this sequence number. */
function make(entityType, sequence) {
  if (!PREFIX[entityType]) throw new Error('the entity type is 1 (individual) or 2 (organization)');
  if (!Number.isInteger(sequence) || sequence < 1 || sequence > 9999999) throw new Error('the sequence is a whole number from 1 to 9999999');
  const payload = PREFIX[entityType] + String(sequence).padStart(7, '0');
  return payload + checkDigit(payload);
}

/** The next one after the highest in use, so that a removed number is not given to someone else by mistake. */
function next(entityType, providers) {
  const used = providers.map((p) => p.npi).filter((n) => typeof n === 'string' && typeOf(n) === Number(entityType)).map((n) => Number(n.slice(2, 9)));
  return make(Number(entityType), Math.max(0, ...used) + 1);
}

const load = (file = REGISTRY) => JSON.parse(fs.readFileSync(file, 'utf8'));

module.exports = { REGISTRY, NPI_SYSTEM, PREFIX, checkDigit, isValid, typeOf, make, next, load };
