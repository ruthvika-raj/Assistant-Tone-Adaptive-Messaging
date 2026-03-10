"""
Test suite for Tone-Adaptive Messaging API

Run with: pytest test_api.py -v
"""

import pytest
from httpx import AsyncClient, ASGITransport
from main import app
import os

transport = ASGITransport(app=app)

# Test messages covering various scenarios
TEST_MESSAGES = [
    {
        "original": "Hey! Saw your profile and thought we'd vibe well. Want to grab coffee sometime?",
        "intent": "coffee invitation",
        "key_elements": ["coffee", "profile"]
    },
    {
        "original": "Your startup sounds really cool! I'm in SaaS too. We should definitely chat.",
        "intent": "business connection",
        "key_elements": ["startup", "SaaS", "chat"]
    },
    {
        "original": "Love that you're into hiking! I know some awesome trails around here. Wanna explore one together?",
        "intent": "activity invitation",
        "key_elements": ["hiking", "trails", "together"]
    },
    {
        "original": "Just got back from a conference in Austin. Noticed you're based there - any recommendations for next time?",
        "intent": "conversation starter",
        "key_elements": ["conference", "Austin", "recommendations"]
    },
    {
        "original": "I see you founded a fintech company - that's exactly my background. Would love to exchange ideas!",
        "intent": "professional networking",
        "key_elements": ["fintech", "founded", "exchange ideas"]
    }
]


# ============================================================================
# QUALITY VALIDATION HELPERS
# ============================================================================

def contains_slang(text: str) -> bool:
    """Check if text contains casual slang that should be avoided"""
    slang_terms = [
        "wanna", "gonna", "gotta", "kinda", "sorta",
        "sup", "hey girl", "hey dude", "bro", "dude",
        "cool", "awesome", "sick", "lit", "fire",
        "hit me up", "hmu", "tbh", "ngl"
    ]
    text_lower = text.lower()
    return any(slang in text_lower for slang in slang_terms)


def preserves_key_elements(original: str, rewrite: str, key_elements: list[str]) -> bool:
    """Check if rewrite preserves key information from original"""
    rewrite_lower = rewrite.lower()
    original_lower = original.lower()
    
    preserved_count = 0
    for element in key_elements:
        element_lower = element.lower()
        # Check if element appears in rewrite OR a synonym appears
        if element_lower in rewrite_lower:
            preserved_count += 1
        # Allow for paraphrasing - if it's in original, should have SOMETHING about it
        elif element_lower in original_lower and any(
            word in rewrite_lower for word in element_lower.split()
        ):
            preserved_count += 1
    
    # Should preserve at least 80% of key elements
    return preserved_count >= len(key_elements) * 0.8


def appropriate_length(original: str, rewrite: str) -> bool:
    """Check if rewrite is appropriately sized (not too long or short)"""
    original_len = len(original)
    rewrite_len = len(rewrite)
    
    # Allow 50% shorter to 150% longer
    return 0.5 * original_len <= rewrite_len <= 2.5 * original_len


def is_business_casual_tone(text: str) -> bool:
    """
    Heuristic check for business-casual tone.
    
    Business-casual should:
    - Not have slang
    - Have professional language
    - Be warm but not overly casual
    """
    text_lower = text.lower()
    
    # Should not contain slang
    if contains_slang(text):
        return False
    
    # Should have professional greetings
    professional_starts = ["hi", "hello", "greetings"]
    starts_professionally = any(
        text_lower.startswith(start) for start in professional_starts
    )
    
    # Business-casual often uses "would love", "interested in", etc.
    business_casual_phrases = [
        "would love", "interested in", "would be great",
        "i'd love", "i'd be interested", "sounds great"
    ]
    has_professional_language = any(
        phrase in text_lower for phrase in business_casual_phrases
    )
    
    return starts_professionally or has_professional_language


