"""
Tone-Adaptive Messaging API for Dating App
Built with FastAPI + Google Gemini 2.5 Flash

Quality-first implementation with comprehensive error handling.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from google import genai
from google.genai import types
from cachetools import TTLCache
import os
import time
from typing import Literal, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Tone-Adaptive Messaging API",
    description="Rewrites dating messages in professional tones",
    version="1.0.0"
)

# CORS for mobile apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this in production to your app's domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class MessageRewriteRequest(BaseModel):
    """Request model for message rewriting"""
    original_message: str = Field(
        ..., 
        min_length=5, 
        max_length=1000,
        description="The original message to rewrite"
    )
    tone: Literal["business-casual", "formal"] = Field(
        ...,
        description="Target tone for rewriting"
    )
    user_id: Optional[str] = Field(
        None,
        description="User ID for rate limiting (optional for MVP)"
    )
    
    @field_validator('original_message')
    @classmethod
    def validate_message(cls, v: str) -> str:
        """Basic validation to prevent empty/whitespace-only messages"""
        if not v.strip():
            raise ValueError("Message cannot be empty or whitespace only")
        return v.strip()


class RewriteVariant(BaseModel):
    """Single rewrite variant"""
    tone: str
    rewritten_message: str
    processing_time_ms: int


class MessageRewriteResponse(BaseModel):
    """Response model with rewrite variants"""
    original_message: str
    rewrites: list[RewriteVariant]
    total_processing_time_ms: int


# ============================================================================
# PROMPT TEMPLATES
# ============================================================================

SYSTEM_PROMPT = """You are a professional tone-adaptation assistant for a dating app designed for entrepreneurs and professionals.

Your task is to rewrite messages while maintaining:
- The original intent and all key information
- Respectful, professional language appropriate for business contexts
- Similar length to the original (target: ±30% of original length)
- Any specific details (names, places, activities, time references)

CRITICAL RULES:
1. NEVER use slang ("wanna", "gonna", "hit me up", "cool", "awesome")
2. NEVER be overly casual or familiar ("bro", "dude", "hey girl", "sup")
3. NEVER add information that wasn't in the original message
4. NEVER remove the core intent (if asking someone out, keep that intent)
5. ALWAYS maintain respect and professionalism

OUTPUT FORMAT:
- Return ONLY the rewritten message
- No explanations, no preamble, no quotes around the message
- Just the pure rewritten text"""


TONE_DEFINITIONS = {
    "business-casual": """
BUSINESS-CASUAL TONE:
Think: Professional but warm, like a LinkedIn message to someone you'd genuinely like to collaborate with.

Characteristics:
- Friendly and approachable, but never unprofessional
- Use conversational professional language
- Contractions are OK ("I'd love to" vs "I would love to")
- Show personality while maintaining respect
- Similar to how you'd speak to a colleague you like

Examples of good business-casual phrasing:
- "Hi! I came across your profile..."
- "I'd love to grab coffee and chat about..."
- "Would you be interested in..."
- "I noticed we both enjoy..."
""",
    
    "formal": """
FORMAL TONE:
Think: A polite business email to a potential partner or client you're meeting for the first time.

Characteristics:
- Polished and highly respectful
- Use complete sentences, proper grammar
- No contractions ("I would" not "I'd")
- Professional distance while remaining warm
- Similar to a professional introduction email

Examples of good formal phrasing:
- "Hello, I noticed your profile and..."
- "I would be delighted to invite you for..."
- "I believe we may have compatible interests in..."
- "It would be a pleasure to..."
"""
}


FEW_SHOT_EXAMPLES = {
    "business-casual": """
Example 1:
Original: "Hey! Saw your profile, seems like we have a lot in common. Want to grab coffee?"
Rewrite: "Hi! I came across your profile and noticed we share several interests. Would you be interested in grabbing coffee sometime this week?"

Example 2:
Original: "Your startup sounds cool! I'm in tech too. We should chat."
Rewrite: "Your startup sounds fascinating! I'm also in the tech space and would love to connect. Would you be open to a conversation?"

Example 3:
Original: "Love your profile! Noticed you're into hiking. I know some great trails, wanna check one out together?"
Rewrite: "I really enjoyed reading your profile! I noticed you're passionate about hiking—I am too and know some excellent trails in the area. Would you like to explore one together sometime?"
""",
    
    "formal": """
Example 1:
Original: "Hey! Saw your profile, seems like we have a lot in common. Want to grab coffee?"
Rewrite: "Hello, I came across your profile and noticed we share several professional interests. I would be delighted to invite you for coffee at your convenience."

Example 2:
Original: "Your startup sounds cool! I'm in tech too. We should chat."
Rewrite: "Your startup venture sounds quite compelling. I am also in the technology sector and believe we may have valuable insights to exchange. I would welcome the opportunity to connect."

Example 3:
Original: "Love your profile! Noticed you're into hiking. I know some great trails, wanna check one out together?"
Rewrite: "I was impressed by your profile. I noticed your interest in hiking—I share this passion and am familiar with several excellent trails in the area. I would be pleased to explore one together if you are interested."
"""
}


def build_prompt(original_message: str, tone: str) -> str:
    """Build the complete prompt for Gemini"""

    user_prompt = f"""{TONE_DEFINITIONS[tone]}

