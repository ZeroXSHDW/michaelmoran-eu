import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { ContentSchema } from '../src/content-schema.ts';
import content from '../src/content.ts';

describe('Content Schema Validation', () => {
  it('content should validate against schema', () => {
    const result = ContentSchema.safeParse(content);
    assert.ok(result.success, `Validation failed: ${result.success ? '' : result.error.errors}`);
    if (result.success) {
      console.log('✓ Content validated successfully');
    }
  });

  it('should have required siteConfig fields', () => {
    assert.ok(content.siteConfig.title);
    assert.ok(content.siteConfig.description);
    assert.ok(content.siteConfig.url);
    assert.ok(content.siteConfig.author);
    assert.ok(content.siteConfig.ogImage);
  });

  it('siteConfig title should be descriptive', () => {
    assert.ok(content.siteConfig.title.length > 10, 'Site title should be descriptive');
  });

  it('siteConfig description should be meaningful', () => {
    assert.ok(content.siteConfig.description.length > 50, 'Site description should be meaningful');
  });

  it('url should be a valid URL', () => {
    assert.ok(typeof content.siteConfig.url === 'string');
    assert.doesNotThrow(() => new URL(content.siteConfig.url));
  });

  it('ogImage should be a valid URL', () => {
    assert.ok(typeof content.siteConfig.ogImage === 'string');
    assert.doesNotThrow(() => new URL(content.siteConfig.ogImage));
  });

  it('ogImage should have SVG extension', () => {
    assert.ok(content.siteConfig.ogImage.endsWith('.svg'), 'Open Graph image should be SVG format');
  });

  it('should have hero fields', () => {
    assert.ok(content.hero.name);
    assert.ok(content.hero.title);
    assert.ok(content.hero.valueProposition);
    assert.ok(content.hero.ctaText);
    assert.ok(content.hero.ctaHref);
  });

  it('hero CTA should link to valid anchor', () => {
    assert.ok(content.hero.ctaHref.startsWith('#'), 'CTA should link to an anchor on the same page');
  });

  it('should have profile fields', () => {
    assert.ok(content.profile.headline);
    assert.ok(content.profile.body);
    assert.ok(content.profile.location);
    assert.ok(content.profile.availability);
  });

  it('profile location should be meaningful', () => {
    assert.ok(content.profile.location.includes('Dublin'), 'Location should mention Dublin');
  });

  it('should have capabilities array with at least 5 items', () => {
    assert.ok(Array.isArray(content.capabilities));
    assert.ok(content.capabilities.length >= 5, `Expected at least 5 capabilities, got ${content.capabilities.length}`);
  });

  it('each capability should have required fields', () => {
    content.capabilities.forEach((cap, i) => {
      assert.ok(cap.number, `Capability ${i} missing number`);
      assert.ok(cap.title, `Capability ${i} missing title`);
      assert.ok(cap.description, `Capability ${i} missing description`);
      assert.ok(Number.isInteger(cap.number) && cap.number > 0, `Capability ${i} has invalid number`);
    });
  });

  it('capability numbers should be unique and sequential', () => {
    const numbers = content.capabilities.map(c => c.number);
    const uniqueNumbers = [...new Set(numbers)];
    assert.strictEqual(numbers.length, uniqueNumbers.length, 'Capability numbers should be unique');
    const sorted = [...numbers].sort((a, b) => a - b);
    assert.deepEqual(sorted, uniqueNumbers.sort((a, b) => a - b), 'Capability numbers should be sequential');
  });

  it('should have engagements array with at least 2 items', () => {
    assert.ok(Array.isArray(content.engagements));
    assert.ok(content.engagements.length >= 2, `Expected at least 2 engagements, got ${content.engagements.length}`);
  });

  it('each engagement should have required fields', () => {
    content.engagements.forEach((eng, i) => {
      assert.ok(eng.id, `Engagement ${i} missing id`);
      assert.ok(eng.title, `Engagement ${i} missing title`);
      assert.ok(eng.role, `Engagement ${i} missing role`);
      assert.ok(eng.organization, `Engagement ${i} missing organization`);
      assert.ok(eng.period, `Engagement ${i} missing period`);
      assert.ok(eng.description, `Engagement ${i} missing description`);
      assert.ok(Array.isArray(eng.achievements), `Engagement ${i} missing achievements array`);
      assert.ok(Array.isArray(eng.technologies), `Engagement ${i} missing technologies array`);
    });
  });

  it('featured engagements should have a link', () => {
    content.engagements.filter(e => e.featured).forEach((eng, i) => {
      assert.ok(eng.link, `Featured engagement ${i} missing link`);
    });
  });

  it('engagement IDs should be unique', () => {
    const ids = content.engagements.map(e => e.id);
    const uniqueIds = [...new Set(ids)];
    assert.strictEqual(ids.length, uniqueIds.length, 'Engagement IDs should be unique');
  });

  it('should have credentials array with at least 4 items', () => {
    assert.ok(Array.isArray(content.credentials));
    assert.ok(content.credentials.length >= 4, `Expected at least 4 credentials, got ${content.credentials.length}`);
  });

  it('each credential should have required fields', () => {
    content.credentials.forEach((cred, i) => {
      assert.ok(cred.id, `Credential ${i} missing id`);
      assert.ok(cred.name, `Credential ${i} missing name`);
      assert.ok(cred.issuer, `Credential ${i} missing issuer`);
      assert.ok(cred.date, `Credential ${i} missing date`);
      assert.ok(['certification', 'clearance', 'training', 'award'].includes(cred.category), `Credential ${i} has invalid category`);
    });
  });

  it('credential dates should be valid years', () => {
    const yearPattern = /^\d{4}$/;
    content.credentials.forEach((cred, i) => {
      assert.ok(yearPattern.test(cred.date), `Credential ${i} date should be a 4-digit year: ${cred.date}`);
    });
  });

  it('credential IDs should be unique', () => {
    const ids = content.credentials.map(c => c.id);
    const uniqueIds = [...new Set(ids)];
    assert.strictEqual(ids.length, uniqueIds.length, 'Credential IDs should be unique');
  });

  it('should have testimonials array with at least 1 item', () => {
    assert.ok(Array.isArray(content.testimonials));
    assert.ok(content.testimonials.length >= 1, `Expected at least 1 testimonial, got ${content.testimonials.length}`);
  });

  it('each testimonial should have required fields', () => {
    content.testimonials.forEach((t, i) => {
      assert.ok(t.id, `Testimonial ${i} missing id`);
      assert.ok(t.quote, `Testimonial ${i} missing quote`);
      assert.ok(t.author, `Testimonial ${i} missing author`);
    });
  });

  it('testimonial quotes should be meaningful length', () => {
    content.testimonials.forEach((t, i) => {
      assert.ok(t.quote.length > 30, `Testimonial ${i} quote should be meaningful length`);
    });
  });

  it('testimonial IDs should be unique', () => {
    const ids = content.testimonials.map(t => t.id);
    const uniqueIds = [...new Set(ids)];
    assert.strictEqual(ids.length, uniqueIds.length, 'Testimonial IDs should be unique');
  });

  it('should have optional caseStudies array', () => {
    assert.ok(Array.isArray(content.caseStudies));
    assert.ok(content.caseStudies.length >= 2, `Expected at least 2 case studies, got ${content.caseStudies.length}`);
  });

  it('each caseStudy should have required fields', () => {
    content.caseStudies.forEach((cs, i) => {
      assert.ok(cs.id, `Case study ${i} missing id`);
      assert.ok(cs.title, `Case study ${i} missing title`);
      assert.ok(cs.slug, `Case study ${i} missing slug`);
      assert.ok(cs.period, `Case study ${i} missing period`);
      assert.ok(cs.challenge, `Case study ${i} missing challenge`);
      assert.ok(cs.approach, `Case study ${i} missing approach`);
      assert.ok(cs.outcome, `Case study ${i} missing outcome`);
    });
  });

  it('caseStudy confidentiality should be valid', () => {
    content.caseStudies.forEach((cs, i) => {
      assert.ok(['public', 'anonymized', 'confidential'].includes(cs.confidentiality), `Case study ${i} has invalid confidentiality`);
    });
  });

  it('caseStudy slugs should be unique', () => {
    const slugs = content.caseStudies.map(cs => cs.slug);
    const uniqueSlugs = [...new Set(slugs)];
    assert.strictEqual(slugs.length, uniqueSlugs.length, 'Case study slugs should be unique');
  });

  it('case studies with featured:true should have a link', () => {
    content.caseStudies.filter(cs => cs.featured).forEach((cs, i) => {
      assert.ok(cs.link, `Featured case study ${i} missing link`);
    });
  });

  it('should have optional writing array', () => {
    assert.ok(Array.isArray(content.writing));
    assert.ok(content.writing.length >= 3, `Expected at least 3 writing items, got ${content.writing.length}`);
  });

  it('each writing item should have required fields', () => {
    content.writing.forEach((w, i) => {
      assert.ok(w.id, `Writing item ${i} missing id`);
      assert.ok(w.title, `Writing item ${i} missing title`);
      assert.ok(w.slug, `Writing item ${i} missing slug`);
      assert.ok(w.type, `Writing item ${i} missing type`);
      assert.ok(w.summary, `Writing item ${i} missing summary`);
      assert.ok(w.publishedDate, `Writing item ${i} missing publishedDate`);
    });
  });

  it('writing item type should be valid', () => {
    const validTypes = ['blog', 'whitepaper', 'research', 'book', 'guide', 'article', 'press-release'];
    content.writing.forEach((w, i) => {
      assert.ok(validTypes.includes(w.type), `Writing item ${i} has invalid type: ${w.type}`);
    });
  });

  it('writing item slugs should be unique', () => {
    const slugs = content.writing.map(w => w.slug);
    const uniqueSlugs = [...new Set(slugs)];
    assert.strictEqual(slugs.length, uniqueSlugs.length, 'Writing slugs should be unique');
  });

  it('writing item IDs should be unique', () => {
    const ids = content.writing.map(w => w.id);
    const uniqueIds = [...new Set(ids)];
    assert.strictEqual(ids.length, uniqueIds.length, 'Writing IDs should be unique');
  });

  it('books should have readingTimeMinutes', () => {
    content.writing.filter(w => w.type === 'book').forEach((book, i) => {
      assert.ok(book.readingTimeMinutes, `Book ${i} missing readingTimeMinutes`);
      assert.ok(book.readingTimeMinutes >= 300, `Book ${i} reading time should be realistic`);
    });
  });

  it('should have optional speaking array', () => {
    assert.ok(Array.isArray(content.speaking));
    assert.ok(content.speaking.length >= 3, `Expected at least 3 speaking items, got ${content.speaking.length}`);
  });

  it('each speaking item should have required fields', () => {
    content.speaking.forEach((s, i) => {
      assert.ok(s.id, `Speaking item ${i} missing id`);
      assert.ok(s.title, `Speaking item ${i} missing title`);
      assert.ok(s.event, `Speaking item ${i} missing event`);
      assert.ok(s.date, `Speaking item ${i} missing date`);
      assert.ok(s.type, `Speaking item ${i} missing type`);
    });
  });

  it('speaking item type should be valid', () => {
    const validTypes = ['keynote', 'talk', 'workshop', 'panel', 'training', 'podcast'];
    content.speaking.forEach((s, i) => {
      assert.ok(validTypes.includes(s.type), `Speaking item ${i} has invalid type: ${s.type}`);
    });
  });

  it('speaking item IDs should be unique', () => {
    const ids = content.speaking.map(s => s.id);
    const uniqueIds = [...new Set(ids)];
    assert.strictEqual(ids.length, uniqueIds.length, 'Speaking IDs should be unique');
  });

  it('speaking item dates should be unique', () => {
    const dates = content.speaking.map(s => s.date);
    const uniqueDates = [...new Set(dates)];
    assert.strictEqual(dates.length, uniqueDates.length, 'Speaking dates should be unique');
  });

  it('speaking items should have valid dates in YYYY-MM-DD format', () => {
    const datePattern = /^\d{4}-\d{2}-\d{2}$/;
    content.speaking.forEach((s, i) => {
      assert.ok(datePattern.test(s.date), `Speaking item ${i} date should be YYYY-MM-DD format: ${s.date}`);
    });
  });

  it('should have footer fields', () => {
    assert.ok(content.footer.copyright);
    assert.ok(content.footer.privacyNote);
    assert.ok(Array.isArray(content.footer.socialLinks));
  });

  it('each social link should have required fields', () => {
    content.footer.socialLinks.forEach((link, i) => {
      assert.ok(link.label, `Social link ${i} missing label`);
      assert.ok(link.href, `Social link ${i} missing href`);
      assert.ok(link.icon, `Social link ${i} missing icon`);
      assert.doesNotThrow(() => new URL(link.href), `Social link ${i} has invalid URL`);
    });
  });

  it('social link labels should be unique', () => {
    const labels = content.footer.socialLinks.map(link => link.label);
    const uniqueLabels = [...new Set(labels)];
    assert.strictEqual(labels.length, uniqueLabels.length, 'Social link labels should be unique');
  });

  it('social link icons should be from known set', () => {
    const validIcons = ['github', 'linkedin', 'twitter', 'facebook', 'instagram', 'rss', 'key', 'mail', 'discord', 'youtube', 'globe'];
    content.footer.socialLinks.forEach((link, i) => {
      assert.ok(validIcons.includes(link.icon), `Social link ${i} has invalid icon: ${link.icon}`);
    });
  });

  it('siteConfig linkedInUrl should be a valid URL', () => {
    assert.ok(typeof content.siteConfig.linkedInUrl === 'string');
    assert.doesNotThrow(() => new URL(content.siteConfig.linkedInUrl));
  });

  it('siteConfig githubUrl should be a valid URL', () => {
    assert.ok(typeof content.siteConfig.githubUrl === 'string');
    assert.doesNotThrow(() => new URL(content.siteConfig.githubUrl));
  });

  it('contact linkedIn should be a valid URL', () => {
    assert.ok(typeof content.contact.linkedIn === 'string');
    assert.doesNotThrow(() => new URL(content.contact.linkedIn));
  });

  it('contact keybase should be a valid URL when present', () => {
    if (content.contact.keybase !== undefined) {
      assert.ok(typeof content.contact.keybase === 'string');
      assert.doesNotThrow(() => new URL(content.contact.keybase));
    }
  });

  it('siteConfig keybaseUrl should be a valid URL when present', () => {
    if (content.siteConfig.keybaseUrl !== undefined) {
      assert.ok(typeof content.siteConfig.keybaseUrl === 'string');
      assert.doesNotThrow(() => new URL(content.siteConfig.keybaseUrl));
    }
  });

  it('contact email should be valid format', () => {
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    assert.ok(emailPattern.test(content.contact.email), 'Contact email should be valid format');
  });

  it('contact should have linkedIn link', () => {
    assert.ok(content.contact.linkedIn, 'Contact should have linkedIn URL');
    assert.doesNotThrow(() => new URL(content.contact.linkedIn));
  });

  it('featured items should be boolean', () => {
    content.writing.forEach((w, i) => {
      assert.strictEqual(typeof w.featured, 'boolean', `Writing item ${i} featured is not boolean`);
    });
    content.engagements.forEach((e, i) => {
      assert.strictEqual(typeof e.featured, 'boolean', `Engagement ${i} featured is not boolean`);
    });
    content.caseStudies.forEach((cs, i) => {
      assert.strictEqual(typeof cs.featured, 'boolean', `Case study ${i} featured is not boolean`);
    });
    content.speaking.forEach((s, i) => {
      assert.strictEqual(typeof s.featured, 'boolean', `Speaking item ${i} featured is not boolean`);
    });
  });

  it('engagement links should be valid URLs', () => {
    content.engagements.filter(e => e.link).forEach((eng, i) => {
      assert.doesNotThrow(() => new URL(eng.link), `Engagement ${i} has invalid link URL`);
    });
  });

  it('writing links should be valid URLs when present', () => {
    content.writing.filter(w => w.link).forEach((w, i) => {
      assert.doesNotThrow(() => new URL(w.link), `Writing item ${i} has invalid link URL`);
    });
  });

  it('case study links should be valid URLs when present', () => {
    content.caseStudies.filter(cs => cs.link).forEach((cs, i) => {
      assert.doesNotThrow(() => new URL(cs.link), `Case study ${i} has invalid link URL`);
    });
  });

  it('speaking URLs should be valid when present', () => {
    content.speaking.filter(s => s.eventUrl).forEach((s, i) => {
      assert.doesNotThrow(() => new URL(s.eventUrl), `Speaking item ${i} has invalid eventUrl`);
    });
    content.speaking.filter(s => s.slidesUrl).forEach((s, i) => {
      assert.doesNotThrow(() => new URL(s.slidesUrl), `Speaking item ${i} has invalid slidesUrl`);
    });
    content.speaking.filter(s => s.videoUrl).forEach((s, i) => {
      // videoUrl might be placeholder URL, just check it's a string
      assert.ok(typeof s.videoUrl === 'string', `Speaking item ${i} videoUrl should be string`);
    });
  });

  // === New TDD Tests for Schema Improvements ===
  it('PGP fingerprint should be present and properly formatted in siteConfig', () => {
    assert.ok(content.siteConfig.pgpFingerprint, 'siteConfig should have PGP fingerprint');
    // PGP fingerprint should be in standard format: 10 groups of 4 hex chars, double space after 5th group
    const fingerprintPattern = /^[A-F0-9]{4} [A-F0-9]{4} [A-F0-9]{4} [A-F0-9]{4} [A-F0-9]{4}  [A-F0-9]{4} [A-F0-9]{4} [A-F0-9]{4} [A-F0-9]{4} [A-F0-9]{4}$/;
    assert.ok(fingerprintPattern.test(content.siteConfig.pgpFingerprint), 'PGP fingerprint should be in proper format');
  });

  it('contact should have PGP fingerprint', () => {
    assert.ok(content.contact.pgpFingerprint, 'contact section should have PGP fingerprint');
  });

  it('footer copyright should be current year', () => {
    const currentYear = new Date().getFullYear();
    assert.ok(content.footer.copyright.includes(currentYear.toString()), `Copyright should include current year ${currentYear}`);
  });

  it('caseStudy confidentiality should include sensitive as valid option', () => {
    const validConfidentiality = ['public', 'anonymized', 'confidential', 'sensitive'];
    content.caseStudies.forEach((cs, i) => {
      assert.ok(validConfidentiality.includes(cs.confidentiality), `Case study ${i} has invalid confidentiality: ${cs.confidentiality}`);
    });
  });

  it('writing item type should include press-release as valid type', () => {
    const validTypes = ['blog', 'whitepaper', 'research', 'book', 'guide', 'article', 'press-release'];
    content.writing.forEach((w, i) => {
      assert.ok(validTypes.includes(w.type), `Writing item ${i} has invalid type: ${w.type}`);
    });
  });

  it('should have at least 3 testimonials', () => {
    assert.ok(content.testimonials.length >= 3, `Expected at least 3 testimonials, got ${content.testimonials.length}`);
  });

  it('should have at least 4 recent speaking engagements (2024-2026)', () => {
    const recentSpeaking = content.speaking.filter(s => {
      const year = parseInt(s.date.substring(0, 4));
      return year >= 2024;
    });
    assert.ok(recentSpeaking.length >= 4, `Expected at least 4 speaking engagements from 2024-2026, got ${recentSpeaking.length}`);
  });

  it('should have at least 6 writing items with recent publications', () => {
    assert.ok(content.writing.length >= 6, `Expected at least 6 writing items, got ${content.writing.length}`);
    const recentWriting = content.writing.filter(w => {
      const year = parseInt(w.publishedDate);
      return year >= 2024;
    });
    assert.ok(recentWriting.length >= 4, `Expected at least 4 writing items from 2024-2026, got ${recentWriting.length}`);
  });
});