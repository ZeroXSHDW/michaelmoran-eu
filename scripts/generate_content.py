#!/usr/bin/env python3
"""
Generate AI-enhanced content for michaelmoran.eu using freellmapi.

Consolidated script that handles:
- Blog posts from writing portfolio
- Case study deep-dives
- Speaking abstracts and proposals
- SEO-optimized content

Usage:
    FREELLM_API=<url> FREELLM_KEY=<key> python scripts/generate_content.py

Or import the functions from another module.
"""

import json
import os
import re
import sys
import requests  # Added for API calls - needed for mocking in tests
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


def extract_json(content: str) -> dict:
    """Extract JSON from LLM response, trying multiple formats.
    
    Handles various edge cases:
    - Control characters in response
    - JSON wrapped in markdown code blocks
    - Partial JSON with extra text before/after
    - Nested JSON objects
    """
    # First, clean any control characters that might break JSON parsing
    content = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', content)
    
    # Try parsing the full content as JSON first (fastest path)
    try:
        result = json.loads(content.strip())
        if isinstance(result, dict):
            return result
    except json.JSONDecodeError:
        pass

    # Try extracting JSON from ``` ... ``` code blocks (with optional json label)
    # Using non-greedy match with DOTALL to handle multiline JSON
    m = re.search(r'```(?:json)?\s*(\{.*?})\s*```', content, re.DOTALL)
    if m:
        try:
            result = json.loads(m.group(1))
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            pass

    # Try extracting JSON arrays (some responses return arrays)
    m = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', content, re.DOTALL)
    if m:
        try:
            result = json.loads(m.group(1))
            if isinstance(result, (dict, list)):
                if isinstance(result, dict):
                    return result
                # Convert list to dict if needed
                return {'items': result}
        except json.JSONDecodeError:
            pass

    # Try extracting the first valid JSON object using balanced brace matching
    start = content.find('{')
    if start >= 0:
        search_start = start
        brace_count = 0
        in_string = False
        escape_next = False
        start_idx = start  # Initialize to handle edge cases
        
        for i in range(search_start, len(content)):
            char = content[i]
            
            if escape_next:
                escape_next = False
                continue
            if char == '\\' and in_string:
                escape_next = True
                continue
                
            if char == '"' and not escape_next:
                in_string = not in_string
                continue
                
            if in_string:
                continue
                
            if char == '{':
                if brace_count == 0:
                    start_idx = i
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    candidate = content[start_idx:i + 1]
                    try:
                        result = json.loads(candidate)
                        if isinstance(result, dict):
                            return result
                    except json.JSONDecodeError:
                        pass
                    break
        
        # If we didn't find a valid JSON object, try to find a simple one
        if brace_count != 0:
            # Try one more approach: find any {...} that's valid JSON
            for match in re.finditer(r'\{[^{}]*\}', content):
                try:
                    result = json.loads(match.group())
                    if isinstance(result, dict):
                        return result
                except json.JSONDecodeError:
                    continue

    raise ValueError('No JSON found')


def save_content(filename: str, content: str):
    """Save content to the output directory."""
    filepath = OUTPUT_DIR / filename
    filepath.write_text(content, encoding='utf-8')
    print(f"  ✓ Saved {filepath}")


