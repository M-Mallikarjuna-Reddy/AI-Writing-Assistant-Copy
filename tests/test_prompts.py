import pytest

from prompts import (
    build_blog_prompt,
    build_code_explanation_prompt,
    build_email_prompt,
    build_social_post_prompt,
)
from validation import InputValidationError


def test_blog_prompt_includes_audience_tone_and_structure():
    prompt = build_blog_prompt(
        topic="urban gardening",
        target_audience="apartment beginners",
        tone="friendly",
        approximate_word_count=700,
    )
    assert "urban gardening" in prompt
    assert "apartment beginners" in prompt
    assert "friendly" in prompt
    assert "700 words" in prompt
    assert "catchy, accurate title" in prompt
    assert "introduction" in prompt.lower()
    assert "conclusion" in prompt.lower()
    assert "Do not invent" in prompt


def test_email_prompt_includes_requested_email_parts():
    prompt = build_email_prompt(
        recipient="Jordan",
        purpose="reschedule a meeting",
        important_details="Offer Tuesday morning.",
        tone="friendly",
    )
    assert "Jordan" in prompt
    assert "reschedule a meeting" in prompt
    assert "Tuesday morning" in prompt
    assert "Subject" in prompt
    assert "greeting" in prompt
    assert "closing" in prompt


def test_code_prompt_requires_safe_logical_explanation():
    prompt = build_code_explanation_prompt(
        programming_language="Python",
        source_code="print('hello')",
        explanation_level="Beginner",
    )
    assert "Python" in prompt
    assert "print('hello')" in prompt
    assert "Beginner" in prompt
    assert "Do not execute it" in prompt
    assert "expected output" in prompt.lower()
    assert "improvements" in prompt.lower()


@pytest.mark.parametrize("include_hashtags, expected", [(True, "hashtags"), (False, "Do not add hashtags")])
def test_social_prompt_reflects_platform_and_hashtag_preference(include_hashtags, expected):
    prompt = build_social_post_prompt(
        topic="community book swap",
        platform="Instagram",
        tone="warm",
        include_hashtags=include_hashtags,
    )
    assert "community book swap" in prompt
    assert "Instagram" in prompt
    assert "warm" in prompt
    assert expected in prompt
    assert "ready-to-publish social media post" in prompt.lower()
    assert "caption" in prompt.lower()


def test_prompts_reject_empty_required_fields():
    with pytest.raises(InputValidationError, match="Blog topic is required"):
        build_blog_prompt(
            topic="  ",
            target_audience="new readers",
            tone="clear",
            approximate_word_count=500,
        )
    with pytest.raises(InputValidationError, match="Source code is required"):
        build_code_explanation_prompt(
            programming_language="Python",
            source_code="",
            explanation_level="Beginner",
        )


def test_blog_prompt_rejects_invalid_word_count():
    with pytest.raises(InputValidationError, match="between 100 and 3000"):
        build_blog_prompt(
            topic="gardening",
            target_audience="beginners",
            tone="clear",
            approximate_word_count=50,
        )
