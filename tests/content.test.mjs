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

  it('should have hero fields', () => {
    assert.ok(content.hero.name);
    assert.ok(content.hero.title);
    assert.ok(content.hero.valueProposition);
  });

  it('should have profile fields', () => {
    assert.ok(content.profile.headline);
    assert.ok(content.profile.body);
    assert.ok(content.profile.location);
  });

  it('should have capabilities array', () => {
    assert.ok(Array.isArray(content.capabilities));
    assert.ok(content.capabilities.length > 0);
  });

  it('should have engagements array', () => {
    assert.ok(Array.isArray(content.engagements));
    assert.ok(content.engagements.length > 0);
  });

  it('should have credentials array', () => {
    assert.ok(Array.isArray(content.credentials));
    assert.ok(content.credentials.length > 0);
  });

  it('should have testimonials array', () => {
    assert.ok(Array.isArray(content.testimonials));
    assert.ok(content.testimonials.length > 0);
  });

  it('should have footer fields', () => {
    assert.ok(content.footer.copyright);
    assert.ok(content.footer.privacyNote);
    assert.ok(Array.isArray(content.footer.socialLinks));
  });
});
