#!/usr/bin/env python3
"""
Generate AI-enhanced content for michaelmoran.eu using freellmapi:
- Blog posts from portfolio data
- Case study deep-dives
- Speaking abstracts and proposals
- SEO-optimized content

This module re-uses the consolidated logic from generate_content.py to avoid
duplicating prompts and portfolio data.
"""

import json
import sys
from pathlib import Path

# Import from the consolidated module
sys.path.insert(0, str(Path(__file__).parent))
from generate_content import (
    call_freellm,
    extract_json,
    save_content,
    writing_to_frontmatter,
    portfolio,
    OUTPUT_DIR,
    generate_blog_post,
    generate_case_study_deep_dive,
    generate_speaking_abstract,
    generate_seo_content,
)


def main():
    """Main entry point for AI content generation."""
    print("=" * 60)
    print("GENERATING AI CONTENT FOR MICHAELMORAN.EU")
    print("=" * 60)

    total_generated = 0
    total_failed = 0

    # Generate blog posts from writing portfolio
    print("\n📝 Generating Blog Posts...")
    writing_items = portfolio.get('writing', [])
    for item in writing_items:
        print(f"  Generating: {item['title'][:50]}...")
        try:
            blog = generate_blog_post(item, portfolio)
            # Ensure required fields are present per WritingSchema
            if 'id' not in blog:
                blog['id'] = item['id']
            if 'summary' not in blog:
                blog['summary'] = item['summary']
            if 'reading_time_minutes' not in blog:
                blog['reading_time_minutes'] = item.get('readingTimeMinutes', 30)

            # Save JSON metadata
            save_content(f"blog_{item['slug']}.json", json.dumps(blog, indent=2))

            # Save markdown with proper frontmatter
            md = writing_to_frontmatter(item)
            md += blog.get('content_md', '')

            save_content(f"blog_{item['slug']}.md", md)
            total_generated += 1
        except Exception as e:
            print(f"    ✗ Failed: {e}")
            total_failed += 1

    # Generate case study deep-dives
    print("\n📊 Generating Case Study Deep-Dives...")
    case_studies = portfolio.get('caseStudies', [])
    for case in case_studies:
        print(f"  Generating: {case['title'][:50]}...")
        try:
            deep_dive = generate_case_study_deep_dive(case)
            save_content(f"case_study_{case['slug']}.json", json.dumps(deep_dive, indent=2))
            # Also save as markdown
            md = f"# {deep_dive.get('title', '')}\n\n"
            md += f"## Executive Summary\n{deep_dive.get('executive_summary', '')}\n\n"
            md += f"## Client Context\n{deep_dive.get('client_context', '')}\n\n"
            md += f"## The Challenge\n{deep_dive.get('challenge', '')}\n\n"
            md += f"## Threat Model & Methodology\n{deep_dive.get('methodology', '')}\n\n"
            md += f"## Technical Approach\n{deep_dive.get('technical_approach', '')}\n\n"
            md += f"## Key Findings\n{deep_dive.get('key_findings', '')}\n\n"
            md += f"## Remediation Strategy\n{deep_dive.get('remediation', '')}\n\n"
            md += f"## Results & Metrics\n{deep_dive.get('results', '')}\n\n"
            md += f"## Lessons Learned\n{deep_dive.get('lessons', '')}\n\n"
            md += f"## Applicability\n{deep_dive.get('applicability', '')}\n\n"
            save_content(f"case_study_{case['slug']}.md", md)
            total_generated += 1
        except Exception as e:
            print(f"    ✗ Failed: {e}")
            total_failed += 1

    # Generate speaking abstracts
    print("\n🎤 Generating Speaking Abstracts...")
    speaking_items = portfolio.get('speaking', [])
    for talk in speaking_items:
        print(f"  Generating: {talk['title'][:50]}...")
        try:
            abstract = generate_speaking_abstract(talk)
            save_content(f"speaking_{talk['id']}.json", json.dumps(abstract, indent=2))
            total_generated += 1
        except Exception as e:
            print(f"    ✗ Failed: {e}")
            total_failed += 1

    # Generate SEO content
    print("\n🔍 Generating SEO Content...")
    try:
        seo = generate_seo_content(portfolio)
        save_content("seo_content.json", json.dumps(seo, indent=2))
        total_generated += 1
    except Exception as e:
        print(f"    ✗ Failed: {e}")
        total_failed += 1

    print("\n" + "=" * 60)
    print("CONTENT GENERATION COMPLETE")
    print(f"Generated: {total_generated} items")
    if total_failed > 0:
        print(f"Failed: {total_failed} items")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
