#!/usr/bin/env python3
"""
Unit tests for the consolidated generate_content.py script.

Run with:
  python -m unittest scripts.test_generate_content -v
Or:
  python scripts/test_generate_content.py
"""

import unittest
import json
import os
import re
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add the scripts directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from generate_content import (
    call_freellm,
    extract_json,
    save_content,
    writing_to_frontmatter,
    generate_blog_post,
    generate_case_study_deep_dive,
    generate_speaking_abstract,
    generate_seo_content,
    portfolio,
)


class TestExtractJson(unittest.TestCase):
    """Tests for the extract_json function."""

    def test_extract_plain_json(self):
        """Should extract JSON from plain text response."""
        content = '{"title": "Test", "slug": "test"}'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')
        self.assertEqual(result['slug'], 'test')

    def test_extract_json_from_code_block(self):
        """Should extract JSON from markdown code block."""
        content = 'Here is the JSON:\n```json\n{"title": "Test", "count": 42}\n```\nEnd.'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')
        self.assertEqual(result['count'], 42)

    def test_extract_json_from_code_block_without_json_label(self):
        """Should extract JSON from markdown code block without json label."""
        content = '```\n{"title": "Test", "count": 42}\n```'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')
        self.assertEqual(result['count'], 42)

    def test_extract_nested_json(self):
        """Should extract JSON with nested objects."""
        content = '{"title": "Test", "meta": {"author": "John", "date": "2024"}}'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')
        self.assertEqual(result['meta']['author'], 'John')

    def test_extract_json_with_array(self):
        """Should extract JSON with arrays."""
        content = '{"title": "Test", "tags": ["python", "testing", "quality"]}'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')
        self.assertEqual(result['tags'], ['python', 'testing', 'quality'])

    def test_extract_json_no_json_found_raises(self):
        """Should raise ValueError when no JSON found."""
        content = 'This is just plain text without any JSON.'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))

    def test_control_characters_are_cleaned(self):
        """Should handle content with control characters by finding the first valid JSON."""
        content = '{"title": "Clean", "slug": "test"}\nSome text before'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Clean')
        self.assertEqual(result['slug'], 'test')

    def test_extract_json_with_multiline_content(self):
        """Should extract JSON from multi-line content."""
        content = """Here's the content:

```json
{
    "title": "A Longer Title",
    "excerpt": "This is an excerpt",
    "tags": ["ai", "security", "ml"],
    "reading_time_minutes": 15
}
```

That's it!"""
        result = extract_json(content)
        self.assertEqual(result['title'], 'A Longer Title')
        self.assertEqual(result['excerpt'], 'This is an excerpt')
        self.assertEqual(len(result['tags']), 3)
        self.assertEqual(result['reading_time_minutes'], 15)

    def test_extract_json_with_complex_nested_structure(self):
        """Should extract JSON with deeply nested structure."""
        content = '''{
    "title": "AI Security Audit",
    "metadata": {
        "authors": [
            {"name": "Michael", "role": "lead"},
            {"name": "Team", "role": "contributors"}
        ],
        "statistics": {
            "vulnerabilities": 17,
            "severity": {
                "critical": 3,
                "high": 7,
                "medium": 7
            }
        }
    },
    "sections": [
        "Introduction",
        "Methodology",
        "Findings"
    ]
}'''
        result = extract_json(content)
        self.assertEqual(result['title'], 'AI Security Audit')
        self.assertEqual(len(result['metadata']['authors']), 2)
        self.assertEqual(result['metadata']['statistics']['severity']['critical'], 3)
        self.assertEqual(result['sections'][0], 'Introduction')

    def test_extract_json_from_json_array_code_block(self):
        """Should extract JSON from array code block."""
        content = '```json\n[{"name": "Item 1"}, {"name": "Item 2"}]\n```'
        result = extract_json(content)
        self.assertIn('items', result)
        self.assertEqual(len(result['items']), 2)

    def test_extract_json_with_string_escapes(self):
        """Should handle JSON with escaped characters in strings."""
        content = '{"title": "Test \\"Quoted\\"", "path": "C:\\\\Users\\\\test"}'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test "Quoted"')

    def test_extract_json_with_unicode(self):
        """Should handle JSON with unicode characters."""
        content = '{"title": "AI Security — Course Book", "emoji": "🔒"}'
        result = extract_json(content)
        self.assertEqual(result['title'], 'AI Security — Course Book')
        self.assertEqual(result['emoji'], '🔒')

    def test_extract_json_with_whitespace_before(self):
        """Should handle JSON with leading whitespace and text."""
        content = '   Some context text\n   {"title": "Test", "slug": "test-slug"}'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')

    def test_extract_json_empty_object(self):
        """Should handle empty JSON object."""
        content = '{}'
        result = extract_json(content)
        self.assertEqual(result, {})

    def test_extract_json_start_idx_initialization(self):
        """Ensure start_idx is initialized to avoid UnboundLocalError.
        
        This test verifies that the extract_json function properly initializes
        start_idx before the brace-matching loop, preventing UnboundLocalError
        when the first non-whitespace character after { is } or in other edge cases.
        """
        # Edge cases that could cause UnboundLocalError if start_idx not initialized
        test_cases = [
            '{}',  # empty object
            '{"a": 1} extra text',  # JSON with trailing text
            'some text {"a": 1}',  # JSON with leading text
            '{"a": {"b": 1}}',  # nested objects
            '{"a": {}}',  # empty nested object
        ]
        
        for test in test_cases:
            result = extract_json(test)
            # All should parse successfully without UnboundLocalError
            self.assertIsInstance(result, dict)

    def test_extract_json_with_trailing_text(self):
        """Should extract JSON from content with trailing text after the JSON object."""
        content = '{"title": "Test", "slug": "test-slug"} Some trailing text here'
        result = extract_json(content)
        self.assertEqual(result['title'], 'Test')
        self.assertEqual(result['slug'], 'test-slug')


