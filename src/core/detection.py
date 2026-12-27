from typing import Dict, List, Optional, Union
from pydantic import BaseModel
import logging
from datetime import datetime
import uuid

from .ai_engine import ai_engine, FactCheckResult as AIFactCheckResult, AIInfluencerResponse
from .coordinated_behavior import CoordinatedBehaviorDetector

logger = logging.getLogger(__name__)

class DetectionResult(BaseModel):
    """Enhanced detection result with fact-checking"""
    # Original fields
    content_type: str
    is_synthetic: bool
    confidence: Optional[float] = None
    detection_method: str
    details: Dict
    timestamp: str
    
    # NEW: Fact-checking fields
    request_id: str
    fact_check: Optional[AIFactCheckResult] = None
    ai_response: Optional[Union[AIInfluencerResponse, Dict[str, AIInfluencerResponse]]] = None
    processing_time_ms: int

class CompanyFactCheckRequest(BaseModel):
    """Enhanced request model for company fact-checking"""
    text: str
    company: str = "GuardianAvatar"
    language: str = "de"
    generate_ai_response: bool = True

class TruthShieldDetector:
    """Enhanced detector with real AI fact-checking"""
    
    def __init__(self):
        self.ai_engine = ai_engine
        self.astro_detector = CoordinatedBehaviorDetector()
        logger.info("🛡️ TruthShield Detector initialized with AI engine")
    
    async def detect_text(self, text: str) -> DetectionResult:
        """Basic text detection (legacy endpoint)"""
        start_time = datetime.now()
        
        try:
            # Basic analysis
            word_count = len(text.split())
            char_count = len(text)
            confidence = min(0.8, max(0.2, word_count / 100))
            
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return DetectionResult(
                content_type="text",
                is_synthetic=confidence > 0.6,
                confidence=confidence,
                detection_method="basic_analysis",
                details={
                    "word_count": word_count,
                    "char_count": char_count,
                    "language": "auto-detected"
                },
                timestamp=datetime.now().isoformat(),
                request_id=str(uuid.uuid4()),
                processing_time_ms=int(processing_time)
            )
            
        except Exception as e:
            logger.error(f"Text detection error: {e}")
            raise
    
    async def detect_image(self, image_path: str) -> DetectionResult:
        """Basic image detection (legacy endpoint)"""
        start_time = datetime.now()
        
        try:
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return DetectionResult(
                content_type="image",
                is_synthetic=False,
                confidence=0.5,
                detection_method="opencv_basic",
                details={
                    "file_path": image_path,
                    "analysis": "basic_opencv"
                },
                timestamp=datetime.now().isoformat(),
                request_id=str(uuid.uuid4()),
                processing_time_ms=int(processing_time)
            )
            
        except Exception as e:
            logger.error(f"Image detection error: {e}")
            raise
    
    async def fact_check_company_claim(self, request: CompanyFactCheckRequest) -> DetectionResult:
        """NEW: Complete fact-checking with AI response generation"""
        start_time = datetime.now()
        request_id = str(uuid.uuid4())
        
        logger.info(f"🔍 Starting fact-check for {request.company}: {request.text[:50]}...")
        
        try:
            # Step 1: AI Fact-checking
            fact_check_result = await self.ai_engine.fact_check_claim(
                text=request.text,
                company=request.company
            )
            
            # Step 2: Generate AI brand response (if requested)
            ai_response = None
            ai_responses = None
            no_response_reason = None
            if request.generate_ai_response:
                no_response_reason = self.ai_engine.no_reply_reason(
                    request.text, fact_check_result, request.company
                )
                ai_responses = await self.ai_engine.generate_brand_response(
                    claim=request.text,
                    fact_check=fact_check_result,
                    company=request.company,
                    language=request.language
                )
                # Get the response for the requested language
                ai_response = ai_responses.get(request.language, ai_responses.get('en'))
            
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Build verified sources: systematic selection from different source types
            def _domain(url: str) -> str:
                try:
                    return url.split('//', 1)[-1].split('/', 1)[0].lower()
                except Exception:
                    return ""

            def _source_type(url: str) -> str:
                dom = _domain(url)
                if any(x in dom for x in ["wikipedia.org", "wikidata.org", "dbpedia.org"]):
                    return "static"
                elif any(x in dom for x in ["factcheck.org", "snopes.com", "politifact.com", "fullfact.org", "correctiv.org", "mimikama.org", "euvsdisinfo.eu"]):
                    return "factcheck"
                elif any(x in dom for x in ["pubmed.ncbi.nlm.nih.gov", "core.ac.uk", "stanford.edu", "oxford.ac.uk"]):
                    return "academic"
                elif any(x in dom for x in ["reuters.com", "apnews.com", "bbc.com", "nytimes.com", "washingtonpost.com", "wsj.com", "bloomberg.com", "theguardian.com", "npr.org", "dw.com"]):
                    return "news"
                else:
                    return "other"

            sorted_sources = sorted((fact_check_result.sources or []), key=lambda s: s.credibility_score, reverse=True)
            picked = []
            seen_domains = set()
            source_types = {"static": 0, "factcheck": 0, "academic": 0, "news": 0, "other": 0}
            
            # Systematic selection: prioritize static sources, then fact-checkers, then academic, then news
            for source_type in ["static", "factcheck", "academic", "news", "other"]:
                for s in sorted_sources:
                    if len(picked) >= 5:  # Increased to 5 sources
                        break
                    dom = _domain(s.url)
                    stype = _source_type(s.url)
                    
                    if stype == source_type and dom not in seen_domains:
                        picked.append(s)
                        seen_domains.add(dom)
                        source_types[stype] += 1
                        
            # Fallback: if we still need more sources, allow duplicates from different domains
            if len(picked) < 5:
                for s in sorted_sources:
                    if len(picked) >= 5:
                        break
                    if s not in picked:
                        picked.append(s)

            # Optional: derive a lightweight astro score from available signals (if any)
            # For now, we expose a zeroed placeholder unless upstream provides signals.
            astro = self.astro_detector.score({})

            # Create enhanced detection result
            result = DetectionResult(
                content_type="text",
                is_synthetic=fact_check_result.is_fake,
                confidence=fact_check_result.confidence,
                detection_method="ai_fact_checking",
                details={
                    "company": request.company,
                    "language": request.language,
                    "category": fact_check_result.category,
                    "sources_found": len(fact_check_result.sources),
                    "all_sources_checked": [s.model_dump() for s in (fact_check_result.sources or [])],  # All sources for Raw JSON
                    "verified_sources": [s.model_dump() for s in picked],  # Curated selection for UI
                    # Task 15: split claim-specific evidence from background institutions
                    "claim_specific_evidence": [
                        s.model_dump() for s in (fact_check_result.sources or []) if s.is_claim_specific
                    ],
                    "background_institutions": [
                        s.model_dump() for s in (fact_check_result.sources or []) if not s.is_claim_specific
                    ],
                    "mediawiki_sources": getattr(self.ai_engine, "last_mediawiki_results", []),
                    # Task 12: the flag is true ONLY when a real LLM generation happened.
                    "ai_response_generated": ai_response is not None and not getattr(ai_response, "degraded", False),
                    "degraded": bool(getattr(ai_response, "degraded", False)) if ai_response else False,
                    "degradation_reason": getattr(ai_response, "degradation_reason", None) if ai_response else None,
                    "ai_responses": ai_responses if ai_responses else None,  # Include both language responses
                    # Set when no counter-speech is due, e.g. because the claim is likely true.
                    "no_response_reason": no_response_reason,
                    "api_usage": getattr(self.ai_engine, "last_api_usage", None),
                    "astroturfing_analysis": {
                        "astro_score": astro.score_0_10,
                        "category_scores": astro.category_scores,
                        "notes": astro.notes,
                    },
                },
                timestamp=datetime.now().isoformat(),
                request_id=request_id,
                fact_check=fact_check_result,
                ai_response=ai_response,  # Single response for requested language
                processing_time_ms=int(processing_time)
            )
            
            _conf = fact_check_result.confidence
            _conf_str = f"{_conf:.2f}" if _conf is not None else "n/a"
            logger.info(f"✅ Fact-check complete [{request_id}]: "
                       f"Fake={fact_check_result.is_fake} "
                       f"Confidence={_conf_str}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Fact-checking failed [{request_id}]: {e}")
            
            # Return safe fallback
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return DetectionResult(
                content_type="text",
                is_synthetic=False,
                confidence=0.3,
                detection_method="ai_fact_checking_error",
                details={
                    "error": str(e),
                    "company": request.company,
                    "fallback_mode": True
                },
                timestamp=datetime.now().isoformat(),
                request_id=request_id,
                processing_time_ms=int(processing_time)
            )
    
    async def universal_fact_check(self, request: CompanyFactCheckRequest) -> DetectionResult:
        """Universal Guardian Avatar - fact-checks any misinformation"""
        start_time = datetime.now()
        request_id = str(uuid.uuid4())
        
        # Override company for universal avatar
        original_company = request.company
        request.company = "GuardianAvatar"  # This will use Guardian Avatar persona
        
        logger.info(f"🛡️ Universal Guardian Avatar fact-check: {request.text[:50]}...")
        
        try:
            # Use the existing fact-checking logic
            result = await self.fact_check_company_claim(request)
            
            # Customize the response for Guardian Avatar
            if result.ai_response:
                result.ai_response.bot_name = "Guardian Avatar 🛡️"
                result.ai_response.bot_type = "universal_avatar"
                
            # Update details to show it's from Guardian Avatar
            result.details.update({
                "bot_type": "universal_avatar",
                "original_company": original_company,
                "guardian_avatar_mode": True
            })
            
            logger.info(f"✅ Guardian Avatar check complete [{request_id}]")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Guardian Avatar failed [{request_id}]: {e}")
            
            # Fallback response
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return DetectionResult(
                content_type="text",
                is_synthetic=False,
                confidence=0.3,
                detection_method="guardian_avatar_error",
                details={
                    "error": str(e),
                    "bot_type": "universal_avatar",
                    "fallback_mode": True
                },
                timestamp=datetime.now().isoformat(),
                request_id=request_id,
                processing_time_ms=int(processing_time)
            )
    
    async def get_detection_stats(self) -> Dict:
        """Get detector statistics"""
        return {
            "status": "active",
            "capabilities": {
                "basic_text_detection": True,
                "basic_image_detection": True,
                "ai_fact_checking": self.ai_engine.openai_client is not None,
                "company_responses": True,
                "source_verification": True,
                "universal_guardian_avatar": True  # NEW
            },
            "supported_companies": list(self.ai_engine.company_personas.keys()),
            "supported_languages": ["de", "en"],
            "version": "1.1.0-guardian",
            "uptime": "active"
        }