def is_formal_tone(text: str) -> bool:
    """
    Heuristic check for formal tone.
    
    Formal should:
    - Not have contractions
    - Use very polished language
    - Have formal greetings
    """
    text_lower = text.lower()
    
    # Should not have contractions (strong signal)
    contractions = ["i'd", "i'm", "you're", "we're", "it's", "that's", "won't", "can't"]
    if any(contraction in text_lower for contraction in contractions):
        return False
    
    # Should have formal language markers
    formal_phrases = [
        "i would be delighted", "i would welcome", "it would be a pleasure",
        "i believe we may", "i noticed your", "i was impressed",
        "at your convenience", "i would appreciate"
    ]
    has_formal_language = any(
        phrase in text_lower for phrase in formal_phrases
    )
    
    # Should start formally
    formal_starts = ["hello", "greetings", "good morning", "good afternoon"]
    starts_formally = any(
        text_lower.startswith(start) for start in formal_starts
    )
    
    return has_formal_language or starts_formally


# ============================================================================
# API ENDPOINT TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_health_check():
    """Test that health check endpoint works"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test that root endpoint returns API info"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "endpoints" in data


@pytest.mark.asyncio
async def test_rewrite_business_casual():
    """Test single rewrite in business-casual tone"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        test_message = TEST_MESSAGES[0]
        
        response = await client.post(
            "/api/v1/rewrite",
            json={
                "original_message": test_message["original"],
                "tone": "business-casual"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check response structure
        assert "original_message" in data
        assert "rewrites" in data
        assert len(data["rewrites"]) == 1
        assert data["rewrites"][0]["tone"] == "business-casual"
        
        # Check rewrite quality
        rewrite = data["rewrites"][0]["rewritten_message"]
        assert not contains_slang(rewrite), f"Rewrite contains slang: {rewrite}"
        assert preserves_key_elements(
            test_message["original"],
            rewrite,
            test_message["key_elements"]
        ), f"Rewrite doesn't preserve key elements: {rewrite}"
        assert appropriate_length(test_message["original"], rewrite), \
            f"Rewrite length inappropriate: {len(rewrite)} chars vs {len(test_message['original'])} chars"


@pytest.mark.asyncio
async def test_rewrite_formal():
    """Test single rewrite in formal tone"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        test_message = TEST_MESSAGES[1]
        
        response = await client.post(
            "/api/v1/rewrite",
            json={
                "original_message": test_message["original"],
                "tone": "formal"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check rewrite quality
        rewrite = data["rewrites"][0]["rewritten_message"]
        assert not contains_slang(rewrite), f"Formal rewrite contains slang: {rewrite}"
        assert preserves_key_elements(
            test_message["original"],
            rewrite,
            test_message["key_elements"]
        ), f"Formal rewrite doesn't preserve key elements: {rewrite}"


@pytest.mark.asyncio
async def test_rewrite_both_tones():
    """Test generating both tone variants at once"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        test_message = TEST_MESSAGES[2]
        
        response = await client.post(
            "/api/v1/rewrite-both",
            json={
                "original_message": test_message["original"],
                "tone": "business-casual"  # tone parameter is ignored for this endpoint
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have exactly 2 rewrites
        assert len(data["rewrites"]) == 2
        
        # Should have both tones
        tones = {r["tone"] for r in data["rewrites"]}
        assert tones == {"business-casual", "formal"}
        
        # Both should pass quality checks
        for rewrite_data in data["rewrites"]:
            rewrite = rewrite_data["rewritten_message"]
            assert not contains_slang(rewrite)
            assert preserves_key_elements(
                test_message["original"],
                rewrite,
                test_message["key_elements"]
            )


@pytest.mark.asyncio
async def test_validation_empty_message():
    """Test that empty messages are rejected"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/rewrite",
            json={
                "original_message": "   ",  # Only whitespace
                "tone": "business-casual"
            }
        )
        
        assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_validation_message_too_short():
    """Test that very short messages are rejected"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/rewrite",
            json={
                "original_message": "Hi",  # Too short (< 5 chars)
                "tone": "business-casual"
            }
        )
        
        assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_validation_invalid_tone():
    """Test that invalid tones are rejected"""
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/rewrite",
            json={
                "original_message": "Hello, how are you doing today?",
                "tone": "super-casual"  # Invalid tone
            }
        )
        
        assert response.status_code == 422  # Validation error


# ============================================================================
# QUALITY TESTS (These verify the prompt is working well)
# ============================================================================

@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.environ.get("GOOGLE_API_KEY"),
    reason="Requires GOOGLE_API_KEY to test actual LLM quality"
)
async def test_tone_distinction():
    """
    Test that business-casual and formal rewrites are actually different
    and match their respective tones.
    """
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        test_message = TEST_MESSAGES[0]
        
        response = await client.post(
            "/api/v1/rewrite-both",
            json={
                "original_message": test_message["original"],
                "tone": "business-casual"
            }
        )
        
        data = response.json()
        rewrites = {r["tone"]: r["rewritten_message"] for r in data["rewrites"]}
        
        business_casual = rewrites["business-casual"]
        formal = rewrites["formal"]
        
        # The two rewrites should be different
        assert business_casual != formal, "Business-casual and formal are identical!"
        
        # Business-casual should pass business-casual checks
        assert is_business_casual_tone(business_casual), \
            f"Business-casual doesn't match expected tone: {business_casual}"
        
        # Formal should pass formal checks
        assert is_formal_tone(formal), \
            f"Formal doesn't match expected tone: {formal}"
        
        print(f"\nOriginal: {test_message['original']}")
        print(f"Business-casual: {business_casual}")
        print(f"Formal: {formal}")


@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.environ.get("GOOGLE_API_KEY"),
    reason="Requires GOOGLE_API_KEY to test actual LLM quality"
)
async def test_all_test_messages():
    """
    Run all test messages through the API and validate quality.
    This is your comprehensive quality check.
    """
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        failures = []
        
        for i, test_message in enumerate(TEST_MESSAGES):
            response = await client.post(
                "/api/v1/rewrite-both",
                json={
                    "original_message": test_message["original"],
                    "tone": "business-casual"
                }
            )
            
            if response.status_code != 200:
                failures.append(f"Message {i+1}: API error - {response.status_code}")
                continue
            
            data = response.json()
            
            for rewrite_data in data["rewrites"]:
                tone = rewrite_data["tone"]
                rewrite = rewrite_data["rewritten_message"]
                
                # Quality checks
                if contains_slang(rewrite):
                    failures.append(f"Message {i+1} ({tone}): Contains slang - '{rewrite}'")
                
                if not preserves_key_elements(test_message["original"], rewrite, test_message["key_elements"]):
                    failures.append(f"Message {i+1} ({tone}): Lost key elements - '{rewrite}'")
                
                if not appropriate_length(test_message["original"], rewrite):
                    failures.append(f"Message {i+1} ({tone}): Length inappropriate - {len(rewrite)} chars")
                
                print(f"\n{'='*60}")
                print(f"Test Message {i+1} - {tone.upper()}")
                print(f"{'='*60}")
                print(f"Original: {test_message['original']}")
                print(f"Rewrite:  {rewrite}")
                print(f"Intent:   {test_message['intent']}")
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"QUALITY TEST SUMMARY")
        print(f"{'='*60}")
        print(f"Total messages tested: {len(TEST_MESSAGES)}")
        print(f"Total rewrites: {len(TEST_MESSAGES) * 2}")
        print(f"Failures: {len(failures)}")
        
        if failures:
            print("\nFailure details:")
            for failure in failures:
                print(f"  - {failure}")
        
        # Should have <10% failure rate for quality
        assert len(failures) < len(TEST_MESSAGES) * 2 * 0.1, \
            f"Too many quality failures: {len(failures)}"


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.environ.get("GOOGLE_API_KEY"),
    reason="Requires GOOGLE_API_KEY"
)
async def test_latency():
    """Test that API responds within acceptable latency"""
    async with AsyncClient(transport=transport, base_url="http://test", timeout=10.0) as client:
        test_message = TEST_MESSAGES[0]
        
        response = await client.post(
            "/api/v1/rewrite",
            json={
                "original_message": test_message["original"],
                "tone": "business-casual"
            }
        )
        
        data = response.json()
        processing_time = data["total_processing_time_ms"]
        
        # Should complete in under 3 seconds for MVP
        assert processing_time < 3000, \
            f"Processing took too long: {processing_time}ms"
        
        print(f"\nLatency: {processing_time}ms")


if __name__ == "__main__":
    # Run with: python test_api.py
    pytest.main([__file__, "-v", "-s"])