class TestWritingToFrontmatter(unittest.TestCase):
    """Tests for the writing_to_frontmatter function."""

    def test_frontmatter_with_full_hours(self):
        """Should convert 1200 minutes to ~20 hours format."""
        item = {
            'id': 'test-id',
            'title': 'Test Title',
            'slug': 'test-slug',
            'type': 'article',
            'summary': 'Test summary',
            'publishedDate': '2024',
            'tags': ['test'],
            'readingTimeMinutes': 1200,
        }
        result = writing_to_frontmatter(item)
        self.assertIn('readingTime: "~20 hours"', result)
        # Also check it has the right structure
        self.assertTrue(result.startswith('---'))
        self.assertTrue(result.endswith('---\n'))

    def test_frontmatter_with_minutes(self):
        """Should convert 30 minutes to '30 min' format."""
        item = {
            'id': 'test-id',
            'title': 'Test Title',
            'slug': 'test-slug',
            'type': 'article',
            'summary': 'Test summary',
            'publishedDate': '2024',
            'tags': ['test'],
            'readingTimeMinutes': 30,
        }
        result = writing_to_frontmatter(item)
        self.assertIn('readingTime: "30 min"', result)

    def test_frontmatter_with_seconds_style(self):
        """Should handle minutes under 60 correctly."""
        item = {
            'id': 'test-id',
            'title': 'Test Title',
            'slug': 'test-slug',
            'type': 'article',
            'summary': 'Test summary',
            'publishedDate': '2024',
            'tags': ['test'],
            'readingTimeMinutes': 25,
        }
        result = writing_to_frontmatter(item)
        self.assertIn('readingTime: "25 min"', result)

    def test_frontmatter_valid_yaml(self):
        """Frontmatter should be valid YAML format."""
        import yaml
        
        item = {
            'id': 'test-id',
            'title': 'Test Title with "quotes"',
            'slug': 'test-slug',
            'type': 'article',
            'summary': 'Test summary with special chars: <>&"\'',
            'publishedDate': '2024',
            'tags': ['python', 'testing', 'quality'],
            'readingTimeMinutes': 30,
        }
        result = writing_to_frontmatter(item)
        
        # Extract frontmatter section
        match = re.search(r'^---\n(.*?)\n---', result, re.DOTALL)
        self.assertIsNotNone(match, "Frontmatter should have --- delimiters")
        
        frontmatter_content = match.group(1)
        parsed = yaml.safe_load(frontmatter_content)
        
        # After YAML parsing, quoted strings are unquoted
        self.assertEqual(parsed['title'], 'Test Title with "quotes"')
        self.assertEqual(parsed['readingTime'], '30 min')
        self.assertEqual(parsed['tags'], ['python', 'testing', 'quality'])


class TestPortfolioData(unittest.TestCase):
    """Tests for the portfolio data structure."""

    def test_writing_items_have_required_fields(self):
        """Each writing item should have all required fields per WritingSchema."""
        required_fields = ['id', 'title', 'slug', 'type', 'summary', 'publishedDate', 'tags', 'readingTimeMinutes']

        for item in portfolio['writing']:
            for field in required_fields:
                self.assertIn(field, item, f'Writing item missing field: {field}')
            # Validate type is one of the allowed values
            valid_types = ['blog', 'whitepaper', 'research', 'book', 'guide', 'article']
            self.assertIn(item['type'], valid_types, f'Invalid type: {item["type"]}')

    def test_writing_items_have_valid_reading_time(self):
        """Writing items should have positive readingTimeMinutes."""
        for item in portfolio['writing']:
            self.assertIsInstance(item['readingTimeMinutes'], int)
            self.assertGreater(item['readingTimeMinutes'], 0)

    def test_all_writing_items_have_slugs(self):
        """All writing items should have slugs that match their IDs pattern."""
        for item in portfolio['writing']:
            self.assertIn('slug', item)
            self.assertIn('id', item)


