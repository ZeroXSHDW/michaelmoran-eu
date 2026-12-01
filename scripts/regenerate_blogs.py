#!/usr/bin/env python3
"""
Regenerate just the blog posts with better JSON handling.

This module is a thin wrapper around generate_content.py with custom API endpoint.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict

# Import from the consolidated module
sys.path.insert(0, str(Path(__file__).parent))
from generate_content import (
    extract_json,
    save_content,
    writing_to_frontmatter,
    portfolio,
    OUTPUT_DIR,
    _check_api_config,
    call_freellm as _base_call_freellm,
)

# Override API endpoint for this script's use case
FREELLM_API = os.environ.get("FREELLM_API", "http://127.0.0.1:3001/v1/chat/completions")
FREELLM_KEY = os.environ.get("FREELLM_KEY")


def call_freellm(prompt: str, temperature: float = 0.4, max_tokens: int = 6000) -> str:
    import requests
    
    if not FREELLM_API or not FREELLM_KEY:
        raise RuntimeError("FREELLM_API and FREELLM_KEY environment variables must be set")
    
    headers = {
        "Authorization": f"Bearer {FREELLM_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "auto",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    import re
    try:
        resp = requests.post(FREELLM_API, headers=headers, json=payload, timeout=180)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', content)
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to call LLM API: {e}") from e


def generate_blog_post(topic: Dict, temperature: float = 0.5) -> Dict:
    """Generate a blog post from a writing/speaking/case study topic."""
    prompt = f"""You are Michael Moran, a senior cyber security professional specializing in AI/ML security, threat modeling, and secure architecture. Write a technical blog post for michaelmoran.eu.

TOPIC: {topic.get('title', '')}
TYPE: {topic.get('type', 'article')}
SUMMARY: {topic.get('summary', '')}
TAGS: {', '.join(topic.get('tags', []))}
PUBLISHED: {topic.get('publishedDate', '2024')}

AUTHOR CONTEXT:
- 15+ years securing critical infrastructure and emerging technologies
- Author of SANS SEC411: Managing AI Cybersecurity Risk
- Lead Architect of CogniRise Healing Realms
- GIAC certifications: GSEC, GCIH, GPEN, AWS Security Specialty
- NIST AI RMF Practitioner, ISO 42001 Lead Implementer

WRITING STYLE:
- Technical depth with practitioner focus
- Code/configuration examples where relevant
- Actionable takeaways
- No marketing fluff
- First-person professional voice
- ~1500-2500 words

STRUCTURE:
1. Hook - why this matters now
2. Problem context - real-world scenario
3. Technical deep-dive - core concepts
4. Practical implementation - code/config/patterns
5. Lessons learned / common pitfalls
6. Resources / next steps

OUTPUT as JSON with keys: title, slug, excerpt, content_md, tags, reading_time_minutes, seo_keywords, meta_description"""

    result = call_freellm(prompt, temperature=temperature, max_tokens=8000)
    return extract_json(result)


def main():
    """Main entry point for blog regeneration."""
    print("=" * 60)
    print("REGENERATING BLOG POSTS")
    print("=" * 60)

    total_generated = 0
    total_failed = 0

    # Get writing items from the shared portfolio
    writing_items = portfolio.get('writing', [])

    for item in writing_items:
        print(f"  Generating: {item['title'][:50]}...")
        try:
            blog = generate_blog_post(item)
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
            # Try once more with lower temperature
            try:
                blog = generate_blog_post(item, temperature=0.3)
                # Ensure required fields are present per WritingSchema
                if 'id' not in blog:
                    blog['id'] = item['id']
                if 'summary' not in blog:
                    blog['summary'] = item['summary']
                if 'reading_time_minutes' not in blog:
                    blog['reading_time_minutes'] = item.get('readingTimeMinutes', 30)

                save_content(f"blog_{item['slug']}.json", json.dumps(blog, indent=2))

                md = writing_to_frontmatter(item)
                md += blog.get('content_md', '')
                save_content(f"blog_{item['slug']}.md", md)
                print(f"    ✓ Retried successfully with lower temperature")
                total_generated += 1
            except Exception as e2:
                print(f"    ✗ Retry failed: {e2}")
                total_failed += 1

    print("\nBlog post regeneration complete!")
    print(f"Generated: {total_generated} items")
    if total_failed > 0:
        print(f"Failed: {total_failed} items")


if __name__ == "__main__":
    main()