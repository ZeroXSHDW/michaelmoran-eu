#!/usr/bin/env python3
"""
Generate blog posts with simpler approach - ask for markdown directly.
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional

# Load configuration from environment variables
FREELLM_API = os.environ.get("FREELLM_API")
FREELLM_KEY = os.environ.get("FREELLM_KEY")

# Only exit if running as main script (not when imported for testing)
if __name__ == "__main__" and (not FREELLM_API or not FREELLM_KEY):
    print("ERROR: FREELLM_API and FREELLM_KEY environment variables must be set", file=sys.stderr)
    sys.exit(1)

OUTPUT_DIR = Path("ai-generated-content")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _check_api_config():
    """Check that API configuration is available."""
    if not FREELLM_API or not FREELLM_KEY:
        raise RuntimeError("FREELLM_API and FREELLM_KEY environment variables must be set")


def call_freellm(prompt: str, temperature: float = 0.4, max_tokens: int = 6000) -> str:
    import requests
    
    _check_api_config()
    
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
    try:
        resp = requests.post(FREELLM_API, headers=headers, json=payload, timeout=180)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', content)
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to call LLM API: {e}") from e

def save_content(filename: str, content: str):
    """Save content to the output directory."""
    filepath = OUTPUT_DIR / filename
    filepath.write_text(content, encoding='utf-8')
    print(f"  ✓ Saved {filepath}")

writing_items = [
    {
        'id': 'writing-sec411-book',
        'title': 'SANS SEC411: Managing AI Cybersecurity Risk — Official Course Book',
        'slug': 'sec411-book',
        'type': 'book',
        'summary': 'Definitive 607-page hardcover covering LLM internals, prompt injection taxonomy, RAG poisoning, agentic system guardrails, MCP security, and defense engineering. Includes 136 lab tasks and 20+ defense scripts.',
        'publishedDate': '2024',
        'tags': ['SEC411', 'AI Security', 'SANS', 'LLM Security'],
        'readingTimeMinutes': 1200,
        'featured': True,
    },
    {
        'id': 'writing-mitre-atlas-llm',
        'title': 'Mapping MITRE ATLAS to LLM Application Threat Models',
        'slug': 'mitre-atlas-llm-threat-modeling',
        'type': 'whitepaper',
        'summary': 'Technical whitepaper demonstrating how to apply MITRE ATLAS techniques to real-world LLM-integrated applications. Includes STRIDE mapping, attack trees, and mitigation patterns for RAG, agents, and tool use.',
        'publishedDate': '2024',
        'tags': ['MITRE ATLAS', 'Threat Modeling', 'LLM Security', 'STRIDE'],
        'readingTimeMinutes': 45,
        'link': 'https://github.com/ZeroXSHDW/mitre-atlas-llm-threat-modeling',
        'featured': True,
    },
    {
        'id': 'writing-prompt-injection-defense',
        'title': "Prompt Injection Defense Patterns: A Practitioner's Guide",
        'slug': 'prompt-injection-defense-patterns',
        'type': 'guide',
        'summary': 'Comprehensive guide to detecting and mitigating prompt injection attacks. Covers instruction hierarchy, delimiter strategies, semantic firewalls, and guardrail validation. Includes production-ready Python implementations.',
        'publishedDate': '2024',
        'tags': ['Prompt Injection', 'Defense', 'Python', 'SEC411'],
        'readingTimeMinutes': 30,
        'link': 'https://github.com/ZeroXSHDW/prompt-injection-defense',
        'featured': False,
    },
    {
        'id': 'writing-rag-poisoning',
        'title': 'RAG Poisoning: Attack Vectors and Detection Strategies',
        'slug': 'rag-poisoning-attacks-detection',
        'type': 'research',
        'summary': 'Deep dive into retrieval-augmented generation poisoning attacks. Analyzes embedding space manipulation, context injection, and adversarial document crafting. Presents detection via semantic similarity monitoring.',
        'publishedDate': '2024',
        'tags': ['RAG Security', 'Adversarial ML', 'Embedding Security'],
        'readingTimeMinutes': 25,
        'featured': False,
    },
    {
        'id': 'writing-agentic-guardrails',
        'title': 'Guardrails for Agentic AI Systems: Architecture Patterns',
        'slug': 'agentic-ai-guardrails-architecture',
        'type': 'article',
        'summary': 'Architectural patterns for securing agentic AI systems using Model Context Protocol (MCP). Covers tool validation, permission boundaries, audit logging, and human-in-the-loop checkpoints.',
        'publishedDate': '2024',
        'tags': ['Agentic AI', 'MCP', 'Guardrails', 'Architecture'],
        'readingTimeMinutes': 20,
        'featured': False,
    },
]

def generate_blog_markdown(topic: Dict) -> str:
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
                reading_time = item.get('readingTimeMinutes', 30)
                if reading_time >= 60:
                    hours = reading_time // 60
                    minutes = reading_time % 60
                    if minutes == 0:
                        reading_time_str = f"~{hours} hours"
                    else:
                        reading_time_str = f"~{hours}h {minutes}m"
                else:
                    reading_time_str = f"{reading_time} min"
                
                frontmatter = f"""---
title: "{item['title']}"
date: "{item['publishedDate']}"
tags: {json.dumps(item['tags'])}
description: "{item['summary'][:150]}..."
readingTime: "{reading_time_str}"
---

"""
                md = frontmatter + md
            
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