# Portfolio data (extracted from content.ts)
portfolio = {
    'writing': [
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
    ],
    'caseStudies': [
        {
            'id': 'case-ai-security-audit',
            'title': 'AI/ML Security Audit for Financial Services Firm',
            'slug': 'ai-security-audit-financial',
            'client': 'Major European Bank (anonymized)',
            'sector': 'Financial Services',
            'period': 'Q1 2024',
            'challenge': 'Assess security posture of LLM-integrated customer support platform handling PII and financial data. Identify prompt injection, data exfiltration, and model extraction risks.',
            'approach': 'Applied MITRE ATLAS framework for AI threat modeling. Conducted red team exercises simulating adversarial prompts, RAG poisoning, and agentic tool misuse. Built custom evaluation harness for guardrail effectiveness testing.',
            'outcome': 'Discovered 17 critical/high vulnerabilities including 3 zero-day prompt injection chains. Delivered prioritized remediation roadmap with code-level fixes. Client implemented all P0 fixes within 2 weeks.',
            'metrics': [
                '17 vulnerabilities (3 critical, 7 high, 7 medium)',
                '94% guardrail bypass rate pre-fix → 0% post-fix',
                '2-week remediation for all P0 findings',
            ],
            'tags': ['LLM Security', 'MITRE ATLAS', 'Red Teaming', 'Financial Services'],
            'confidentiality': 'anonymized',
            'featured': True,
        },
        {
            'id': 'case-sec411-materials',
            'title': 'SANS SEC411 Course Materials Development',
            'slug': 'sec411-materials-development',
            'client': 'ZeroDev LLC / SANS Institute',
            'sector': 'Security Training',
            'period': '2024–Present',
            'challenge': 'Create definitive study materials for SANS SEC411: Managing AI Cybersecurity Risk — a new course with no existing comprehensive resources. Must cover LLM internals, attack taxonomy, defense engineering, and agentic system security.',
            'approach': 'Built 607-page hardcover book from primary sources. Developed 136 verified lab tasks across 5 environments. Created 20+ autonomous defense scripts. Built interactive exam simulator and cyber defense console. Multi-model consensus audit for technical accuracy.',
            'outcome': 'Published Amazon KDP hardcover (€150 retail). All 136/136 labs verified. 100/100 multi-model consensus score. Materials adopted by SANS for official course delivery.',
            'metrics': [
                '607-page print-ready hardcover',
                '136/136 lab tasks verified',
                '20+ production-grade Python scripts',
                '100/100 consensus audit score',
            ],
            'tags': ['SEC411', 'AI Security', 'Curriculum Development', 'SANS'],
            'confidentiality': 'public',
            'link': 'https://github.com/ZeroXSHDW/SEC411-Managing-AI-Cybersecurity-Risk',
            'featured': True,
        },
        {
            'id': 'case-cognirise',
            'title': 'CogniRise Healing Realms — Trauma-Informed 3D Web App',
            'slug': 'cognirise-healing-realms',
            'client': 'CogniRise',
            'sector': 'HealthTech / Mental Health',
            'period': '2023–Present',
            'challenge': 'Build browser-based, local-first therapeutic 3D web app for domestic violence survivors. Requirements: zero backend, encrypted export, safety controls (quick exit, panic mode), WCAG 2.2 AA, WebGL 3D realms with therapeutic soundscapes.',
            'approach': 'Next.js 16 static export to Cloudflare Pages. Three.js realms with custom shaders. IndexedDB for local-first storage with encrypted export/import. Web Audio API for real-time soundscape generation. Comprehensive safety controls with stealth mode.',
            'outcome': '11 fullscreen 3D realms deployed. Zero backend architecture. 60fps on mobile devices. WCAG 2.2 AA compliant. Deployed on Cloudflare Pages with edge workers.',
            'metrics': [
                '11 fullscreen 3D realms with WebGL shaders',
                'Zero backend / local-first architecture',
                '60fps on mobile devices',
                'WCAG 2.2 AA compliant',
            ],
            'tags': ['Next.js', 'Three.js', 'HealthTech', 'Trauma-Informed', 'Local-First', 'WebGL'],
            'confidentiality': 'public',
            'link': 'https://cognirise.org',
            'featured': True,
        },
    ],
    'speaking': [
        {
            'id': 'speaking-sec411-launch',
            'title': 'Launching SEC411: Managing AI Cybersecurity Risk',
            'event': 'SANS Institute Course Launch',
            'eventUrl': 'https://sans.org',
            'date': '2024-09-15',
            'location': 'Virtual / Global',
            'type': 'keynote',
            'audience': '3,000+ security professionals',
            'slidesUrl': 'https://github.com/ZeroXSHDW/sec411-launch-slides',
            'tags': ['SEC411', 'AI Security', 'SANS', 'Course Launch'],
            'featured': True,
        },
        {
            'id': 'speaking-llm-threat-modeling',
            'title': 'Threat Modeling LLM Applications with MITRE ATLAS',
            'event': 'BSides Dublin 2024',
            'eventUrl': 'https://bsidesdublin.ie',
            'date': '2024-06-22',
            'location': 'Dublin, Ireland',
            'type': 'talk',
            'audience': '200+ practitioners',
            'slidesUrl': 'https://github.com/ZeroXSHDW/bsides-dublin-2024-slides',
            'videoUrl': 'https://youtube.com/watch?v=...',
            'tags': ['MITRE ATLAS', 'Threat Modeling', 'LLM Security', 'BSides'],
            'featured': True,
        },
        {
            'id': 'speaking-prompt-injection-workshop',
            'title': 'Hands-On: Prompt Injection Attack & Defense',
            'event': 'OWASP Ireland Chapter Meeting',
            'eventUrl': 'https://owasp.org/www-chapter-ireland/',
            'date': '2024-03-14',
            'location': 'Dublin, Ireland',
            'type': 'workshop',
            'audience': '50 developers & security engineers',
            'slidesUrl': 'https://github.com/ZeroXSHDW/owasp-ireland-workshop-2024',
            'tags': ['Prompt Injection', 'Workshop', 'OWASP', 'Hands-on'],
            'featured': False,
        },
        {
            'id': 'speaking-cognirise-tech',
            'title': 'Building Trauma-Informed 3D Web Apps: CogniRise Architecture',
            'event': 'React Advanced Conference 2024',
            'eventUrl': 'https://reactadvanced.com',
            'date': '2024-10-18',
            'location': 'London, UK / Virtual',
            'type': 'talk',
            'audience': '1,500+ React developers',
            'slidesUrl': 'https://github.com/ZeroXSHDW/react-advanced-2024-cognirise',
            'videoUrl': 'https://youtube.com/watch?v=...',
            'tags': ['React', 'Next.js', 'Three.js', 'HealthTech', 'Accessibility', 'WebGL'],
            'featured': True,
        },
        {
            'id': 'speaking-ai-security-podcast',
            'title': 'AI Security in Practice: From Prompt Injection to Agentic Risk',
            'event': 'The Secure Developer Podcast',
            'eventUrl': 'https://thesecuredeveloper.com',
            'date': '2024-11-05',
            'location': 'Virtual',
            'type': 'podcast',
            'audience': 'Global listeners',
            'videoUrl': 'https://thesecuredeveloper.com/episodes/michael-moran',
            'tags': ['AI Security', 'Podcast', 'Prompt Injection', 'Agentic AI', 'LLM Security'],
            'featured': False,
        },
    ],
    'hero': {
        'name': 'Michael Moran',
        'title': 'Cyber Security Professional',
        'valueProposition': 'Securing AI systems, building resilient architectures, and teaching defensive cyber operations.',
    },
    'profile': {
        'headline': '15+ years securing critical infrastructure and emerging technologies',
        'body': 'I specialize in AI/ML model security, threat modeling for LLM applications, and building defense-in-depth architectures. My work spans government, financial services, and critical infrastructure sectors. I\'m the author of the definitive SANS SEC411: Managing AI Cybersecurity Risk study materials and maintain several open-source security tools.',
        'location': 'Dublin, Ireland / Remote',
        'availability': 'Open to consulting engagements and speaking opportunities',
    },
    'capabilities': [
        {'number': 1, 'title': 'AI/ML Security', 'description': 'Prompt injection defense, RAG poisoning prevention, model extraction mitigation, agentic system guardrails', 'icon': 'shield-alert', 'tags': ['OWASP LLM Top 10', 'SEC411', 'MCP Security']},
        {'number': 2, 'title': 'Threat Modeling & Architecture', 'description': 'STRIDE, PASTA, MITRE ATLAS mapping for AI systems. Secure design reviews for LLM-integrated applications.', 'icon': 'git-branch', 'tags': ['STRIDE', 'PASTA', 'MITRE ATLAS']},
        {'number': 3, 'title': 'Secure Development', 'description': 'DevSecOps pipelines, SAST/DAST/IAST integration, supply chain security (SLSA, Sigstore), policy as code', 'icon': 'code', 'tags': ['DevSecOps', 'SLSA', 'Sigstore']},
        {'number': 4, 'title': 'Incident Response & Forensics', 'description': 'SANS 6-step IR, memory forensics, log analysis, threat hunting, playbook automation', 'icon': 'search', 'tags': ['DFIR', 'Threat Hunting', 'Playbooks']},
        {'number': 5, 'title': 'Security Training & Mentorship', 'description': 'Custom workshops, SEC411 instruction, secure coding bootcamps, purple team exercises', 'icon': 'graduation-cap', 'tags': ['Training', 'Mentoring', 'Workshops']},
        {'number': 6, 'title': 'Compliance & Governance', 'description': 'NIST AI RMF, ISO 42001, GDPR, SOC 2, DORA. Policy frameworks for AI governance', 'icon': 'file-check', 'tags': ['NIST AI RMF', 'ISO 42001', 'GDPR']},
    ],
}


