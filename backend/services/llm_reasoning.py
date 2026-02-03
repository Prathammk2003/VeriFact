"""
LLM Reasoning Service
Provides deep AI-powered explanations using language models
Supports multiple Ollama models with dynamic selection
"""

import os
import re
from typing import Dict, Optional, List, Generator
import requests


# Supported LLM models configuration
SUPPORTED_MODELS = {
    "mistral": {
        "name": "Mistral 7B",
        "description": "Fast and balanced model, good for general analysis",
        "size": "4.1GB",
        "speed": "fast",
        "quality": "good"
    },
    "llama3": {
        "name": "Llama 3 8B",
        "description": "Meta's latest model, excellent reasoning capabilities",
        "size": "4.7GB",
        "speed": "medium",
        "quality": "excellent"
    },
    "llama3.1": {
        "name": "Llama 3.1 8B",
        "description": "Updated Llama with improved instruction following",
        "size": "4.7GB",
        "speed": "medium",
        "quality": "excellent"
    },
    "gemma2": {
        "name": "Gemma 2 9B",
        "description": "Google's efficient model, great for factual analysis",
        "size": "5.5GB",
        "speed": "medium",
        "quality": "very good"
    },
    "phi3": {
        "name": "Phi-3 Mini",
        "description": "Microsoft's compact model, very fast responses",
        "size": "2.2GB",
        "speed": "very fast",
        "quality": "good"
    },
    "qwen2": {
        "name": "Qwen 2 7B",
        "description": "Alibaba's model, strong multilingual support",
        "size": "4.4GB",
        "speed": "fast",
        "quality": "very good"
    }
}


