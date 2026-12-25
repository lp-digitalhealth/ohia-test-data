'use strict';
// node --test npi/npi.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const zlib = require('zlib');
const { checkDigit, isValid, make, next } = require('./npi');
const { checkRegistry, checkFile, unzip } = require('./validate');
const { look } = require('./check-registry');

const entry = (key, npi, entityType, resources, more = {}) => ({ key, npi, entityType, name: key, role: 'x', taxonomy: {}, address: null, useCases: [], parentOrganization: null, resources, ...more });
const registry = () => ({ exceptions: [], withoutNpi: [], providers: [entry('ann', '2100000019', 1, ['Practitioner/ann']), entry('bob', '2100000027', 1, ['Practitioner/bob']), entry('clinic', '2900000011', 2, ['Organization/clinic'])] });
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

// A registry with real-looking names, for the checks that compare who is who.
const people = () => ({ exceptions: [], withoutNpi: [{ resource: 'Organization/payer', reason: 'payer' }], providers: [
  entry('ann', '2100000019', 1, ['Practitioner/ann'], { name: 'Ann Lee, DDS', taxonomy: { code: '1223G0001X' } }),
  entry('bob', '2100000027', 1, ['Practitioner/bob'], { name: 'Bob Ray, MD', taxonomy: { code: null } }),
  entry('clinic', '2900000011', 2, ['Organization/clinic'], { name: 'Clinic' }), entry('other', '2900000029', 2, ['Organization/other'], { name: 'Other' })] });
const NPI = 'http://hl7.org/fhir/sid/us-npi';

test('a registered NPI on somebody else is found, in every format', () => {
  const file = (name, text) => checkFile(name, text, people());
  const xcn = (npi, family, given) => `ORC|NW|1||||||||||${npi}^${family}^${given}^^^Dr.^^^&2.16.840.1.113883.4.6&ISO^L^^^NPI`;
  assert.deepEqual(file('a.hl7', xcn('2100000019', 'Lee', 'Ann')), []);
  one(file('a.hl7', xcn('2100000027', 'Lee', 'Ann')), /belongs to Bob Ray, not to Ann Lee/);
  one(file('a.hl7', xcn('2900000011', 'Lee', 'Ann')), /Type 2 NPI, used for a person/);

  const person = (id, family = 'Lee') => `<assignedAuthor>${id}<assignedPerson><name><given>Ann</given><family>${family}</family></name></assignedPerson></assignedAuthor>`;
  const cda = (npi) => `<id root="2.16.840.1.113883.4.6" extension="${npi}"/>`;
  assert.deepEqual(file('a.xml', person(cda('2100000019'))), []);
  one(file('a.xml', person(cda('2100000027'))), /belongs to Bob Ray/);
  one(file('a.xml', person("<id extension='1234567893' root='2.16.840.1.113883.4.6'/>")), /not in the registry/);
  const org = (npi, name) => `<representedCustodianOrganization>${cda(npi)}<name>${name}</name></representedCustodianOrganization>`;
  assert.deepEqual(file('a.xml', org('2900000011', 'Clinic')), []);
  one(file('a.xml', org('2900000029', 'Clinic')), /belongs to Other, not to Clinic/);
  one(file('a.xml', org('2100000019', 'Clinic')), /Type 1 NPI, used for an organization/);

  const record = (npi) => JSON.stringify([{ family: 'Lee', given: 'Ann', npi }]);
  assert.deepEqual(file('clinician.json', record('2100000019')), []);
  one(file('clinician.json', record('2100000027')), /belongs to Bob Ray/);
  one(file('clinician.json', JSON.stringify([{ family_name: 'Lee', given_name: 'Ann', npi: '2100000027' }])), /belongs to Bob Ray/);
  one(file('clinician.json', record(2100000019)), /is a string/);
  one(file('clinician.json', record('210000001')), /bad format/);
});