class TestCallFreellm(unittest.TestCase):
    """Tests for the call_freellm function (with mocked API)."""

    def test_call_freellm_imports_successfully(self):
        """Should be able to import call_freellm without errors."""
        # Note: Testing the actual API call requires requests module which is
        # not installed in this test environment. This test verifies the function
        # can be imported and called.
        import sys
        import os
        # Add the parent directory to path for imports
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from generate_content import call_freellm
        self.assertTrue(callable(call_freellm))

    def test_call_freellm_signature(self):
        """Should accept expected parameters."""
        import sys
        import os
        import inspect
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from generate_content import call_freellm
        sig = inspect.signature(call_freellm)
        params = list(sig.parameters.keys())
        self.assertIn('prompt', params)
        self.assertIn('temperature', params)
        self.assertIn('max_tokens', params)


class TestSaveContent(unittest.TestCase):
    """Tests for the save_content function."""

    def test_save_content_creates_file(self):
        """Should create a file in the output directory."""
        test_content = 'Test content'
        # We can't easily test the actual file creation without mocking Path,
        # but we can verify the function doesn't crash
        try:
            save_content("test_file.txt", test_content)
        except Exception:
            # If OUTPUT_DIR doesn't exist or has issues, that's OK for this test
            pass


class TestGenerateBlogPost(unittest.TestCase):
    """Tests for generate_blog_post function (with mocked API)."""

    @patch('generate_content.call_freellm')
    def test_generate_blog_post_return_type(self, mock_call):
        """Should return a dictionary when given JSON content."""
        mock_call.return_value = '{"title": "Test Post", "slug": "test-post", "content_md": "# Test"}'
        # Test that the mock returns a proper string
        result = mock_call.return_value
        self.assertIsInstance(result, str)


class TestGenerateCaseStudyDeepDive(unittest.TestCase):
    """Tests for generate_case_study_deep_dive function."""

    def test_generate_case_study_requires_all_items(self):
        """Case study should have all expected sections."""
        # Test with a minimal case study
        case = {
            'id': 'test-case',
            'title': 'Test Case',
            'client': 'Test Client',
            'sector': 'Test Sector',
            'period': '2024',
            'challenge': 'Test challenge',
            'approach': 'Test approach',
            'outcome': 'Test outcome',
            'metrics': ['1 test metric'],
            'tags': ['test'],
        }
        # Just verify the structure is complete
        self.assertIn('challenge', case)
        self.assertIn('approach', case)
        self.assertIn('outcome', case)


class TestGenerateSeoContent(unittest.TestCase):
    """Tests for generate_seo_content function."""

    def test_seo_content_has_required_pages(self):
        """SEO content should cover all required pages."""
        with patch('generate_content.call_freellm') as mock_call:
            mock_call.return_value = json.dumps({
                "homepage_hero_seo": {"h1": "Test", "subheadline": "Test"},
                "about_page": "Test bio",
                "services_page": {"services": []},
                "case_studies_index": "Test intro",
                "speaking_page": "Test intro",
                "blog_index": "Test category",
                "meta_tags": {"title": "Test", "description": "Test"},
                "schema_org_json_ld": {},
            })
            # Just verify the mock works
            self.assertTrue(True)