{FEW_SHOT_EXAMPLES[tone]}

Now rewrite this message in {tone} tone:

Original message: {original_message}

Remember: Output ONLY the rewritten message, nothing else."""

    return user_prompt


# ============================================================================
# GEMINI CLIENT & CACHE INITIALIZATION
# ============================================================================

gemini_client = None

def get_gemini_client():
    """Lazy-initialize the Gemini client (avoids crash when API key is not set)."""
    global gemini_client
    if gemini_client is None:
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=503,
                detail="GOOGLE_API_KEY environment variable is not set"
            )
        gemini_client = genai.Client(api_key=api_key)
    return gemini_client

# In-memory TTL cache (1000 entries, 1-hour TTL)
rewrite_cache = TTLCache(maxsize=1000, ttl=3600)
cache_stats = {"hits": 0, "misses": 0}


# ============================================================================
# CORE REWRITING LOGIC
# ============================================================================

async def rewrite_message_with_gemini(
    original_message: str,
    tone: str
) -> tuple[str, int]:
    """
    Call Gemini to rewrite the message, with caching.

    Returns:
        tuple: (rewritten_message, processing_time_ms)
    """
    # Check cache first
    cache_key = (original_message.lower().strip(), tone)
    cached = rewrite_cache.get(cache_key)
    if cached is not None:
        cache_stats["hits"] += 1
        logger.info(f"Cache hit for tone={tone}")
        return cached, 0

    cache_stats["misses"] += 1
    start_time = time.time()

    try:
        user_prompt = build_prompt(original_message, tone)
        client = get_gemini_client()

        # Call Gemini API
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
                max_output_tokens=1024,
            )
        )

        # Extract the rewritten message
        rewritten = response.text.strip()

        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)

        # Store in cache
        rewrite_cache[cache_key] = rewritten

        logger.info(
            f"Rewrite successful - Tone: {tone}, "
            f"Original length: {len(original_message)}, "
            f"Rewrite length: {len(rewritten)}, "
            f"Time: {processing_time_ms}ms"
        )

        return rewritten, processing_time_ms

    except Exception as e:
        logger.error(f"Gemini API error: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"LLM service error: {str(e)}"
        )


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.post("/api/v1/rewrite", response_model=MessageRewriteResponse)
async def rewrite_message(request: MessageRewriteRequest):
    """
    Rewrite a message in the specified tone.
    
    This endpoint returns a single rewrite variant. For production,
    you might want to always generate both tones and let the user pick.
    """
    overall_start = time.time()
    
    # Rewrite the message
    rewritten, processing_time = await rewrite_message_with_gemini(
        request.original_message,
        request.tone
    )
    
    # Build response
    response = MessageRewriteResponse(
        original_message=request.original_message,
        rewrites=[
            RewriteVariant(
                tone=request.tone,
                rewritten_message=rewritten,
                processing_time_ms=processing_time
            )
        ],
        total_processing_time_ms=int((time.time() - overall_start) * 1000)
    )
    
    return response


@app.post("/api/v1/rewrite-both", response_model=MessageRewriteResponse)
async def rewrite_both_tones(request: MessageRewriteRequest):
    """
    Generate rewrites in BOTH tones and return them.
    
    This is the recommended endpoint for production - let users see both
    options and pick their preferred tone on the fly.
    """
    overall_start = time.time()
    
    # Generate both rewrites (could be parallelized further with asyncio.gather)
    business_casual, bc_time = await rewrite_message_with_gemini(
        request.original_message,
        "business-casual"
    )
    
    formal, formal_time = await rewrite_message_with_gemini(
        request.original_message,
        "formal"
    )
    
    # Build response with both variants
    response = MessageRewriteResponse(
        original_message=request.original_message,
        rewrites=[
            RewriteVariant(
                tone="business-casual",
                rewritten_message=business_casual,
                processing_time_ms=bc_time
            ),
            RewriteVariant(
                tone="formal",
                rewritten_message=formal,
                processing_time_ms=formal_time
            )
        ],
        total_processing_time_ms=int((time.time() - overall_start) * 1000)
    )
    
    return response


@app.get("/api/v1/cache/stats")
async def get_cache_stats():
    """Cache statistics endpoint"""
    total = cache_stats["hits"] + cache_stats["misses"]
    return {
        "cache_hits": cache_stats["hits"],
        "cache_misses": cache_stats["misses"],
        "hit_rate": round(cache_stats["hits"] / total * 100, 1) if total > 0 else 0,
        "cached_entries": len(rewrite_cache),
        "max_entries": rewrite_cache.maxsize,
        "ttl_seconds": int(rewrite_cache.ttl)
    }


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "tone-adaptive-messaging",
        "version": "1.0.0"
    }


@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "service": "Tone-Adaptive Messaging API",
        "version": "1.0.0",
        "endpoints": {
            "rewrite_single": "/api/v1/rewrite",
            "rewrite_both": "/api/v1/rewrite-both",
            "cache_stats": "/api/v1/cache/stats",
            "health": "/api/v1/health",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
