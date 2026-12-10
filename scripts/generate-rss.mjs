#!/usr/bin/env node

import { writeFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Import the content from TypeScript using dynamic import
const { default: content } = await import('../src/content.ts');


const { siteConfig, hero, profile, capabilities, engagements, testimonials } = content;

const items = [
  // Hero/profile as first item
  {
    title: `${hero.name} — ${hero.title}`,
    link: `${siteConfig.url}/`,
    description: hero.valueProposition,
    pubDate: new Date().toUTCString(),
    guid: siteConfig.url,
  },
  // Profile
  {
    title: 'Profile',
    link: `${siteConfig.url}/#profile`,
    description: profile.body,
    pubDate: new Date().toUTCString(),
    guid: `${siteConfig.url}/#profile`,
  },
  // Capabilities
  ...capabilities.map((item) => ({
    title: `Capability: ${item.title}`,
    link: `${siteConfig.url}/#capabilities`,
    description: item.description,
    pubDate: new Date().toUTCString(),
    guid: `${siteConfig.url}/#capability-${item.number}`,
  })),
  // Engagements
  ...engagements.map((item) => {
    const periodStart = item.period.split('–')[0].trim();
    let pubDate;
    // Try to parse date from period (e.g., "2024–Present", "2024–2025", "2024")
    if (periodStart.match(/^\d{4}$/)) {
      pubDate = new Date(parseInt(periodStart), 0, 1).toUTCString();
    } else if (periodStart.match(/^\d{4}-\d{4}$/)) {
      pubDate = new Date(parseInt(periodStart.split('-')[0]), 0, 1).toUTCString();
    } else if (periodStart.match(/^\d{4}–/)) {
      pubDate = new Date(parseInt(periodStart), 0, 1).toUTCString();
    } else {
      pubDate = new Date().toUTCString();
    }
    return {
      title: `Engagement: ${item.title}`,
      link: `${siteConfig.url}/#engagements`,
      description: item.description,
      pubDate,
      guid: `${siteConfig.url}/#engagement-${item.id}`,
    };
  }),
  // Testimonials
  ...testimonials.map((item, i) => ({
    title: `Testimonial: ${item.author}`,
    link: `${siteConfig.url}/#testimonials`,
    description: item.quote,
    pubDate: new Date().toUTCString(),
    guid: `${siteConfig.url}/#testimonial-${item.id}`,
  })),
];

function escapeXml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;');
}

const rss = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapeXml(siteConfig.title)}</title>
    <description>${escapeXml(siteConfig.description)}</description>
    <link>${siteConfig.url}</link>
    <atom:link href="${siteConfig.url}/rss.xml" rel="self" type="application/rss+xml"/>
    <lastBuildDate>${new Date().toUTCString()}</lastBuildDate>
    <language>en-GB</language>
    ${items.map(item => `
    <item>
      <title>${escapeXml(item.title)}</title>
      <link>${item.link}</link>
      <guid isPermaLink="true">${escapeXml(item.guid)}</guid>
      <description>${escapeXml(item.description)}</description>
      <pubDate>${item.pubDate}</pubDate>
    </item>`).join('')}
  </channel>
</rss>`;

const outputPath = join(__dirname, '..', 'public', 'rss.xml');
writeFileSync(outputPath, rss);
console.log(`✓ RSS feed generated at: ${outputPath}`);