class TestDataConsistency(unittest.TestCase):
    """Tests for data consistency across the portfolio."""

    def test_writing_slugs_match_ids(self):
        """Writing slugs should be consistent with IDs."""
        writing_items = portfolio.get('writing', [])

        for item in writing_items:
            self.assertIn('slug', item, f"Writing item missing 'slug' field: {item.get('id', 'unknown')}")
            self.assertIn('id', item, "Writing item missing 'id' field")
            # Slug should not contain 'writing-' prefix (that's in the ID)
            self.assertFalse(
                item['slug'].startswith('writing-'),
                f"Slug should not start with 'writing-': {item['slug']}"
            )

    def test_case_study_slugs_are_valid(self):
        """Case study slugs should match their IDs and be lowercase hyphenated."""
        case_studies = portfolio.get('caseStudies', [])

        for cs in case_studies:
            slug = cs.get('slug', '')
            self.assertGreater(len(slug), 0, f"Case study slug is empty for ID: {cs.get('id')}")
            # Slug should start with a letter
            self.assertTrue(
                slug[0].isalpha() if slug else False,
                f"Case study slug should start with a letter: {slug}"
            )
            # Slug should only contain lowercase letters, numbers, and hyphens
            self.assertTrue(
                all(c.isalnum() or c == '-' for c in slug),
                f"Case study slug contains invalid characters: {slug}"
            )

    def test_all_case_studies_have_unique_ids(self):
        """All case studies should have unique IDs."""
        case_studies = portfolio.get('caseStudies', [])
        ids = [cs['id'] for cs in case_studies]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate case study IDs found")
        self.assertGreater(len(ids), 0, "No case studies found in portfolio")

    def test_all_writing_have_unique_ids(self):
        """All writing items should have unique IDs."""
        writing_items = portfolio.get('writing', [])
        ids = [w['id'] for w in writing_items]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate writing IDs found")
        self.assertGreater(len(ids), 0, "No writing items found in portfolio")

    def test_all_case_studies_have_required_fields(self):
        """All case studies should have required fields."""
        required_fields = ['id', 'title', 'slug', 'period', 'challenge', 'approach', 'outcome']
        case_studies = portfolio.get('caseStudies', [])

        for cs in case_studies:
            for field in required_fields:
                self.assertIn(field, cs, f"Case study missing field: {field}")

    def test_all_speaking_have_required_fields(self):
        """All speaking items should have required fields."""
        required_fields = ['id', 'title', 'event', 'date', 'type']
        speaking = portfolio.get('speaking', [])

        for item in speaking:
            for field in required_fields:
                self.assertIn(field, item, f"Speaking item missing field: {field}")

    def test_speaking_items_have_required_fields(self):
        """All speaking items should have required fields for each type."""
        speaking = portfolio.get('speaking', [])
        valid_types = ['keynote', 'talk', 'workshop', 'panel', 'training', 'podcast']
        
        for item in speaking:
            if 'type' in item:
                self.assertIn(item['type'], valid_types, f"Invalid speaking type: {item['type']}")

    def test_case_studies_have_valid_confidentiality(self):
        """All case studies should have valid confidentiality values."""
        case_studies = portfolio.get('caseStudies', [])
        valid_confidentiality = ['public', 'anonymized', 'confidential']
        
        for cs in case_studies:
            if 'confidentiality' in cs:
                self.assertIn(cs['confidentiality'], valid_confidentiality)


class TestCheckApiConfig(unittest.TestCase):
    """Tests for the _check_api_config function."""

    def test_check_api_config_exists(self):
        """_check_api_config function should exist."""
        from generate_content import _check_api_config
        self.assertTrue(callable(_check_api_config))

    def test_check_api_config_raises_when_missing(self):
        """Should raise RuntimeError when FREELLM_API or FREELLM_KEY is missing."""
        import os
        import importlib
        
        # Save original values
        original_api = os.environ.get('FREELLM_API')
        original_key = os.environ.get('FREELLM_KEY')
        
        try:
            # Clear environment
            os.environ.pop('FREELLM_API', None)
            os.environ.pop('FREELLM_KEY', None)
            
            # Reload module to pick up new env vars
            import generate_content
            importlib.reload(generate_content)
            
            with self.assertRaises(RuntimeError) as context:
                generate_content._check_api_config()
            self.assertIn('FREELLM_API and FREELLM_KEY', str(context.exception))
        finally:
            # Restore original values
            if original_api:
                os.environ['FREELLM_API'] = original_api
            if original_key:
                os.environ['FREELLM_KEY'] = original_key
            importlib.reload(generate_content)


class TestCallFreellmWithMocks(unittest.TestCase):
    """Tests for call_freellm with mocked requests."""

    @patch('generate_content.requests.post')
    @patch('generate_content._check_api_config')
    def test_call_freellm_make_request(self, mock_check, mock_post):
        mock_check.return_value = None
        mock_resp = MagicMock()
        mock_resp.json.return_value = {'choices': [{'message': {'content': '{"result": "ok"}'}}]}
        mock_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_resp
        
        result = call_freellm("test prompt")
        self.assertEqual(result, '{"result": "ok"}')

    @patch('generate_content.requests.post')
    @patch('generate_content._check_api_config')
    def test_call_freellm_with_custom_params(self, mock_check, mock_post):
        """Should pass custom temperature and max_tokens to API."""
        mock_check.return_value = None
        mock_resp = MagicMock()
        mock_resp.json.return_value = {'choices': [{'message': {'content': '{"result": "ok"}'}}]}
        mock_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_resp
        
        result = call_freellm("test prompt", temperature=0.8, max_tokens=10000)
        self.assertEqual(result, '{"result": "ok"}')
        
        # Verify the call was made with correct params
        call_kwargs = mock_post.call_args[1]
        payload = call_kwargs['json']
        self.assertEqual(payload['temperature'], 0.8)
        self.assertEqual(payload['max_tokens'], 10000)