# =============================================================================
# BLOG POST GENERATION
# =============================================================================

def _escape_yaml_string(value: str) -> str:
    r"""Escape a string for YAML double-quoted scalar.
    
    Handles special characters that need escaping in YAML:
    - Backslash (\) -> \\\\
    - Double quote (") -> \"
    - Newline (\n) -> \n
    - Tab (\t) -> \t
    """
    if not value:
        return '""'
    # Escape backslashes first, then quotes, then newlines/tabs
    escaped = value.replace('\\', '\\\\')
    escaped = escaped.replace('"', '\\"')
    escaped = escaped.replace('\n', '\\n')
    escaped = escaped.replace('\t', '\\t')
    return f'"{escaped}"'


def writing_to_frontmatter(item: Dict) -> str:
    """Generate frontmatter for a writing item, converting readingTimeMinutes to readingTime."""
    reading_time_minutes = item.get('readingTimeMinutes', 30)

    # Convert minutes to human-readable format
    if reading_time_minutes >= 60:
        hours = reading_time_minutes // 60
        minutes = reading_time_minutes % 60
        if minutes == 0:
            reading_time_str = f"~{hours} hours"
        else:
            reading_time_str = f"~{hours}h {minutes}m"
    else:
        reading_time_str = f"{reading_time_minutes} min"

    # Build tags as YAML array
    tags = item.get('tags', [])
    tags_yaml = json.dumps(tags)

    frontmatter = f"""---
title: {_escape_yaml_string(item.get('title', 'Untitled'))}
date: "{item.get('publishedDate', '2024-01-01')}"
tags: {tags_yaml}
description: {_escape_yaml_string(item.get('summary', '')[:150])}
readingTime: "{reading_time_str}"
---
"""

    return frontmatter


