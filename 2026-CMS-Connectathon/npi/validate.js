#!/usr/bin/env node
'use strict';
// node npi/validate.js   checks every NPI in the repository against registry.json; exits with 1 on any problem
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const { execFileSync } = require('child_process');
const { NPI_SYSTEM, isValid, typeOf, load } = require('./npi');

const OID = '2.16.840.1.113883.4.6';
const isNpiSystem = (s) => s === NPI_SYSTEM || s === `urn:oid:${OID}` || (typeof s === 'string' && /us-npi/i.test(s));

/** Problems in the registry itself. */
function checkRegistry(registry) {
  const problems = [];
  const keys = new Map(); const npis = new Map(); const resources = new Map();
  const once = (map, value, p, what) => {
    if (map.has(value)) problems.push(`registry: ${what} ${value} is on both ${map.get(value)} and ${p.key}`);
    map.set(value, p.key);
  };
  for (const p of registry.providers) {
    const say = (text) => problems.push(`registry: ${p.key}: ${text}`);
    once(keys, p.key, p, 'key'); once(npis, p.npi, p, 'NPI');
    for (const r of p.resources) once(resources, r, p, 'resource');
    if (!isValid(p.npi)) say(`NPI ${p.npi} has a bad format or check digit`);
    else if (typeOf(p.npi) !== p.entityType) say(`NPI ${p.npi} does not match entity type ${p.entityType}`);
    for (const field of ['name', 'role', 'taxonomy', 'address', 'useCases']) if (p[field] === undefined) say(`"${field}" is missing`);
  }
  for (const p of registry.providers) {
    if (!p.parentOrganization) continue;
    const parent = registry.providers.find((o) => o.key === p.parentOrganization);
    if (!parent) problems.push(`registry: ${p.key}: there is no ${p.parentOrganization}`);
    else if (parent.entityType !== 2) problems.push(`registry: ${p.key}: ${parent.key} is not an organization`);
  }
  return problems;
}

/** Problems in one file. `seen` collects "Type/id" of every provider resource that carries its NPI. */
function checkFile(name, text, registry, seen = new Set()) {
  const problems = new Set();
  const byNpi = new Map(registry.providers.map((p) => [p.npi, p]));
  const byResource = new Map(registry.providers.flatMap((p) => p.resources.map((r) => [r, p])));
  const done = new Set(); // numbers already checked as a FHIR identifier
  const number = (value, where) => {
    done.add(value);
    if (typeof value !== 'string') { problems.add(`${where}: an NPI is a string, not ${JSON.stringify(value)}`); return null; }
    if (!isValid(value)) { problems.add(`${where}: ${value} has a bad format or check digit`); return null; }
    const p = byNpi.get(value);
    if (!p) problems.add(`${where}: ${value} is not in the registry`);
    return p;
  };

  let json;
  if (/\.json$/i.test(name)) { try { json = JSON.parse(text); } catch (e) { problems.add(`${name}: not valid JSON`); } }
  const walk = (node, owner) => {
    if (!node || typeof node !== 'object') return;
    if (typeof node.resourceType === 'string') {
      owner = `${node.resourceType}/${node.id}`;
      if (node.resourceType === 'Practitioner' || node.resourceType === 'Organization') {
        const own = [].concat(node.identifier || []).filter((i) => isNpiSystem(i.system));
        const expected = byResource.get(owner);
        if (own.length > 1) problems.add(`${name}: ${owner} has ${own.length} NPIs`);
        if (expected && own.length === 0) problems.add(`${name}: ${owner} has no NPI; the registry gives it ${expected.npi}`);
        for (const { value } of own) {
          const p = number(value, `${name}: ${owner}`);
          if (!p) continue;
          const type = node.resourceType === 'Practitioner' ? 1 : 2;
          if (p.entityType !== type) problems.add(`${name}: ${owner} has ${value}, a Type ${p.entityType} NPI`);
          else if (expected !== p) problems.add(`${name}: ${owner} has ${value}, which the registry gives to ${p.key} (${p.resources.join(', ') || 'no resource'})`);
          else seen.add(owner);
        }
      }
    }
    if (isNpiSystem(node.system) && 'value' in node) number(node.value, `${name}: ${owner || 'identifier'}`);
    for (const child of Object.values(node)) walk(child, owner);
  };
  if (json) walk(json, null);

  const inFhir = new Set(done);

  // Everything else: HL7 v2, C-CDA, X12, search addresses, documents, scripts, and text inside JSON.
  const lines = text.split(/\r\n|\r|\n/);
  lines.forEach((line, i) => {
    const where = `${name}:${i + 1}`;
    const exact = [ // the value is an NPI by its position, whatever its length
      ...line.matchAll(/[|~^]([^|~^&]*)\^[^|~]*?&2\.16\.840\.1\.113883\.4\.6&ISO/g), // HL7 v2 XCN
      ...line.matchAll(/root="2\.16\.840\.1\.113883\.4\.6" extension="([^"]*)"/g), // C-CDA
      ...line.matchAll(/\*XX\*([^*~]*)/g), // X12
      ...line.matchAll(/us-npi(?:\||%7C)([0-9A-Za-z]+)/gi), // FHIR search
    ];
    for (const m of exact) number(m[1], where);
    const row = line.match(/^\| \*\*(Organization )?NPI\*\* \| (\d{10}) \|/); // a provider's table in a use-case story
    if (row && byNpi.has(row[2]) && byNpi.get(row[2]).entityType !== (row[1] ? 2 : 1)) problems.add(`${where}: ${row[2]} is a Type ${byNpi.get(row[2]).entityType} NPI, in a row for ${row[1] ? 'an organization' : 'a person'}`);
    const mentions = /npi/i.test(line);
    for (const m of line.matchAll(/(?<![\d.])\d{10}(?!\d)/g)) {
      // A 10-digit number near the word NPI, and any number in our own test range, wherever it stands.
      if (inFhir.has(m[0])) continue;
      if (mentions || (typeOf(m[0]) && isValid(m[0]))) number(m[0], where);
    }
  });
  return [...problems];
}