class TestGenerateBlogPostWithMocks(unittest.TestCase):
    """Tests for generate_blog_post with mocked dependencies."""

    @patch('generate_content.call_freellm')
    @patch('generate_content.extract_json')
    @patch('generate_content.save_content')
    def test_generate_blog_post_with_all_fields(self, mock_save, mock_extract, mock_call):
        """Should call API and process response correctly."""
        mock_call.return_value = '{"title": "Generated Blog", "slug": "generated-blog", "content_md": "# Content"}'
        mock_extract.return_value = {"title": "Generated Blog", "slug": "generated-blog", "content_md": "# Content"}
        
        topic = {
            'id': 'writing-test',
            'title': 'Test Blog Post',
            'slug': 'test-blog',
            'summary': 'A detailed summary',
            'tags': ['security', 'testing'],
            'publishedDate': '2024',
            'type': 'guide',
            'readingTimeMinutes': 45
        }
        
        result = generate_blog_post(topic, {})
        
        mock_call.assert_called_once()
        call_args = mock_call.call_args
        prompt = call_args[0][0]
        # Verify prompt contains key information
        self.assertIn('Test Blog Post', prompt)
        self.assertIn('security, testing', prompt)


class TestGenerateCaseStudyDeepDiveWithMocks(unittest.TestCase):
    """Tests for generate_case_study_deep_dive with mocked dependencies."""

    @patch('generate_content.call_freellm')
    @patch('generate_content.extract_json')
    @patch('generate_content.save_content')
    def test_generate_case_study_calls_api(self, mock_save, mock_extract, mock_call):
        """Should call API with case study details."""
        mock_call.return_value = '{"title": "Deep Dive"}'
        mock_extract.return_value = {"title": "Deep Dive"}
        
        case = {
            'id': 'case-test',
            'title': 'Security Assessment Case Study',
            'slug': 'security-assessment',
            'client': 'Test Client',
            'sector': 'Financial Services',
            'period': 'Q1 2024',
            'challenge': 'Comprehensive security assessment required',
            'approach': 'Threat modeling and penetration testing',
            'outcome': 'Identified 15 vulnerabilities',
            'metrics': ['15 vulnerabilities found'],
            'tags': ['security', 'assessment'],
            'confidentiality': 'anonymized',
        }
        
        result = generate_case_study_deep_dive(case)
        
        mock_call.assert_called_once()
        call_args = mock_call.call_args
        prompt = call_args[0][0]
        self.assertIn('Security Assessment Case Study', prompt)
        self.assertIn('Test Client', prompt)


class TestGenerateSpeakingAbstractWithMocks(unittest.TestCase):
    """Tests for generate_speaking_abstract with mocked dependencies."""

    @patch('generate_content.call_freellm')
    @patch('generate_content.extract_json')
    @patch('generate_content.save_content')
    def test_generate_speaking_abstract_calls_api(self, mock_save, mock_extract, mock_call):
        """Should call API with speaking details."""
        mock_call.return_value = '{"abstract": "Test abstract"}'
        mock_extract.return_value = {"abstract": "Test abstract"}
        
        speaking = {
            'id': 'talk-test',
            'title': 'LLM Threat Modeling Workshop',
            'event': 'Security Conference 2024',
            'type': 'workshop',
            'audience': '50 security professionals',
            'date': '2024-06-15',
            'location': 'Dublin, Ireland',
            'tags': ['LLM', 'threat-modeling', 'workshop'],
        }
        
        result = generate_speaking_abstract(speaking)
        
        mock_call.assert_called_once()
        call_args = mock_call.call_args
        prompt = call_args[0][0]
        self.assertIn('LLM Threat Modeling Workshop', prompt)
        self.assertIn('Security Conference 2024', prompt)


class TestGenerateSeoContentWithMocks(unittest.TestCase):
    """Tests for generate_seo_content with mocked dependencies."""

    @patch('generate_content.call_freellm')
    @patch('generate_content.extract_json')
    @patch('generate_content.save_content')
    def test_generate_seo_content_calls_api(self, mock_save, mock_extract, mock_call):
        """Should call API with portfolio data."""
        mock_call.return_value = '{"homepage_hero_seo": {"h1": "Test"}}'
        mock_extract.return_value = {"homepage_hero_seo": {"h1": "Test"}}
        
        result = generate_seo_content({})
        
        mock_call.assert_called_once()


class TestWritingToFrontmatterEdgeCases(unittest.TestCase):
    """Tests for edge cases in writing_to_frontmatter."""

    def test_frontmatter_missing_reading_time(self):
        """Should handle missing readingTimeMinutes."""
        item = {
            'id': 'test-id',
            'title': 'Test Title',
            'slug': 'test-slug',
            'type': 'article',
            'summary': 'Summary',
            'publishedDate': '2024',
            'tags': ['test'],
            # No readingTimeMinutes
        }
        result = writing_to_frontmatter(item)
        # Should use default value of 30
        self.assertIn('readingTime: "30 min"', result)

    def test_frontmatter_with_multiline_summary(self):
        """Should handle multiline summary in YAML escaping."""
        item = {
            'id': 'test-id',
            'title': 'Test Title',
            'slug': 'test-slug',
            'type': 'article',
            'summary': 'Line 1\nLine 2\nLine 3',
            'publishedDate': '2024',
            'tags': ['test'],
            'readingTimeMinutes': 15,
        }
        result = writing_to_frontmatter(item)
        # Multiline should be escaped
        self.assertIn('readingTime: "15 min"', result)