def generate_blog_post(topic: Dict, portfolio_data: Dict) -> Dict:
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

    result = call_freellm(prompt, temperature=0.5, max_tokens=8000)
    return extract_json(result)


def generate_case_study_deep_dive(case: Dict) -> Dict:
    """Generate an expanded case study deep-dive."""
    prompt = f"""You are Michael Moran writing an expanded case study deep-dive for your portfolio.

CASE STUDY: {case.get('title', '')}
CLIENT: {case.get('client', '')}
SECTOR: {case.get('sector', '')}
PERIOD: {case.get('period', '')}
CHALLENGE: {case.get('challenge', '')}
APPROACH: {case.get('approach', '')}
OUTCOME: {case.get('outcome', '')}
METRICS: {json.dumps(case.get('metrics', []))}
TAGS: {', '.join(case.get('tags', []))}

Write a comprehensive case study deep-dive (~2000-3000 words) with:

1. **Executive Summary** - 2-3 paragraph overview
2. **Client Context** - anonymized but specific sector/size
3. **The Challenge** - technical and business problem
4. **Threat Model & Methodology** - frameworks used (MITRE ATLAS, STRIDE, etc.)
5. **Technical Approach** - step-by-step with specifics
6. **Key Findings** - vulnerabilities discovered with CVSS/impact
7. **Remediation Strategy** - prioritized, with code-level guidance
8. **Results & Metrics** - quantifiable outcomes
9. **Lessons Learned** - what worked, what didn't
10. **Applicability** - how this applies to other organizations
11. **Artifacts** - references to tools/scripts created

OUTPUT as JSON with keys: title, slug, executive_summary, client_context, challenge, methodology, technical_approach, key_findings, remediation, results, lessons, applicability, artifacts, tags, reading_time_minutes"""

    result = call_freellm(prompt, temperature=0.4, max_tokens=8000)
    return extract_json(result)