/** The files inside a ZIP (stored or deflated), as [name, Buffer]. */
function unzip(buffer) {
  const end = buffer.lastIndexOf(Buffer.from('PK\x05\x06', 'latin1'));
  if (end < 0) throw new Error('not a ZIP file');
  const files = [];
  let at = buffer.readUInt32LE(end + 16);
  for (let n = buffer.readUInt16LE(end + 10); n > 0; n -= 1) {
    const method = buffer.readUInt16LE(at + 10); const size = buffer.readUInt32LE(at + 20);
    const [nameLen, extraLen, commentLen] = [28, 30, 32].map((o) => buffer.readUInt16LE(at + o));
    const local = buffer.readUInt32LE(at + 42);
    const start = local + 30 + buffer.readUInt16LE(local + 26) + buffer.readUInt16LE(local + 28);
    const data = buffer.subarray(start, start + size);
    if (method !== 0 && method !== 8) throw new Error(`compression method ${method} is not supported`);
    files.push([buffer.toString('utf8', at + 46, at + 46 + nameLen), method === 8 ? zlib.inflateRawSync(data) : data]);
    at += 46 + nameLen + extraLen + commentLen;
  }
  return files;
}

function main() {
  const registry = load();
  const root = execFileSync('git', ['rev-parse', '--show-toplevel'], { cwd: __dirname }).toString().trim();
  // Tracked files and new ones that are not ignored.
  const files = [...new Set(execFileSync('git', ['ls-files', '-z', '-co', '--exclude-standard'], { cwd: root, maxBuffer: 1e8 }).toString().split('\0'))]
    .filter((f) => f && fs.existsSync(path.join(root, f)));
  const problems = checkRegistry(registry);
  const seen = new Set(); let checked = 0; const skipped = new Map(); const notRead = [];
  for (const f of files) {
    const exception = registry.exceptions.find((e) => f.startsWith(e.path));
    if (exception) { skipped.set(exception, (skipped.get(exception) || 0) + 1); continue; }
    if (/\.(png|jpe?g|pdf)$/i.test(f)) { notRead.push(f); continue; }
    checked += 1;
    const buffer = fs.readFileSync(path.join(root, f));
    if (/\.zip$/i.test(f)) {
      try { for (const [inner, data] of unzip(buffer)) if (!/\.pdf$/i.test(inner)) problems.push(...checkFile(`${f}!${inner}`, data.toString('utf8'), registry, seen)); }
      catch (e) { problems.push(`${f}: could not be read: ${e.message}`); }
    } else problems.push(...checkFile(f, buffer.toString('utf8'), registry, seen));
  }
  for (const p of registry.providers) for (const r of p.resources) if (!seen.has(r)) problems.push(`registry: ${p.key}: no file has ${r} with its NPI`);
  for (const p of problems) console.log(`PROBLEM ${p}`);
  console.log(`${registry.providers.length} providers, ${checked} files checked, ${problems.length} problems.`);
  console.log(`Not read: ${notRead.length} images and PDF files.`);
  for (const e of registry.exceptions) console.log(`Known exception, not checked: ${e.path} (files: ${skipped.get(e) || 0}): ${e.reason}`);
  process.exitCode = problems.length ? 1 : 0;
}

module.exports = { checkRegistry, checkFile, unzip };
if (require.main === module) main();
