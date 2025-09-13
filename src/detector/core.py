"""
Core misinformation detection functionality.
"""

import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import structlog
import uuid
import re

# from google.cloud import aiplatform  # Commented for demo
from pydantic import BaseModel

logger = structlog.get_logger()


class DetectionRequest(BaseModel):
    """Request model for misinformation detection."""
    content: str
    content_type: str = "text"  # text, image, video, url
    source_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class DetectionResult(BaseModel):
    """Result model for misinformation detection."""
    is_suspicious: bool
    confidence_score: float  # 0.0 to 1.0
    risk_level: str = "medium"  # low, medium, high
    risk_factors: List[str] = []
    credibility_indicators: List[str] = []
    source_analysis: Optional[Dict[str, Any]] = None
    explanation: str = ""
    recommendations: List[str] = []
    timestamp: datetime
    detection_id: str
    flags: Optional[List[Dict[str, str]]] = []
    analysis: Optional[Dict[str, Any]] = None
    educational_content: Optional[Dict[str, Any]] = None


class MisinformationDetector:
    """Main class for detecting misinformation using AI."""
    
    def __init__(self, project_id: str = "demo-project", location: str = "us-central1"):
        """Initialize the misinformation detector."""
        self.project_id = project_id
        self.location = location
        
        # For demo purposes, we'll use simplified analysis
        # In production, these would connect to real AI services
        
        logger.info("MisinformationDetector initialized (demo mode)", 
                   project_id=project_id, location=location)
    
    async def detect(self, request: DetectionRequest) -> DetectionResult:
        """
        Detect potential misinformation in the provided content.
        
        Args:
            request: DetectionRequest containing content and metadata
            
        Returns:
            DetectionResult with analysis and recommendations
        """
        detection_id = self._generate_detection_id()
        timestamp = datetime.utcnow()
        
        logger.info("Starting misinformation detection (demo)", 
                   detection_id=detection_id, 
                   content_type=request.content_type)
        
        try:
            # Simulate processing time
            await asyncio.sleep(1.5)
            
            # Simple demo analysis based on content patterns
            content_analysis = self._analyze_content_demo(request.content)
            source_analysis = self._analyze_source_demo(request.source_url) if request.source_url else None
            
            # Calculate overall suspicious score
            is_suspicious, confidence_score = self._calculate_suspicion_score(
                content_analysis, source_analysis
            )
            
            # Determine risk level
            if confidence_score < 0.3:
                risk_level = "low"
            elif confidence_score < 0.7:
                risk_level = "medium"
            else:
                risk_level = "high"
            
            # Extract risk factors and credibility indicators
            risk_factors = self._extract_risk_factors(content_analysis, source_analysis)
            credibility_indicators = self._extract_credibility_indicators(
                content_analysis, source_analysis
            )
            
            # Generate explanation and recommendations
            explanation = self._generate_explanation_demo(content_analysis, is_suspicious)
            recommendations = self._generate_recommendations(
                is_suspicious, risk_factors, credibility_indicators
            )
            
            # Create flags for the UI
            flags = self._generate_flags_demo(content_analysis, source_analysis)
            
            result = DetectionResult(
                is_suspicious=is_suspicious,
                confidence_score=confidence_score,
                risk_level=risk_level,
                risk_factors=risk_factors,
                credibility_indicators=credibility_indicators,
                source_analysis=source_analysis,
                explanation=explanation,
                recommendations=recommendations,
                timestamp=timestamp,
                detection_id=detection_id,
                flags=flags,
                analysis={"summary": f"Analyzed {len(request.content)} characters of {request.content_type} content"},
                educational_content={"insights": [{"title": "Critical Thinking Tip", "description": "Always verify information from multiple credible sources before sharing."}]}
            )
            
            logger.info("Misinformation detection completed (demo)", 
                       detection_id=detection_id,
                       is_suspicious=is_suspicious,
                       confidence_score=confidence_score)
            
            return result
            
        except Exception as e:
            logger.error("Error during misinformation detection", 
                        detection_id=detection_id, 
                        error=str(e))
            raise
    
    def _generate_detection_id(self) -> str:
        """Generate a unique detection ID."""
        return f"det_{uuid.uuid4().hex[:8]}"
    
    def _analyze_content_demo(self, content: str) -> Dict[str, Any]:
        """Demo content analysis using simple pattern matching."""
        content_lower = content.lower()
        
        # Simple keyword-based analysis
        suspicious_keywords = ['breaking', 'shocking', 'unbelievable', 'secret', 'exposed', 'truth revealed', 'mainstream media']
        emotional_keywords = ['amazing', 'incredible', 'outrageous', 'disgusting', 'terrifying', 'must read']
        credible_keywords = ['study shows', 'research indicates', 'according to experts', 'peer reviewed']
        
        suspicious_count = sum(1 for keyword in suspicious_keywords if keyword in content_lower)
        emotional_count = sum(1 for keyword in emotional_keywords if keyword in content_lower)
        credible_count = sum(1 for keyword in credible_keywords if keyword in content_lower)
        
        # Simple scoring
        suspicion_score = min((suspicious_count * 0.3 + emotional_count * 0.2) / max(len(content.split()) / 100, 1), 1.0)
        
        return {
            'suspicion_score': suspicion_score,
            'emotional_language_score': min(emotional_count * 0.2, 1.0),
            'clickbait_score': min(suspicious_count * 0.25, 1.0),
            'factual_claims_unverified': max(0, suspicious_count - credible_count),
            'bias_score': min(suspicious_count * 0.15, 1.0),
            'fact_check_references': credible_count,
            'scientific_sources': credible_count,
            'balanced_perspective': credible_count > 0 and suspicious_count < credible_count,
            'expert_quotes': credible_count
        }
    
    def _analyze_source_demo(self, source_url: str) -> Dict[str, Any]:
        """Demo source analysis based on URL patterns."""
        if not source_url:
            return {}
        
        # Simple domain reputation based on common patterns
        domain = source_url.lower()
        
        trusted_domains = ['.edu', '.gov', 'reuters.com', 'bbc.com', 'npr.org', 'apnews.com']
        suspicious_domains = ['.tk', '.ml', 'bit.ly', 'tinyurl.com']
        
        domain_reputation = 0.8  # default
        if any(trusted in domain for trusted in trusted_domains):
            domain_reputation = 0.9
        elif any(suspicious in domain for suspicious in suspicious_domains):
            domain_reputation = 0.3
        
        return {
            'credibility_score': domain_reputation,
            'domain_reputation': domain_reputation,
            'author_verified': domain_reputation > 0.7,
            'recent_creation': domain_reputation < 0.5,
            'established_publication': domain_reputation > 0.8,
            'editorial_standards': domain_reputation > 0.7
        }
    
    def _generate_explanation_demo(self, content_analysis: Dict[str, Any], is_suspicious: bool) -> str:
        """Generate a simple explanation for the demo."""
        if is_suspicious:
            return "This content shows patterns commonly associated with misinformation, including emotional language and unverified claims. Please verify through additional sources."
        else:
            return "This content appears to follow credible reporting patterns. However, always cross-check important information with multiple sources."
    
    def _generate_flags_demo(self, content_analysis: Dict[str, Any], source_analysis: Optional[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Generate flags for the demo UI."""
        flags = []
        
        if content_analysis.get('emotional_language_score', 0) > 0.5:
            flags.append({"type": "Emotional Language", "description": "Content uses highly emotional language that may bias judgment"})
        
        if content_analysis.get('clickbait_score', 0) > 0.5:
            flags.append({"type": "Clickbait Patterns", "description": "Headlines or content show clickbait characteristics"})
        
        if content_analysis.get('factual_claims_unverified', 0) > 0:
            flags.append({"type": "Unverified Claims", "description": "Contains claims that need verification"})
        
        if source_analysis and source_analysis.get('domain_reputation', 1.0) < 0.6:
            flags.append({"type": "Source Concerns", "description": "The source domain has credibility concerns"})
        
        return flags
    
    def _calculate_suspicion_score(
        self, 
        content_analysis: Dict[str, Any], 
        source_analysis: Optional[Dict[str, Any]]
    ) -> tuple[bool, float]:
        """
        Calculate overall suspicion score based on content and source analysis.
        
        Returns:
            Tuple of (is_suspicious, confidence_score)
        """
        content_score = content_analysis.get("suspicion_score", 0.0)
        source_score = source_analysis.get("credibility_score", 1.0) if source_analysis else 0.8
        
        # Weighted combination (content analysis is more important)
        combined_score = (content_score * 0.7) + ((1.0 - source_score) * 0.3)
        
        # Consider suspicious if score > 0.6
        is_suspicious = combined_score > 0.6
        
        return is_suspicious, min(combined_score, 1.0)
    
    def _extract_risk_factors(
        self, 
        content_analysis: Dict[str, Any], 
        source_analysis: Optional[Dict[str, Any]]
    ) -> List[str]:
        """Extract risk factors from analysis results."""
        risk_factors = []
        
        # Content-based risk factors
        if content_analysis.get("emotional_language_score", 0) > 0.7:
            risk_factors.append("High emotional language detected")
        
        if content_analysis.get("clickbait_score", 0) > 0.6:
            risk_factors.append("Clickbait-style language patterns")
        
        if content_analysis.get("factual_claims_unverified", 0) > 0:
            risk_factors.append("Unverified factual claims")
        
        if content_analysis.get("bias_score", 0) > 0.7:
            risk_factors.append("Strong bias indicators")
        
        # Source-based risk factors
        if source_analysis:
            if source_analysis.get("domain_reputation", 1.0) < 0.4:
                risk_factors.append("Low domain reputation")
            
            if not source_analysis.get("author_verified", True):
                risk_factors.append("Unverified author")
            
            if source_analysis.get("recent_creation", False):
                risk_factors.append("Recently created source")
        
        return risk_factors
    
    def _extract_credibility_indicators(
        self, 
        content_analysis: Dict[str, Any], 
        source_analysis: Optional[Dict[str, Any]]
    ) -> List[str]:
        """Extract credibility indicators from analysis results."""
        indicators = []
        
        # Content-based credibility indicators
        if content_analysis.get("fact_check_references", 0) > 0:
            indicators.append("Contains fact-check references")
        
        if content_analysis.get("scientific_sources", 0) > 0:
            indicators.append("References scientific sources")
        
        if content_analysis.get("balanced_perspective", False):
            indicators.append("Presents balanced perspective")
        
        if content_analysis.get("expert_quotes", 0) > 0:
            indicators.append("Includes expert opinions")
        
        # Source-based credibility indicators
        if source_analysis:
            if source_analysis.get("domain_reputation", 0) > 0.8:
                indicators.append("High domain reputation")
            
            if source_analysis.get("established_publication", False):
                indicators.append("Established publication")
            
            if source_analysis.get("editorial_standards", False):
                indicators.append("Clear editorial standards")
        
        return indicators
    
    def _generate_recommendations(
        self, 
        is_suspicious: bool, 
        risk_factors: List[str], 
        credibility_indicators: List[str]
    ) -> List[str]:
        """Generate actionable recommendations for users."""
        recommendations = []
        
        if is_suspicious:
            recommendations.extend([
                "Verify this information through multiple credible sources",
                "Check if the claims are supported by evidence",
                "Look for expert opinions on this topic",
                "Be cautious about sharing this content"
            ])
            
            if "High emotional language detected" in risk_factors:
                recommendations.append("Be aware of emotional manipulation tactics")
            
            if "Unverified factual claims" in risk_factors:
                recommendations.append("Cross-reference specific claims with fact-checking websites")
        
        else:
            recommendations.extend([
                "This content appears more credible, but always verify important information",
                "Consider the source's expertise and potential biases",
                "Look for additional perspectives on complex topics"
            ])
        
        # Always include general media literacy tips
        recommendations.extend([
            "Check the publication date for currency",
            "Evaluate the author's credentials and expertise",
            "Consider the source's potential motivations"
        ])
        
        return recommendations