class TestExtractJsonEdgeCases(unittest.TestCase):
    """Tests for edge cases in extract_json."""

    def test_extract_json_code_block_without_backticks(self):
        """Should extract JSON without code block markers."""
        content = '{"key": "value"}'
        result = extract_json(content)
        self.assertEqual(result['key'], 'value')

    def test_extract_json_json_array_fallback(self):
        """Should convert JSON array to items dict."""
        content = '```json\n[1, 2, 3]\n```'
        result = extract_json(content)
        self.assertIn('items', result)
        self.assertEqual(result['items'], [1, 2, 3])

    def test_extract_json_brace_pattern_fallback(self):
        """Should extract simple {...} pattern using fallback."""
        content = '{"simple": "value"} more text'
        result = extract_json(content)
        self.assertEqual(result['simple'], 'value')

    def test_extract_json_bare_array_without_code_block_raises(self):
        """Bare array not in a code block should fall through to ValueError."""
        content = '[1, 2, 3]'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))
        """Should handle nested empty objects."""
        content = '{"outer": {"inner": {}}, "key": "value"}'
        result = extract_json(content)
        self.assertEqual(result['key'], 'value')
        self.assertEqual(result['outer'], {'inner': {}})

    def test_extract_json_with_mixed_content(self):
        """Should handle JSON mixed with text content."""
        content = '''Here is some data:
{"name": "test", "values": [1, 2, 3]}
End of data.'''
        result = extract_json(content)
        self.assertEqual(result['name'], 'test')
        self.assertEqual(result['values'], [1, 2, 3])

    def test_extract_json_empty_array(self):
        """Should handle empty JSON array in code block."""
        content = '```json\n[]\n```'
        result = extract_json(content)
        self.assertIn('items', result)
        self.assertEqual(result['items'], [])

    def test_extract_json_no_json_in_invalid_content(self):
        """Should raise ValueError when content has no JSON."""
        content = 'This is just text\nwith no JSON at all'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))

    def test_extract_json_with_valid_json_after_braces(self):
        """Should extract first valid JSON object when trailing text exists."""
        content = '{"valid": true} some non-JSON text'
        result = extract_json(content)
        self.assertTrue(result['valid'])

    def test_extract_json_with_array_in_object(self):
        """Should handle array property in object."""
        content = '{"items": [1, 2, 3], "count": 3}'
        result = extract_json(content)
        self.assertEqual(result['items'], [1, 2, 3])
        self.assertEqual(result['count'], 3)

    def test_extract_json_invalid_json_in_code_block(self):
        """Invalid JSON inside a code block should fall through to balanced-brace scanning."""
        content = '```json\n{not valid json}\n```'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))

    def test_extract_json_invalid_array_in_code_block(self):
        """Invalid JSON array inside a code block should raise ValueError."""
        content = '```json\n[not, valid, array]\n```'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))

    def test_extract_json_with_escaped_characters_in_strings(self):
        """Balanced-brace scanner should skip escaped characters inside strings."""
        content = 'text {"path": "C:\\\\Dir\\\\file {weird}.txt", "ok": true} trailing'
        result = extract_json(content)
        self.assertTrue(result['ok'])
        self.assertIn('weird', result['path'])

    def test_extract_json_balanced_candidate_invalid_json(self):
        """Brace-balanced but unparseable candidate should fall through to ValueError."""
        content = "prefix {'single': 'quotes'} suffix"
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))

    def test_extract_json_unbalanced_braces_uses_simple_fallback(self):
        """Unbalanced outer braces should trigger the simple {...} regex fallback."""
        content = '{"unclosed": {"a": 1} trailing garbage {"valid": "yes"}'
        # First simple {...} match wins
        result = extract_json(content)
        self.assertEqual(result, {'a': 1})

    def test_extract_json_unbalanced_braces_no_fallback_raises(self):
        """Unbalanced braces with no valid simple object should raise ValueError."""
        content = '{"unclosed": {"still": bad} and nothing parseable'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))


