#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const PAGES_DIR = '/Users/brahmajikatragadda/Downloads/Salesforce Blog/generated-pages';

function extractMeta(html, property) {
  const re = new RegExp(`<meta\\s+property=["']${property}["']\\s+content=["']([^"']+)["']`, 'i');
  const m = html.match(re);
  if (m) return m[1];
  const re2 = new RegExp(`<meta\\s+content=["']([^"']+)["']\\s+property=["']${property}["']`, 'i');
  const m2 = html.match(re2);
  return m2 ? m2[1] : null;
}

function cleanTitle(ogTitle) {
  if (!ogTitle) return '';
  return ogTitle
    .replace(/\s*[\u2013\u2014-]\s*Winter\s*['\u2019]?\d*/gi, '')
    .replace(/\s*\|\s*Salesforce Certifications Guides/gi, '')
    .replace(/\s*[\u2013\u2014-]\s*Salesforce Certifications Guides/gi, '')
    // Decode HTML entities
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .trim();
}

// For the HowTo "How to Pass the X Exam", strip trailing "Exam Guide" / "Certification Exam Guide"
// to avoid "How to Pass the Foo Certification Exam Guide Exam"
function certNameForHowTo(cleanedTitle) {
  return cleanedTitle
    .replace(/\s+Certification\s+Exam\s+Guide\s*$/i, '')
    .replace(/\s+Exam\s+Guide\s*$/i, '')
    .replace(/\s+Guide\s*$/i, '')
    .trim();
}

const files = fs.readdirSync(PAGES_DIR).filter(f => f.endsWith('.html'));
let fixed = 0;

for (const file of files) {
  const filepath = path.join(PAGES_DIR, file);
  let html = fs.readFileSync(filepath, 'utf8');

  if (!html.includes('"HowTo"')) continue;

  const ogTitle = extractMeta(html, 'og:title');
  if (!ogTitle) continue;
  const cleanedTitle = cleanTitle(ogTitle);
  const certName = certNameForHowTo(cleanedTitle);

  // Replace "How to Pass the ... Exam" name field
  const howToNameRe = /"name":\s*"How to Pass the [^"]*? Exam"/g;
  const howToDescRe = /"description":\s*"Step-by-step guide to preparing for and passing the [^"]*? Salesforce certification exam\."/g;

  const newName = `"name": "How to Pass the ${certName} Exam"`;
  const newDesc = `"description": "Step-by-step guide to preparing for and passing the ${cleanedTitle} Salesforce certification exam."`;

  let newHtml = html.replace(howToNameRe, newName);
  newHtml = newHtml.replace(howToDescRe, newDesc);

  if (newHtml !== html) {
    fs.writeFileSync(filepath, newHtml, 'utf8');
    fixed++;
  }
}

console.log(`Fixed HowTo names in ${fixed} files.`);

// Spot check
const sample = fs.readFileSync(path.join(PAGES_DIR, 'complete-salesforce-administrator-certification-guide-2025-study-tips-exam-detai.html'), 'utf8');
const nameMatch = sample.match(/"name":\s*"How to Pass[^"]+"/);
console.log('Sample HowTo name:', nameMatch ? nameMatch[0] : 'not found');
