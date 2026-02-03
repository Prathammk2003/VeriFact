"""
Claim Analyzer Service
LLM-powered claim extraction and verification
"""

import re
import requests
from typing import Dict, List, Optional
from .llm_reasoning import get_llm_service, SUPPORTED_MODELS


class ClaimAnalyzer:
    """
    Advanced claim extraction and analysis using LLMs
    Identifies verifiable claims and categorizes them
    """
    
    # Claim type definitions
    CLAIM_TYPES = {
        "statistical": "Claims involving numbers, percentages, or quantitative data",
        "factual": "Claims about events, people, or facts that can be verified",
        "causal": "Claims about cause-and-effect relationships",
        "predictive": "Claims about future outcomes or predictions",
        "comparative": "Claims comparing two or more things",
        "attribution": "Claims attributing statements to specific sources",
        "opinion": "Subjective statements presented as facts"
    }
    
    def __init__(self):
        self.llm_service = get_llm_service()
    
    def extract_claims_with_llm(self, text: str) -> Dict:
        """
        Use LLM to extract verifiable claims from text
        Returns structured claim data with types and verifiability scores
        """
        if not self.llm_service._check_ollama():
            return {
                "error": True,
                "error_message": "Ollama is not running. Start with 'ollama serve'",
                "claims": []
            }
        
        prompt = f"""You are an expert fact-checker. Analyze the following text and extract all verifiable claims.

TEXT TO ANALYZE:
{text[:2000]}

For each claim found, provide:
1. The exact claim text (quote from the article)
2. Claim type (statistical/factual/causal/predictive/comparative/attribution/opinion)
3. Verifiability score (0-100, how easy is it to fact-check this claim)
4. Key entities mentioned (people, organizations, places)
5. Suggested verification sources

Format your response as a structured list. For each claim:

CLAIM 1:
- Text: "..."
- Type: [type]
- Verifiability: [score]
- Entities: [list]
- Sources: [suggested sources to verify]

Extract up to 5 most important claims. Focus on claims that are:
- Specific and measurable
- Attributed to sources
- Contain dates, numbers, or statistics
- Make strong assertions

If no verifiable claims are found, state "No verifiable claims detected."
"""
        
        try:
            response = requests.post(
                f"{self.llm_service.ollama_url}/api/generate",
                json={
                    "model": self.llm_service.current_model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                llm_response = response.json().get("response", "")
                claims = self._parse_llm_claims(llm_response)
                
                return {
                    "error": False,
                    "model_used": self.llm_service.current_model,
                    "claims": claims,
                    "claim_count": len(claims),
                    "raw_analysis": llm_response
                }
            else:
                return {
                    "error": True,
                    "error_message": f"LLM request failed with status {response.status_code}",
                    "claims": []
                }
                
        except Exception as e:
            return {
                "error": True,
                "error_message": str(e),
                "claims": []
            }
    
    def _parse_llm_claims(self, response: str) -> List[Dict]:
        """Parse LLM response into structured claims"""
        claims = []
        
        # Split by CLAIM markers
        claim_blocks = re.split(r'CLAIM \d+:', response, flags=re.IGNORECASE)
        
        for block in claim_blocks[1:]:  # Skip first empty split
            claim = {}
            
            # Extract text
            text_match = re.search(r'Text:\s*"?([^"\n]+)"?', block, re.IGNORECASE)
            if text_match:
                claim["text"] = text_match.group(1).strip()
            
            # Extract type
            type_match = re.search(r'Type:\s*(\w+)', block, re.IGNORECASE)
            if type_match:
                claim["type"] = type_match.group(1).lower()
            
            # Extract verifiability
            verif_match = re.search(r'Verifiability:\s*(\d+)', block, re.IGNORECASE)
            if verif_match:
                claim["verifiability_score"] = int(verif_match.group(1))
            
            # Extract entities
            entities_match = re.search(r'Entities:\s*(.+?)(?=Sources:|$)', block, re.IGNORECASE | re.DOTALL)
            if entities_match:
                entities_text = entities_match.group(1).strip()
                claim["entities"] = [e.strip() for e in re.split(r'[,\n]', entities_text) if e.strip()]
            
            # Extract sources
            sources_match = re.search(r'Sources:\s*(.+?)(?=CLAIM|$)', block, re.IGNORECASE | re.DOTALL)
            if sources_match:
                sources_text = sources_match.group(1).strip()
                claim["suggested_sources"] = [s.strip() for s in re.split(r'[,\n]', sources_text) if s.strip()]
            
            if claim.get("text"):
                claims.append(claim)
        
        return claims
    
    def verify_claim(self, claim_text: str) -> Dict:
        """
        Verify a specific claim using LLM reasoning
        Returns verification result with confidence and sources
        """
        if not self.llm_service._check_ollama():
            return {
                "error": True,
                "error_message": "Ollama is not running",
                "verified": None
            }
        
        prompt = f"""You are a fact-checker. Analyze this claim and determine its accuracy.

CLAIM: "{claim_text}"

Provide:
1. VERDICT: True / False / Partially True / Unverifiable
2. CONFIDENCE: 0-100 (how confident are you in this verdict)
3. REASONING: Explain why you reached this verdict
4. EVIDENCE: What evidence supports or contradicts this claim
5. CONTEXT: Any important context that affects interpretation
6. RECOMMENDATIONS: What should readers verify before believing this

Be balanced and cite specific reasoning. If you cannot verify, explain why.
"""
        
        try:
            response = requests.post(
                f"{self.llm_service.ollama_url}/api/generate",
                json={
                    "model": self.llm_service.current_model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                llm_response = response.json().get("response", "")
                verification = self._parse_verification(llm_response)
                verification["claim"] = claim_text
                verification["model_used"] = self.llm_service.current_model
                verification["raw_analysis"] = llm_response
                return verification
            else:
                return {
                    "error": True,
                    "error_message": f"Request failed with status {response.status_code}"
                }
                
        except Exception as e:
            return {
                "error": True,
                "error_message": str(e)
            }
    
    def _parse_verification(self, response: str) -> Dict:
        """Parse verification response"""
        result = {"error": False}
        
        # Extract verdict
        verdict_match = re.search(r'VERDICT:\s*(.+?)(?=\n|CONFIDENCE)', response, re.IGNORECASE)
        if verdict_match:
            result["verdict"] = verdict_match.group(1).strip()
        
        # Extract confidence
        conf_match = re.search(r'CONFIDENCE:\s*(\d+)', response, re.IGNORECASE)
        if conf_match:
            result["confidence"] = int(conf_match.group(1))
        
        # Extract reasoning
        reasoning_match = re.search(r'REASONING:\s*(.+?)(?=EVIDENCE:|$)', response, re.IGNORECASE | re.DOTALL)
        if reasoning_match:
            result["reasoning"] = reasoning_match.group(1).strip()
        
        # Extract evidence
        evidence_match = re.search(r'EVIDENCE:\s*(.+?)(?=CONTEXT:|$)', response, re.IGNORECASE | re.DOTALL)
        if evidence_match:
            result["evidence"] = evidence_match.group(1).strip()
        
        # Extract context
        context_match = re.search(r'CONTEXT:\s*(.+?)(?=RECOMMENDATIONS:|$)', response, re.IGNORECASE | re.DOTALL)
        if context_match:
            result["context"] = context_match.group(1).strip()
        
        # Extract recommendations
        rec_match = re.search(r'RECOMMENDATIONS:\s*(.+?)$', response, re.IGNORECASE | re.DOTALL)
        if rec_match:
            result["recommendations"] = rec_match.group(1).strip()
        
        return result
    
    def get_claim_types(self) -> Dict:
        """Return available claim types and descriptions"""
        return self.CLAIM_TYPES


# Singleton instance
_claim_analyzer = None

def get_claim_analyzer() -> ClaimAnalyzer:
    """Get or create claim analyzer instance"""
    global _claim_analyzer
    if _claim_analyzer is None:
        _claim_analyzer = ClaimAnalyzer()
    return _claim_analyzer