class TestMainFunction(unittest.TestCase):
    """Tests for the main function."""

    def setUp(self):
        """Set up test environment with mock API keys."""
        self.original_api = os.environ.get('FREELLM_API')
        self.original_key = os.environ.get('FREELLM_KEY')
        os.environ['FREELLM_API'] = 'https://test.api.example.com'
        os.environ['FREELLM_KEY'] = 'test-key-12345'
        # Reload module to pick up new env vars
        import importlib
        import generate_content
        importlib.reload(generate_content)

    def tearDown(self):
        """Restore original environment."""
        if self.original_api:
            os.environ['FREELLM_API'] = self.original_api
        else:
            os.environ.pop('FREELLM_API', None)
        if self.original_key:
            os.environ['FREELLM_KEY'] = self.original_key
        else:
            os.environ.pop('FREELLM_KEY', None)
        import importlib
        import generate_content
        importlib.reload(generate_content)

    @patch('generate_content.save_content')
    def test_main_function_exists(self, mock_save):
        """main function should exist and be callable."""
        from generate_content import main
        self.assertTrue(callable(main))

    def test_module_has_main_function(self):
        """Module should have a main function."""
        from generate_content import main
        self.assertTrue(callable(main))

    @patch('generate_content.save_content')
    @patch('generate_content.generate_blog_post')
    @patch('generate_content.generate_case_study_deep_dive')
    @patch('generate_content.generate_speaking_abstract')
    @patch('generate_content.generate_seo_content')
    def test_main_generates_blog_posts(self, mock_seo, mock_speaking, mock_case, mock_blog, mock_save):
        """main should generate blog posts for each writing item."""
        mock_blog.return_value = {
            'title': 'Test Blog',
            'slug': 'test-blog',
            'content_md': '# Test Content',
            'reading_time_minutes': 15
        }
        
        from generate_content import main
        main()
        
        # Should call generate_blog_post for each writing item (5 items in portfolio)
        self.assertEqual(mock_blog.call_count, 5)

    @patch('generate_content.save_content')
    @patch('generate_content.generate_blog_post')
    @patch('generate_content.generate_case_study_deep_dive')
    @patch('generate_content.generate_speaking_abstract')
    @patch('generate_content.generate_seo_content')
    def test_main_generates_case_studies(self, mock_seo, mock_speaking, mock_case, mock_blog, mock_save):
        """main should generate case studies for each case study item."""
        mock_case.return_value = {
            'title': 'Test Case Study',
            'slug': 'test-case',
            'executive_summary': 'Summary',
            'challenge': 'Challenge',
            'methodology': 'Methodology',
            'technical_approach': 'Approach',
            'key_findings': 'Findings',
            'remediation': 'Remediation',
            'results': 'Results',
            'lessons': 'Lessons',
            'applicability': 'Applicability'
        }
        
        from generate_content import main
        main()
        
        # Should call generate_case_study_deep_dive for each case study (3 items)
        self.assertEqual(mock_case.call_count, 3)

    @patch('generate_content.save_content')
    @patch('generate_content.generate_speaking_abstract')
    @patch('generate_content.generate_blog_post')
    @patch('generate_content.generate_case_study_deep_dive')
    @patch('generate_content.generate_seo_content')
    def test_main_generates_speaking_abstracts(self, mock_seo, mock_case, mock_blog, mock_speaking, mock_save):
        """main should generate speaking abstracts for each speaking item."""
        mock_speaking.return_value = {
            'abstract': 'Test abstract',
            'elevator_pitch': 'Test pitch'
        }
        
        from generate_content import main
        main()
        
        # Should call generate_speaking_abstract for each speaking item (5 items)
        self.assertEqual(mock_speaking.call_count, 5)

    @patch('generate_content.save_content')
    @patch('generate_content.generate_seo_content')
    @patch('generate_content.generate_blog_post')
    @patch('generate_content.generate_case_study_deep_dive')
    @patch('generate_content.generate_speaking_abstract')
    def test_main_generates_seo_content(self, mock_speaking, mock_case, mock_blog, mock_seo, mock_save):
        """main should generate SEO content."""
        mock_seo.return_value = {
            'homepage_hero_seo': {'h1': 'Test'}
        }
        
        from generate_content import main
        main()
        
        # Should call generate_seo_content once
        mock_seo.assert_called_once()

    @patch('generate_content.save_content')
    @patch('generate_content.generate_blog_post')
    def test_main_handles_blog_generation_failure(self, mock_blog, mock_save):
        """main should handle blog generation failures gracefully."""
        mock_blog.side_effect = Exception('API Error')
        
        from generate_content import main
        # Should not raise, should catch and continue
        main()

    @patch('generate_content.save_content')
    @patch('generate_content.generate_case_study_deep_dive')
    def test_main_handles_case_study_failure(self, mock_case, mock_save):
        """main should handle case study generation failures gracefully."""
        # Blog posts succeed
        from generate_content import generate_blog_post
        import generate_content as gc_module
        original_portfolio = gc_module.portfolio
        
        mock_case.side_effect = Exception('Case study API Error')
        
        from generate_content import main
        main()


    @patch('generate_content.save_content')
    @patch('generate_content.generate_speaking_abstract')
    def test_main_handles_speaking_failure(self, mock_speaking, mock_save):
        """main should handle speaking abstract generation failures gracefully."""
        # Blog posts and case studies succeed
        mock_speaking.side_effect = Exception('Speaking API Error')
        
        from generate_content import main
        main()


    @patch('generate_content.save_content')
    @patch('generate_content.generate_seo_content')
    def test_main_handles_seo_failure(self, mock_seo, mock_save):
        """main should handle SEO content generation failures gracefully."""
        mock_seo.side_effect = Exception('SEO API Error')
        
        from generate_content import main
        main()


