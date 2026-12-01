#!/usr/bin/env python3
"""
Generate blog posts with simpler approach - ask for markdown directly.
"""

import json
import os
import re
import sys
from pathlib import Path

# Import from the consolidated module to avoid duplication
sys.path.insert(0, str(Path(__file__).parent))
from generate_content import (
    call_freellm,
    save_content,
    writing_to_frontmatter,
    portfolio,
    OUTPUT_DIR,
    _check_api_config,
    FREELLM_API,
    FREELLM_KEY,
)

# Writing items from portfolio (for convenience module-level access)
writing_items = portfolio.get('writing', [])

# Only exit if running as main script (not when imported for testing)
if __name__ == "__main__" and (not FREELLM_API or not FREELLM_KEY):
    print("ERROR: FREELLM_API and FREELLM_KEY environment variables must be set", file=sys.stderr)
    sys.exit(1)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_blog_markdown(topic: dict) -> str:
    """Generate a blog post in markdown format directly."""
    prompt = f"""Write a technical blog post for michaelmoran.eu as Michael Moran.

TOPIC: {topic['title']}
TYPE: {topic['type']}
SUMMARY: {topic['summary']}
TAGS: {', '.join(topic['tags'])}

Write in Markdown format with:
- Frontmatter: title, date, tags, description, readingTime
- Technical depth with practitioner focus
- Code/configuration examples where relevant
- Actionable takeaways
- No marketing fluff
- First-person professional voice
- ~1500-2500 words

Structure:
1. Hook - why this matters now
2. Problem context - real-world scenario
3. Technical deep-dive - core concepts
4. Practical implementation - code/config/patterns
5. Lessons learned / common pitfalls
6. Resources / next steps

Return ONLY the markdown content, no JSON, no explanation."""

    result = call_freellm(prompt, temperature=0.5, max_tokens=8000)
    return result.strip()


def main():
    """Main entry point for blog markdown generation."""
    print("=" * 60)
    print("GENERATING BLOG POSTS AS MARKDOWN")
    print("=" * 60)
    
    total_generated = 0
    total_failed = 0
    
    for item in writing_items:
        print(f"  Generating: {item['title'][:50]}...")
        try:
            md = generate_blog_markdown(item)
            # Add frontmatter if not present
            # Check if markdown already has frontmatter (starts with --- on first line)
            if not md.lstrip().startswith('---'):
                md = writing_to_frontmatter(item) + md
            else:
                # Replace the auto-generated frontmatter with our properly formatted one
                md = re.sub(r'^---\n.*?\n---\n', '', md, flags=re.DOTALL)
                md = writing_to_frontmatter(item) + md
            
            save_content(f"blog_{item['slug']}.md", md)
            # Also save metadata JSON
            meta = {
                "id": item['id'],
                "title": item['title'],
                "slug": item['slug'],
                "type": item['type'],
                "summary": item['summary'],
                "publishedDate": item['publishedDate'],
                "tags": item['tags'],
                "link": item.get('link'),
                "pdfUrl": item.get('pdfUrl'),
                "readingTimeMinutes": item.get('readingTimeMinutes', 30),
                "featured": item.get('featured', False)
            }
            save_content(f"blog_{item['slug']}_meta.json", json.dumps(meta, indent=2))
            total_generated += 1
        except Exception as e:
            print(f"    ✗ Failed: {e}")
            total_failed += 1
    
    print(f"\nBlog post generation complete!")
    print(f"Generated: {total_generated} items")
    if total_failed > 0:
        print(f"Failed: {total_failed} items")

if __name__ == "__main__":
    main()