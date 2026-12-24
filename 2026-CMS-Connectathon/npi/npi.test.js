'use strict';
// node --test npi/npi.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const zlib = require('zlib');
const { checkDigit, isValid, make, next } = require('./npi');
const { checkRegistry, checkFile, unzip } = require('./validate');
const { look } = require('./check-registry');

const entry = (key, npi, entityType, resources, more = {}) => ({ key, npi, entityType, name: key, role: 'x', taxonomy: {}, address: null, useCases: [], parentOrganization: null, resources, ...more });
const registry = () => ({ exceptions: [], providers: [entry('ann', '2100000019', 1, ['Practitioner/ann']), entry('bob', '2100000027', 1, ['Practitioner/bob']), entry('clinic', '2900000011', 2, ['Organization/clinic'])] });
const resource = (resourceType, id, value) => JSON.stringify({ resourceType, id, identifier: value === undefined ? [] : [{ system: 'http://hl7.org/fhir/sid/us-npi', value }] });
const one = (problems, text) => { assert.equal(problems.length, 1, problems.join('\n')); assert.match(problems[0], text); };

test('the known-good values', () => {
  assert.equal(checkDigit('123456789'), '3');
  assert.deepEqual([1, 2, 3, 4].map((n) => make(1, n)), ['2100000019', '2100000027', '2100000035', '2100000043']);
  assert.deepEqual([1, 2, 3, 4].map((n) => make(2, n)), ['2900000011', '2900000029', '2900000037', '2900000045']);
  assert.equal(isValid('1234567890'), false);
  assert.equal(isValid('1234567893'), true);
});

test('an NPI is a string of exactly 10 digits', () => {
  for (const bad of [2100000019, '210000001', '21000000190', ' 2100000019', '21OOOOOO19', '', null]) assert.equal(isValid(bad), false, String(bad));
  assert.throws(() => checkDigit('12345678'));
  assert.throws(() => make(3, 1));
  assert.throws(() => make(1, 10000000));
});

test('the next NPI follows the highest in use, for each type', () => {
  assert.equal(next(1, registry().providers), make(1, 3));
  assert.equal(next(2, registry().providers), make(2, 2));
  assert.equal(next(1, []), '2100000019');
});

test('a mistake in the registry is found', () => {
  assert.deepEqual(checkRegistry(registry()), []);
  let r = registry(); r.providers[1].npi = '2100000019'; one(checkRegistry(r), /on both ann and bob/);
  r = registry(); r.providers[1].npi = '2100000028'; one(checkRegistry(r), /check digit/);
  r = registry(); r.providers[1].npi = '2900000029'; one(checkRegistry(r), /does not match entity type 1/);
  r = registry(); r.providers[1].resources = ['Practitioner/ann']; one(checkRegistry(r), /on both ann and bob/);
  r = registry(); r.providers[0].parentOrganization = 'bob'; one(checkRegistry(r), /not an organization/);
  r = registry(); r.providers[0].parentOrganization = 'nobody'; one(checkRegistry(r), /no nobody/);
});

test('a mistake in a FHIR file is found', () => {
  const check = (text) => checkFile('a.json', text, registry());
  assert.deepEqual(check(resource('Practitioner', 'ann', '2100000019')), []);
  one(check(resource('Practitioner', 'ann', '2100000018')), /check digit/);
  one(check(resource('Practitioner', 'ann', 2100000019)), /is a string/);
  one(check(resource('Practitioner', 'new', '2100000035')), /not in the registry/);
  one(check(resource('Practitioner', 'ann', '2900000011')), /a Type 2 NPI/);
  one(check(resource('Organization', 'clinic', '2100000019')), /a Type 1 NPI/);
  one(check(resource('Practitioner', 'bob', '2100000019')), /gives to ann/);
  one(check(resource('Practitioner', 'ann')), /has no NPI/);
  one(check('{'), /not valid JSON/);
  const inBundle = JSON.stringify({ resourceType: 'Bundle', id: 'b', entry: [{ resource: JSON.parse(resource('Practitioner', 'bob', '2100000019')) }] });
  one(check(inBundle), /Practitioner\/bob/);
  const reference = JSON.stringify({ resourceType: 'Claim', id: 'c', provider: { identifier: { system: 'http://hl7.org/fhir/sid/us-npi', value: '2900000029' } } });
  one(check(reference), /not in the registry/);
});

test('a mistake outside FHIR is found', () => {
  const check = (text) => checkFile('a.txt', text, registry());
  assert.deepEqual(check('| **NPI** | 2100000019 |'), []);
  one(check('| **NPI** | 2900000011 | distinct from the Organization NPI |'), /in a row for a person/);
  one(check('| **Organization NPI** | 2100000019 |'), /in a row for an organization/);
  one(check('| **NPI** | 1234567890 |'), /a.txt:1: 1234567890 has a bad/);
  one(check('ORC|NW|1||||||||||1234567890^Voss^Helen^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI'), /check digit/);
  one(check('<id root="2.16.840.1.113883.4.6" extension="21000"/>'), /21000 has a bad/);
  one(check('NM1*82*1*A*B****XX*1234567890~'), /check digit/);
  one(check('GET Practitioner?identifier=http://hl7.org/fhir/sid/us-npi|2100000035'), /not in the registry/);
  one(check('a loose 2100000035 in a sentence'), /not in the registry/);
  assert.deepEqual(check('call 5125550100, order 9999999999'), []);
});

test('a ZIP is read, stored or deflated', () => {
  const zip = (method) => {
    const body = Buffer.from('NPI 2100000019'); const data = method ? zlib.deflateRawSync(body) : body; const name = Buffer.from('a.txt');
    const local = Buffer.alloc(30); local.writeUInt32LE(0x04034b50, 0); local.writeUInt16LE(name.length, 26);
    const central = Buffer.alloc(46); central.writeUInt32LE(0x02014b50, 0); central.writeUInt16LE(method, 10); central.writeUInt32LE(data.length, 20); central.writeUInt16LE(name.length, 28);
    const end = Buffer.alloc(22); end.writeUInt32LE(0x06054b50, 0); end.writeUInt16LE(1, 10); end.writeUInt32LE(30 + name.length + data.length, 16);
    return Buffer.concat([local, name, data, central, name, end]);
  };
  for (const method of [0, 8]) assert.deepEqual(unzip(zip(method)).map(([n, d]) => [n, d.toString()]), [['a.txt', 'NPI 2100000019']]);
  assert.throws(() => unzip(Buffer.from('no')));
});

test('a network error is "not checked", never "no match"', async () => {
  const answers = (body, ok = true) => async () => ({ ok, status: 503, json: async () => body });
  assert.equal(await look('2100000019', answers({ result_count: 0 })), 'no match');
  assert.equal(await look('2100000019', answers({ result_count: 1 })), 'match');
  assert.match(await look('2100000019', answers({}, false)), /^not checked/);
  assert.match(await look('2100000019', answers({ Errors: [] })), /^not checked/);
  assert.match(await look('2100000019', async () => { throw new Error('offline'); }), /^not checked: offline/);
});