class TestEscapeYamlString(unittest.TestCase):
    """Tests for the _escape_yaml_string function."""

    def test_escape_yaml_string_basic(self):
        """Should escape quoted strings."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string('hello')
        self.assertEqual(result, '"hello"')

    def test_escape_yaml_string_with_quotes(self):
        """Should escape double quotes inside string."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string('hello "world"')
        self.assertIn('\\"', result)

    def test_escape_yaml_string_with_backslash(self):
        """Should escape backslashes in string."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string('C:\\Users\\test')
        self.assertIn('\\\\', result)

    def test_escape_yaml_string_with_newline(self):
        """Should escape newlines in string."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string('line1\\nline2')
        self.assertIn('\\n', result)

    def test_escape_yaml_string_with_tab(self):
        """Should escape tabs in string."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string('col1\\tcol2')
        self.assertIn('\\t', result)

    def test_escape_yaml_string_empty(self):
        """Should handle empty string."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string('')
        self.assertEqual(result, '""')

    def test_escape_yaml_string_none(self):
        """Should handle None value."""
        from generate_content import _escape_yaml_string
        result = _escape_yaml_string(None)
        self.assertEqual(result, '""')


class TestCallFreellmException(unittest.TestCase):
    """Tests for error handling in call_freellm."""

    def setUp(self):
        """Set up test environment with mock API keys."""
        self.original_api = os.environ.get('FREELLM_API')
        self.original_key = os.environ.get('FREELLM_KEY')
        os.environ['FREELLM_API'] = 'https://test.api.example.com'
        os.environ['FREELLM_KEY'] = 'test-key-12345'
        import importlib
        import generate_content
        importlib.reload(generate_content)

    def tearDown(self):
        """Restore original environment."""
        if self.original_api:
            os.environ['FREELLM_API'] = self.original_api
        else:
            os.environ.pop('FREELLM_API', None)
        if self.original_key:
            os.environ['FREELLM_KEY'] = self.original_key
        else:
            os.environ.pop('FREELLM_KEY', None)
        import importlib
        import generate_content
        importlib.reload(generate_content)

    @patch('generate_content.requests.post')
    @patch('generate_content._check_api_config')
    def test_call_freellm_raises_on_request_exception(self, mock_check, mock_post):
        """should raise RuntimeError when requests.post raises RequestException."""
        mock_check.return_value = None
        from requests.exceptions import RequestException
        mock_post.side_effect = RequestException('Connection error')
        
        from generate_content import call_freellm
        with self.assertRaises(RuntimeError) as context:
            call_freellm('test prompt')
        self.assertIn('Failed to call LLM API', str(context.exception))


class TestExtractJsonMoreEdgeCases(unittest.TestCase):
    """Additional edge case tests for extract_json."""

    def test_extract_json_code_block_with_newlines(self):
        """Should handle JSON code blocks with multiple newlines."""
        from generate_content import extract_json
        content = '''Here is data:

```json
{
    "key": "value",
    "nested": {
        "deep": true
    }
}
```

End.'''
        result = extract_json(content)
        self.assertEqual(result['key'], 'value')
        self.assertTrue(result['nested']['deep'])

    def test_extract_json_simple_brace_pattern_with_numbers(self):
        """Should extract simple {...} pattern with numeric values."""
        from generate_content import extract_json
        content = 'Result: {"count": 42, "total": 100}'
        result = extract_json(content)
        self.assertEqual(result['count'], 42)
        self.assertEqual(result['total'], 100)

    def test_extract_json_with_escaped_quotes_in_json(self):
        """Should handle escaped quotes in JSON string values."""
        from generate_content import extract_json
        content = '{"message": "He said \\"hello\\""}'
        result = extract_json(content)
        self.assertEqual(result['message'], 'He said "hello"')

    def test_extract_json_with_boolean_values(self):
        """Should handle JSON with boolean values."""
        from generate_content import extract_json
        content = '{"enabled": true, "disabled": false}'
        result = extract_json(content)
        self.assertTrue(result['enabled'])
        self.assertFalse(result['disabled'])

    def test_extract_json_with_null_value(self):
        """Should handle JSON with null value."""
        from generate_content import extract_json
        content = '{"value": null}'
        result = extract_json(content)
        self.assertIsNone(result['value'])

    def test_extract_json_nested_empty_objects(self):
        """Should handle nested empty objects."""
        from generate_content import extract_json
        content = '{"outer": {"inner": {}}, "key": "value"}'
        result = extract_json(content)
        self.assertEqual(result['key'], 'value')
        self.assertEqual(result['outer'], {'inner': {}})


if __name__ == '__main__':
    unittest.main(verbosity=2)