def generate_speaking_abstract(speaking: Dict) -> Dict:
    """Generate a polished speaking abstract and proposal."""
    prompt = f"""You are Michael Moran creating a conference speaking proposal/abstract.

TALK: {speaking.get('title', '')}
EVENT: {speaking.get('event', '')}
TYPE: {speaking.get('type', 'talk')}
AUDIENCE: {speaking.get('audience', '')}
DATE: {speaking.get('date', '')}
LOCATION: {speaking.get('location', '')}
TAGS: {', '.join(speaking.get('tags', []))}

Create a comprehensive speaking package:

1. **Abstract** (300 words max) - conference submission ready
2. **Elevator Pitch** (50 words) - for event marketing
3. **Learning Objectives** - 3-4 measurable outcomes
4. **Target Audience** - specific roles/levels
5. **Prerequisites** - what attendees should know
6. **Outline with Timing** - detailed 45-60 min breakdown
7. **Key Takeaways** - 3-5 actionable items
8. **Speaker Bio** - 100 words tailored to this topic
9. **Previous Speaking** - relevant experience
10. **Technical Requirements** - A/V, live demo needs

OUTPUT as JSON with keys: abstract, elevator_pitch, learning_objectives, target_audience, prerequisites, outline, key_takeaways, speaker_bio, previous_experience, technical_requirements, tags"""

    result = call_freellm(prompt, temperature=0.4, max_tokens=5000)
    return extract_json(result)


def generate_seo_content(portfolio_data: Dict) -> Dict:
    """Generate SEO-optimized content for key pages."""
    prompt = f"""Generate SEO-optimized content for michaelmoran.eu key pages.

PORTFOLIO DATA:
- Name: Michael Moran
- Title: Cyber Security Professional
- Specialties: AI/ML Security, Threat Modeling, Secure Architecture, Incident Response
- Key Projects: SEC411 Materials, CogniRise, MITRE ATLAS LLM Threat Modeling
- Certifications: GSEC, GCIH, GPEN, AWS Security Specialty, NIST AI RMF, ISO 42001
- Location: Dublin, Ireland / Remote
- Availability: Consulting & Speaking

Generate for these pages:

1. **Homepage Hero SEO** - H1, subheadline, 3 key value props with keywords
2. **About Page** - 500-word professional bio with keyword integration
3. **Services Page** - 6 service offerings with titles, descriptions, keywords
4. **Case Studies Index** - Intro copy with keywords
5. **Speaking Page** - Intro with event types, keywords
6. **Blog Index** - Category descriptions with keywords
7. **Meta Tags** - title, description, OG tags for each page
8. **Schema.org JSON-LD** - Person, ProfessionalService, WebSite schemas

TARGET KEYWORDS: AI security consultant, LLM threat modeling, prompt injection defense, MITRE ATLAS, SANS SEC411 instructor, secure architecture review, incident response consultant, NIST AI RMF implementation

OUTPUT as JSON with keys for each page section"""

    result = call_freellm(prompt, temperature=0.4, max_tokens=8000)
    return extract_json(result)


# =============================================================================
# MAIN GENERATION
# =============================================================================

def main():
    """Main entry point for content generation."""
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
            # Ensure required fields are present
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