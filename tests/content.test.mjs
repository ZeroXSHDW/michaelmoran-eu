import { describe, it, expect } from '@jest/globals';
import { ContentSchema } from '../src/content-schema.ts';
import { content } from '../src/content.ts';

// Manual validation since @jest/globals may not be fully configured
describe('Content Schema Validation', () => {
  it('content should validate against schema', () => {
    const result = ContentSchema.safeParse(content);
    expect(result.success).toBe(true);
    if (result.success) {
      console.log('✓ Content validated successfully');
    } else {
      console.error('✗ Validation errors:', result.error.errors);
    }
  });

  it('should have required siteConfig fields', () => {
    expect(content.siteConfig).toHaveProperty('title');
    expect(content.siteConfig).toHaveProperty('description');
    expect(content.siteConfig).toHaveProperty('url');
    expect(content.siteConfig).toHaveProperty('author');
    expect(content.siteConfig).toHaveProperty('ogImage');
  });

  it('url should be a valid URL', () => {
    expect(typeof content.siteConfig.url).toBe('string');
    try {
      new URL(content.siteConfig.url);
    } catch (e) {
      throw new Error(`Invalid URL: ${content.siteConfig.url}`);
    }
  });

  it('should have hero fields', () => {
    expect(content.hero).toHaveProperty('name');
    expect(content.hero).toHaveProperty('title');
    expect(content.hero).toHaveProperty('valueProposition');
  });

  it('should have profile fields', () => {
    expect(content.profile).toHaveProperty('headline');
    expect(content.profile).toHaveProperty('body');
    expect(content.profile).toHaveProperty('location');
  });

  it('should have capabilities array', () => {
    expect(Array.isArray(content.capabilities)).toBe(true);
    expect(content.capabilities.length).toBeGreaterThan(0);
  });

  it('should have engagements array', () => {
    expect(Array.isArray(content.engagements)).toBe(true);
    expect(content.engagements.length).toBeGreaterThan(0);
  });

  it('should have credentials array', () => {
    expect(Array.isArray(content.credentials)).toBe(true);
    expect(content.credentials.length).toBeGreaterThan(0);
  });

  it('should have testimonials array', () => {
    expect(Array.isArray(content.testimonials)).toBe(true);
    expect(content.testimonials.length).toBeGreaterThan(0);
  });

  it('should have footer fields', () => {
    expect(content.footer).toHaveProperty('copyright');
    expect(content.footer).toHaveProperty('privacyNote');
    expect(Array.isArray(content.footer.socialLinks)).toBe(true);
  });
});
