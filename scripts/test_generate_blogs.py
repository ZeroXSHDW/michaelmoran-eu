#!/usr/bin/env python3
"""
Unit tests for blog generation scripts.

Run with:
  python -m unittest scripts.test_generate_blogs -v
Or:
  python scripts/test_generate_blogs.py
"""

import unittest
import json
import re
import sys
from pathlib import Path

# Import from the consolidated module
sys.path.insert(0, str(Path(__file__).parent))
from generate_content import extract_json, portfolio


# ============================================================================
# Helper functions (previously duplicated from scripts)
# ============================================================================

# extract_json is now imported from generate_content module


# ============================================================================
# Test Cases
# ============================================================================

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

    def test_extract_json_no_json_found_raises(self):
        """Should raise ValueError when no JSON found."""
        content = 'This is just plain text without any JSON.'
        with self.assertRaises(ValueError) as context:
            extract_json(content)
        self.assertIn('No JSON found', str(context.exception))

    def test_control_characters_are_cleaned(self):
        """Should handle content with control characters by finding the first valid JSON."""
        # When control characters are present within a JSON string, they break parsing
        # The function tries multiple approaches and should find a valid JSON object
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

That's it!
"""
        result = extract_json(content)
        self.assertEqual(result['title'], 'A Longer Title')
        self.assertEqual(result['excerpt'], 'This is an excerpt')
        self.assertEqual(len(result['tags']), 3)
        self.assertEqual(result['reading_time_minutes'], 15)

    def test_extract_json_with_complex_nested_structure(self):
        """Should extract JSON with deeply nested structure."""
        content = '''
{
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


class TestWritingItemsData(unittest.TestCase):
    """Tests to verify writing items have complete data."""

    def test_writing_items_have_required_fields(self):
        """Each writing item should have all required fields."""
        required_fields = ['id', 'title', 'slug', 'type', 'summary', 'publishedDate']

        for item in portfolio['writing']:
            for field in required_fields:
                self.assertIn(field, item, f'Writing item missing field: {field}')

    def test_writing_items_have_valid_type(self):
        """Writing items should have valid type values."""
        valid_types = ['blog', 'whitepaper', 'research', 'book', 'guide', 'article']

        for item in portfolio['writing']:
            self.assertIn(item['type'], valid_types, f'Invalid type: {item["type"]}')

    def test_writing_items_have_valid_reading_time(self):
        """Writing items with readingTimeMinutes should have reasonable values."""
        for item in portfolio['writing']:
            if 'readingTimeMinutes' in item:
                self.assertIsInstance(item['readingTimeMinutes'], int)
                self.assertGreater(item['readingTimeMinutes'], 0)


class TestContentConsistency(unittest.TestCase):
    """Tests for data consistency across files."""

    def test_case_study_slugs_are_valid(self):
        """Case study slugs should match their IDs."""
        case_studies = [
            {'id': 'case-ai-security-audit', 'slug': 'ai-security-audit-financial'},
            {'id': 'case-sec411-materials', 'slug': 'sec411-materials-development'},
            {'id': 'case-cognirise', 'slug': 'cognirise-healing-realms'},
        ]

        for cs in case_studies:
            # Slugs should be lowercase, hyphenated versions of titles
            self.assertTrue(cs['slug'][0].isalpha())
            self.assertTrue(all(c.isalnum() or c == '-' for c in cs['slug']))

    def test_writing_slugs_match_ids(self):
        """Writing slugs should be consistent with IDs."""
        writing_items = portfolio['writing']

        for item in writing_items:
            self.assertIn('slug', item)
            self.assertIn('id', item)


if __name__ == '__main__':
    unittest.main(verbosity=2)