test('names, missing numbers and taxonomy in FHIR', () => {
  const file = (o) => checkFile('a.json', JSON.stringify(o), people());
  const ann = (more) => ({ resourceType: 'Practitioner', id: 'ann', identifier: [{ system: NPI, value: '2100000019' }], name: [{ family: 'Lee', given: ['Ann'] }], ...more });
  const nucc = (code) => ({ coding: [{ system: 'http://nucc.org/provider-taxonomy', code }] });
  assert.deepEqual(file(ann({ qualification: [{ code: nucc('1223G0001X') }] })), []);
  one(file(ann({ name: [{ family: 'Lee', given: ['Sue'] }] })), /belongs to Ann Lee, not to Sue Lee/);
  one(file(ann({ qualification: [{ code: nucc('1223P0221X') }] })), /registry has 1223G0001X for ann/);
  one(file({ resourceType: 'PractitionerRole', id: 'r', practitioner: { reference: 'Practitioner/bob' }, specialty: [nucc('207Q00000X')] }), /no code for bob/);
  one(file({ resourceType: 'Practitioner', id: 'new', name: [{ family: 'New' }] }), /has no NPI and is not listed/);
  assert.deepEqual(file({ resourceType: 'Organization', id: 'payer', name: 'Payer' }), []);
  one(file({ resourceType: 'Location', id: 'l', identifier: [{ type: { coding: [{ code: 'NPI' }] }, system: 'urn:x', value: '5' }] }), /typed NPI/);
  const group = (value) => ({ resourceType: 'Group', id: 'g', identifier: [{ system: NPI, value }], managingEntity: { reference: 'Organization/clinic' } });
  assert.deepEqual(file(group('2900000011')), []);
  one(file(group('2900000029')), /belongs to other, not to clinic/);
  one(file(group('2100000019')), /a Type 1 NPI/);
});

test('tables in documents name the provider that has the number', () => {
  const file = (text) => checkFile('a.md', text, people());
  const own = (npi, name) => `#### Dr. Ann Lee\n\n| Element | Value |\n|---|---|\n| **NPI** | ${npi} |\n| **Full Name** | ${name} |`;
  assert.deepEqual(file(own('2100000019', 'Ann Lee, DDS')), []);
  assert.match(file(own('2100000027', 'Ann Lee, DDS')).join(), /Bob Ray, who is not in the heading/);
  one(file(own('2100000019', 'Sue Lee, DDS')), /"Sue Lee, DDS" is not Ann Lee/);
  assert.match(file(own('210000001', 'Ann Lee, DDS')).join(), /210000001 has a bad format/);
  const list = (npi) => `| Name | Test NPI | Role |\n|---|---|---|\n| Ann Lee, DDS | ${npi} | Dentist |`;
  assert.deepEqual(file(list('2100000019')), []);
  one(file(list('2100000027')), /not in this row/);
  one(file(list('1000000048')), /1000000048 has a bad|1000000048 is not in the registry/);
});

test('two registry entries with one name must say that they are two providers', () => {
  const r = people(); r.providers[1].name = r.providers[0].name;
  assert.equal(checkRegistry(r).length, 2);
  r.providers[0].distinctFrom = 'bob'; r.providers[1].distinctFrom = 'ann';
  assert.deepEqual(checkRegistry(r), []);
  r.providers[0].taxonomy.code = '1223'; one(checkRegistry(r), /not a taxonomy code/);
});

test('a row that mentions an NPI is not a heading: the counts below it are not NPIs', () => {
  const table = ['| Type | Count |', '|---|---|', '| Practitioner | 1 (NPI:2100000019) |', '| Slot | 10 |'].join('\n');
  assert.deepEqual(checkFile('a.md', table, people()), []);
  assert.equal(checkFile('a.md', ['| Name | NPI |', '|---|---|', '| Slot | 10 |'].join('\n'), people()).length, 1);
  assert.equal(checkFile('a.md', ['| Name | NPI (Type 2) |', '|---|---|', '| Slot | 10 |'].join('\n'), people()).length, 1);
});
