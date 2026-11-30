import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { ContentSchema } from '../src/content-schema.ts';
import { content } from '../src/content.ts';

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

  it('url should be a valid URL', () => {
    assert.ok(typeof content.siteConfig.url === 'string');
    assert.doesNotThrow(() => new URL(content.siteConfig.url));
  });

  it('ogImage should be a valid URL', () => {
    assert.ok(typeof content.siteConfig.ogImage === 'string');
    assert.doesNotThrow(() => new URL(content.siteConfig.ogImage));
  });

  it('should have hero fields', () => {
    assert.ok(content.hero.name);
    assert.ok(content.hero.title);
    assert.ok(content.hero.valueProposition);
    assert.ok(content.hero.ctaText);
    assert.ok(content.hero.ctaHref);
  });

  it('should have profile fields', () => {
    assert.ok(content.profile.headline);
    assert.ok(content.profile.body);
    assert.ok(content.profile.location);
    assert.ok(content.profile.availability);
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
    const validTypes = ['blog', 'whitepaper', 'research', 'book', 'guide', 'article'];
    content.writing.forEach((w, i) => {
      assert.ok(validTypes.includes(w.type), `Writing item ${i} has invalid type: ${w.type}`);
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

  it('should have contact section with valid email', () => {
    assert.ok(content.contact.email);
    assert.doesNotThrow(() => new URL(`mailto:${content.contact.email}`));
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
});