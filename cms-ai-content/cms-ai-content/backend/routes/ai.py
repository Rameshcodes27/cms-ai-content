from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import anthropic
import os

router = APIRouter()

client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))

class ContentGenerationRequest(BaseModel):
    topic: str
    tone: str
    length: str  # "short", "medium", "long"
    target_audience: str

class SEOOptimizationRequest(BaseModel):
    content: str
    target_keywords: list[str]

class SummarizationRequest(BaseModel):
    content: str
    length: str = "medium"

@router.post("/generate")
async def generate_content(request: ContentGenerationRequest):
    """Generate content using Claude AI"""
    try:
        prompt = f"""Create {request.length} form content about '{request.topic}'.
        Tone: {request.tone}
        Target Audience: {request.target_audience}
        
        Return as JSON with: title, content, keywords (list), reading_time (minutes)"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = message.content[0].text
        
        import json
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError:
            result = {"content": response_text}

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/seo-optimize")
async def optimize_seo(request: SEOOptimizationRequest):
    """Optimize content for SEO using Claude"""
    try:
        keywords_str = ", ".join(request.target_keywords)
        prompt = f"""Optimize this content for SEO with focus on: {keywords_str}
        
        Original Content:
        {request.content}
        
        Return JSON with: 
        - optimized_content
        - meta_title
        - meta_description
        - suggestions (list of improvements)
        - keyword_density (dict)"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = message.content[0].text
        
        import json
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError:
            result = {"optimized_content": response_text}

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize")
async def summarize_content(request: SummarizationRequest):
    """Summarize content using Claude"""
    try:
        length_map = {
            "short": "1-2 paragraphs",
            "medium": "3-4 paragraphs",
            "long": "full comprehensive summary"
        }

        prompt = f"""Summarize this content in {length_map.get(request.length, 'medium format')}:
        
        {request.content}
        
        Return JSON with: summary, key_points (list), word_count"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = message.content[0].text
        
        import json
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError:
            result = {"summary": response_text}

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/rewrite")
async def rewrite_content(request: SummarizationRequest):
    """Rewrite content for different audience"""
    try:
        prompt = f"""Rewrite this content for a different audience (make it simpler/more technical/more engaging):
        
        Original:
        {request.content}
        
        Return JSON with: rewritten_content, tone, target_audience"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = message.content[0].text
        
        import json
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError:
            result = {"rewritten_content": response_text}

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