class LLMReasoningService:
    """
    Advanced reasoning service using LLMs for deep explanations
    Supports multiple Ollama models with dynamic selection
    """
    
    def __init__(self):
        """Initialize LLM service with Ollama and default model"""
        self.ollama_url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
        self.current_model = os.getenv("DEFAULT_LLM_MODEL", "mistral")
        self._installed_models_cache = None
        self._cache_timestamp = 0
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is running and available"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def get_installed_models(self, force_refresh: bool = False) -> List[Dict]:
        """
        Get list of models installed in Ollama
        Returns list with model info and whether they're supported
        """
        import time
        
        # Cache for 30 seconds
        if not force_refresh and self._installed_models_cache and (time.time() - self._cache_timestamp < 30):
            return self._installed_models_cache
        
        if not self._check_ollama():
            return []
        
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                installed = []
                
                for model in data.get("models", []):
                    model_name = model.get("name", "").split(":")[0]  # Remove tag
                    model_info = {
                        "id": model_name,
                        "full_name": model.get("name", ""),
                        "size": model.get("size", 0),
                        "modified_at": model.get("modified_at", ""),
                        "is_supported": model_name in SUPPORTED_MODELS,
                        "details": SUPPORTED_MODELS.get(model_name, {
                            "name": model_name.title(),
                            "description": "Custom model",
                            "speed": "unknown",
                            "quality": "unknown"
                        })
                    }
                    installed.append(model_info)
                
                self._installed_models_cache = installed
                self._cache_timestamp = time.time()
                return installed
        except Exception as e:
            print(f"Error getting installed models: {e}")
        
        return []
    
    def get_available_models(self) -> Dict:
        """
        Get all supported models with their installation status
        """
        installed = self.get_installed_models()
        installed_ids = {m["id"] for m in installed}
        
        models = []
        for model_id, info in SUPPORTED_MODELS.items():
            models.append({
                "id": model_id,
                "installed": model_id in installed_ids,
                **info
            })
        
        return {
            "current_model": self.current_model,
            "ollama_running": self._check_ollama(),
            "models": models
        }
    
    def set_model(self, model_name: str) -> Dict:
        """
        Set the active model for analysis
        Returns success status and model info
        """
        # Check if model is installed
        installed = self.get_installed_models(force_refresh=True)
        installed_ids = {m["id"] for m in installed}
        
        if model_name not in installed_ids:
            return {
                "success": False,
                "error": f"Model '{model_name}' is not installed. Run 'ollama pull {model_name}' to install it.",
                "current_model": self.current_model
            }
        
        self.current_model = model_name
        model_info = SUPPORTED_MODELS.get(model_name, {"name": model_name})
        
        return {
            "success": True,
            "message": f"Successfully switched to {model_info.get('name', model_name)}",
            "current_model": self.current_model,
            "model_info": model_info
        }

    
    def generate_deep_analysis(
        self,
        text: str,
        credibility_score: float,
        bias_direction: str,
        bias_intensity: float,
        emotions: Dict,
        sensationalism: Dict
    ) -> Dict:
        """
        Generate a comprehensive AI-powered analysis report using Ollama
        Returns error if Ollama is not available
        """
        # Re-check Ollama availability each time
        if not self._check_ollama():
            return {
                "error": True,
                "error_message": "Ollama is not running. Please start Ollama to use AI explanations. Run 'ollama serve' in terminal.",
                "provider": None,
                "deep_analysis": None,
                "sections": None,
                "confidence": 0
            }
        
        return self._ollama_analysis(
            text, credibility_score, bias_direction,
            bias_intensity, emotions, sensationalism
        )
    
    def _build_analysis_prompt(
        self,
        text: str,
        credibility_score: float,
        bias_direction: str,
        bias_intensity: float,
        emotions: Dict,
        sensationalism: Dict
    ) -> str:
        """Build the prompt for LLM analysis"""
        
        dominant_emotion = emotions.get("dominant_emotion", "neutral")
        manipulation_score = emotions.get("manipulation_score", 0)
        sensationalism_score = sensationalism.get("score", 0)
        
        prompt = f"""You are an expert media analyst specializing in detecting misinformation, bias, and manipulation in news articles.

Analyze the following article and provide a detailed, professional assessment.

## Article Text (first 1000 characters):
{text[:1000]}

## Analysis Scores from ML Models:
- Credibility Score: {credibility_score:.1f}% (100 = fully credible, 0 = not credible)
- Bias Direction: {bias_direction} (intensity: {bias_intensity:.1f}%)
- Dominant Emotion: {dominant_emotion}
- Manipulation Score: {manipulation_score:.1f}%
- Sensationalism Score: {sensationalism_score:.1f}%

## Your Task:
Provide a comprehensive analysis that includes:

1. **Executive Summary** (2-3 sentences explaining the overall assessment)

2. **Credibility Analysis**: 
   - Why does this article score {credibility_score:.0f}% on credibility?
   - What specific elements increase or decrease trust?
   - Are sources cited? Are claims verifiable?

3. **Bias Breakdown**:
   - Explain the {bias_direction} bias with specific examples from the text
   - Identify loaded language, framing techniques, or omissions

4. **Emotional Manipulation Assessment**:
   - How does the article use the "{dominant_emotion}" emotion?
   - What persuasion techniques are employed?
   - Is the emotional content appropriate for the topic?

5. **Red Flags** (bullet points of concerning elements)

6. **Recommendations for Readers** (what should readers do before believing this?)

Format your response in clear sections with headers. Be specific and cite examples from the text."""

        return prompt
    
    def _openai_analysis(self, text: str, credibility_score: float,
                         bias_direction: str, bias_intensity: float,
                         emotions: Dict, sensationalism: Dict) -> Dict:
        """Generate analysis using OpenAI API"""
        try:
            import openai
            
            prompt = self._build_analysis_prompt(
                text, credibility_score, bias_direction,
                bias_intensity, emotions, sensationalism
            )
            
            client = openai.OpenAI(api_key=self.openai_key)
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert news analyst."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            analysis_text = response.choices[0].message.content
            
            return {
                "provider": "OpenAI GPT-4o-mini",
                "deep_analysis": analysis_text,
                "sections": self._parse_sections(analysis_text),
                "confidence": 95
            }
            
        except Exception as e:
            print(f"OpenAI error: {e}")
            return self._local_analysis(
                text, credibility_score, bias_direction,
                bias_intensity, emotions, sensationalism
            )
    
    def _ollama_analysis(self, text: str, credibility_score: float,
                         bias_direction: str, bias_intensity: float,
                         emotions: Dict, sensationalism: Dict,
                         model_override: str = None) -> Dict:
        """Generate analysis using local Ollama with selected model"""
        model_to_use = model_override or self.current_model
        model_info = SUPPORTED_MODELS.get(model_to_use, {"name": model_to_use})
        
        try:
            prompt = self._build_analysis_prompt(
                text, credibility_score, bias_direction,
                bias_intensity, emotions, sensationalism
            )
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": model_to_use,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=120  # Increased timeout for larger models
            )
            
            if response.status_code == 200:
                analysis_text = response.json().get("response", "")
                
                return {
                    "error": False,
                    "provider": f"Ollama ({model_info.get('name', model_to_use)})",
                    "model_used": model_to_use,
                    "deep_analysis": analysis_text,
                    "sections": self._parse_sections(analysis_text),
                    "confidence": 85
                }
            else:
                return {
                    "error": True,
                    "error_message": f"Ollama request failed with status {response.status_code}. Make sure '{model_to_use}' is installed. Run 'ollama pull {model_to_use}' to install it.",
                    "provider": None,
                    "model_used": model_to_use,
                    "deep_analysis": None,
                    "sections": None,
                    "confidence": 0
                }
                
        except requests.exceptions.Timeout:
            return {
                "error": True,
                "error_message": f"Ollama request timed out. The model '{model_to_use}' may be loading or the request is too large.",
                "provider": None,
                "model_used": model_to_use,
                "deep_analysis": None,
                "sections": None,
                "confidence": 0
            }
        except Exception as e:
            print(f"Ollama error: {e}")
            return {
                "error": True,
                "error_message": f"Ollama error: {str(e)}",
                "provider": None,
                "model_used": model_to_use,
                "deep_analysis": None,
                "sections": None,
                "confidence": 0
            }
    
    def generate_streaming_analysis(
        self,
        text: str,
        credibility_score: float,
        bias_direction: str,
        bias_intensity: float,
        emotions: Dict,
        sensationalism: Dict,
        model_override: str = None
    ) -> Generator[str, None, None]:
        """
        Generate analysis with streaming response
        Yields chunks of text as they are generated
        """
        model_to_use = model_override or self.current_model
        
        if not self._check_ollama():
            yield '{"error": true, "error_message": "Ollama is not running"}'
            return
        
        prompt = self._build_analysis_prompt(
            text, credibility_score, bias_direction,
            bias_intensity, emotions, sensationalism
        )
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": model_to_use,
                    "prompt": prompt,
                    "stream": True
                },
                stream=True,
                timeout=120
            )
            
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        import json
                        chunk = json.loads(line)
                        if chunk.get("response"):
                            yield chunk["response"]
                        if chunk.get("done"):
                            break
            else:
                yield f'{{"error": true, "error_message": "Request failed with status {response.status_code}"}}'
                
        except Exception as e:
            yield f'{{"error": true, "error_message": "Streaming error: {str(e)}"}}'

    
    def _local_analysis(self, text: str, credibility_score: float,
                        bias_direction: str, bias_intensity: float,
                        emotions: Dict, sensationalism: Dict) -> Dict:
        """
        Generate analysis using local rule-based system
        Fallback when LLM APIs are not available
        """
        dominant_emotion = emotions.get("dominant_emotion", "neutral")
        manipulation_score = emotions.get("manipulation_score", 0)
        sensationalism_score = sensationalism.get("score", 0)
        
        # Build executive summary
        if credibility_score >= 70:
            cred_assessment = "appears to be relatively credible"
        elif credibility_score >= 40:
            cred_assessment = "shows mixed credibility signals"
        else:
            cred_assessment = "raises significant credibility concerns"
        
        if bias_direction == "neutral":
            bias_assessment = "maintains a relatively balanced perspective"
        else:
            bias_assessment = f"shows a {bias_direction}-leaning bias at {bias_intensity:.0f}% intensity"
        
        executive_summary = f"This article {cred_assessment} with a score of {credibility_score:.0f}%. The content {bias_assessment}. The dominant emotional tone is '{dominant_emotion}' with a manipulation score of {manipulation_score:.0f}%."
        
        # Credibility analysis
        credibility_analysis = self._analyze_credibility_factors(text, credibility_score)
        
        # Bias analysis
        bias_analysis = self._analyze_bias_factors(text, bias_direction, bias_intensity)
        
        # Emotional analysis
        emotion_analysis = self._analyze_emotion_factors(text, emotions, sensationalism)
        
        # Red flags
        red_flags = self._identify_red_flags(text, credibility_score, sensationalism_score)
        
        # Recommendations
        recommendations = self._generate_recommendations(credibility_score, bias_direction, manipulation_score)
        
        # Combine into full analysis
        full_analysis = f"""## Executive Summary
{executive_summary}

## Credibility Analysis
{credibility_analysis}

## Bias Breakdown
{bias_analysis}

## Emotional Manipulation Assessment
{emotion_analysis}

## Red Flags
{chr(10).join('- ' + flag for flag in red_flags)}

## Recommendations for Readers
{chr(10).join('- ' + rec for rec in recommendations)}"""
        
        return {
            "provider": "Local Analysis Engine",
            "deep_analysis": full_analysis,
            "sections": {
                "executive_summary": executive_summary,
                "credibility_analysis": credibility_analysis,
                "bias_breakdown": bias_analysis,
                "emotional_assessment": emotion_analysis,
                "red_flags": red_flags,
                "recommendations": recommendations
            },
            "confidence": 70
        }
    
    def _analyze_credibility_factors(self, text: str, score: float) -> str:
        """Analyze credibility factors in text"""
        factors = []
        
        # Check for source citations
        if any(phrase in text.lower() for phrase in ["according to", "study by", "research from", "published in"]):
            factors.append("The article cites external sources, which adds credibility.")
        else:
            factors.append("The article lacks clear source citations, reducing verifiability.")
        
        # Check for specific data
        if re.search(r'\d+\s*%|\d+\s*(million|billion)', text):
            factors.append("Contains specific statistical data that can be fact-checked.")
        
        # Check for hedging language
        hedging = ["may", "might", "could", "possibly", "allegedly", "reportedly"]
        if any(word in text.lower() for word in hedging):
            factors.append("Uses hedging language appropriately, indicating uncertainty where present.")
        
        # Check for absolute claims
        absolutes = ["always", "never", "everyone", "no one", "proven", "guaranteed"]
        if any(word in text.lower() for word in absolutes):
            factors.append("Contains absolute claims that should be verified carefully.")
        
        return " ".join(factors) if factors else "Standard news article format without notable credibility indicators."
    
    def _analyze_bias_factors(self, text: str, direction: str, intensity: float) -> str:
        """Analyze bias factors in text"""
        if direction == "neutral":
            return "The article maintains a balanced perspective without strong ideological leaning. Language appears to be relatively objective."
        
        analysis = f"The article demonstrates a {direction}-leaning perspective at {intensity:.0f}% intensity. "
        
        if direction == "left":
            analysis += "This may manifest through emphasis on progressive viewpoints, social justice framing, or critical coverage of conservative positions."
        elif direction == "right":
            analysis += "This may manifest through emphasis on traditional values, economic conservatism, or critical coverage of progressive positions."
        
        return analysis
    
    def _analyze_emotion_factors(self, text: str, emotions: Dict, sensationalism: Dict) -> str:
        """Analyze emotional manipulation in text"""
        dominant = emotions.get("dominant_emotion", "neutral")
        manipulation = emotions.get("manipulation_score", 0)
        sens_score = sensationalism.get("score", 0)
        
        analysis = f"The article's dominant emotional tone is '{dominant}'. "
        
        if manipulation > 50:
            analysis += f"With a manipulation score of {manipulation:.0f}%, the article appears to use emotional language strategically to influence readers. "
        elif manipulation > 25:
            analysis += f"The manipulation score of {manipulation:.0f}% suggests moderate use of emotional persuasion techniques. "
        else:
            analysis += "The emotional content appears proportionate to the subject matter. "
        
        if sens_score > 50:
            analysis += "High sensationalism detected - the article may be exaggerating for effect."
        
        return analysis
    
    def _identify_red_flags(self, text: str, cred_score: float, sens_score: float) -> list:
        """Identify red flags in the article"""
        flags = []
        text_lower = text.lower()
        
        if cred_score < 30:
            flags.append("Very low credibility score indicates potential misinformation")
        
        if sens_score > 60:
            flags.append("High sensationalism - may be clickbait or exaggerated content")
        
        if "breaking" in text_lower and "exclusive" in text_lower:
            flags.append("Claims exclusivity - verify with other sources")
        
        if re.search(r'they don\'t want you to know|hidden truth|cover.?up', text_lower):
            flags.append("Uses conspiracy-style language patterns")
        
        if text.count("!") > 3:
            flags.append("Excessive exclamation marks suggest emotional manipulation")
        
        if re.search(r'URGENT|SHOCKING|BREAKING', text):
            flags.append("Uses ALL CAPS for emphasis - common in sensational content")
        
        if not flags:
            flags.append("No major red flags detected")
        
        return flags
    
    def _generate_recommendations(self, cred_score: float, bias: str, manipulation: float) -> list:
        """Generate reader recommendations"""
        recs = []
        
        if cred_score < 50:
            recs.append("Cross-reference claims with established news sources before sharing")
            recs.append("Search for the original source of any cited studies or data")
        
        if bias != "neutral":
            recs.append(f"Be aware of the {bias}-leaning perspective when forming opinions")
            recs.append("Seek out coverage from sources with different viewpoints for balance")
        
        if manipulation > 40:
            recs.append("Notice the emotional appeals and evaluate claims based on evidence, not feelings")
        
        recs.append("Check the publication date to ensure information is current")
        recs.append("Verify the author's credentials and the publication's reputation")
        
        return recs[:5]  # Limit to 5 recommendations
    
    def _parse_sections(self, text: str) -> Dict:
        """Parse LLM response into sections"""
        sections = {}
        current_section = "intro"
        current_content = []
        
        for line in text.split('\n'):
            if line.startswith('##'):
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                current_section = line.replace('#', '').strip().lower().replace(' ', '_')
                current_content = []
            else:
                current_content.append(line)
        
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections


# Singleton instance
_llm_service = None

def get_llm_service() -> LLMReasoningService:
    """Get or create LLM service instance"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMReasoningService()
    return _llm_service
