# AI Models for Medical Analysis
# API-based integration with MedLLaMA2 and other medical AI models

import requests
import json
import time
from typing import Dict, Optional, List
import streamlit as st

class MedLLaMA2API:
    """
    API wrapper for MedLLaMA2 medical AI model
    Supports multiple API providers for redundancy
    """
    
    def __init__(self, api_provider="huggingface", api_key=None):
        self.api_provider = api_provider
        self.api_key = api_key
        self.cache = {}  # Simple response caching
        
        # API endpoints for different providers
        self.endpoints = {
            "huggingface": "https://api-inference.huggingface.co/models/lianggq/llama-2-7b-chat-med",
            "deepinfra": "https://api.deepinfra.com/v1/openai/chat/completions",
            "replicate": "https://api.replicate.com/v1/predictions"
        }
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests"""
        if self.api_provider == "huggingface":
            return {"Authorization": f"Bearer {self.api_key}"}
        elif self.api_provider == "deepinfra":
            return {"Authorization": f"Bearer {self.api_key}"}
        return {}
    
    def _create_medical_prompt(self, drug1: str, drug2: str, interaction_data: Dict) -> str:
        """Create optimized medical prompt for drug interaction analysis"""
        return f"""
        As a medical AI assistant specialized in pharmacology, analyze this drug interaction:

        Drug 1: {drug1}
        Drug 2: {drug2}
        Known Interaction: {interaction_data.get('description', 'Unknown')}
        Severity: {interaction_data.get('severity', 'Unknown')}

        Please provide a concise medical analysis including:
        1. Mechanism of interaction (pharmacological basis)
        2. Clinical significance and risks
        3. Patient management recommendations
        4. Alternative therapeutic options if applicable

        Keep response under 300 words and medically accurate.
        """
    
    def analyze_drug_interaction(self, drug1: str, drug2: str, interaction_data: Dict) -> str:
        """
        Analyze drug interaction using MedLLaMA2 API
        
        Args:
            drug1: First drug name
            drug2: Second drug name  
            interaction_data: Known interaction information
            
        Returns:
            AI-generated analysis of the interaction
        """
        # Check cache first
        cache_key = f"{drug1.lower()}_{drug2.lower()}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        prompt = self._create_medical_prompt(drug1, drug2, interaction_data)
        
        try:
            if self.api_provider == "huggingface":
                response = self._call_huggingface_api(prompt)
            elif self.api_provider == "deepinfra":
                response = self._call_deepinfra_api(prompt)
            else:
                response = "API provider not configured"
            
            # If API fails, provide fallback analysis
            if "API key required" in response or "Error" in response or "unavailable" in response:
                response = self._generate_fallback_analysis(drug1, drug2, interaction_data)
            
            # Cache the response
            self.cache[cache_key] = response
            return response
            
        except Exception as e:
            return self._generate_fallback_analysis(drug1, drug2, interaction_data)
    
    def _generate_fallback_analysis(self, drug1: str, drug2: str, interaction_data: Dict) -> str:
        """Generate basic analysis when AI API is unavailable"""
        severity = interaction_data.get('severity', 'unknown')
        description = interaction_data.get('description', 'Unknown interaction')
        
        if severity == 'major':
            risk_level = "HIGH RISK"
            recommendation = "Immediate medical consultation required. Consider alternative medications."
        elif severity == 'moderate':
            risk_level = "MODERATE RISK"
            recommendation = "Monitor closely and consult healthcare provider. May require dosage adjustment."
        else:
            risk_level = "LOW RISK"
            recommendation = "Monitor for any adverse effects. Continue as prescribed unless symptoms occur."
        
        return f"""
**Medical Analysis (Fallback Mode)**

**Interaction:** {drug1} + {drug2}
**Risk Level:** {risk_level}
**Mechanism:** {description}

**Clinical Significance:**
This interaction may affect drug metabolism, absorption, or elimination, potentially leading to increased or decreased drug effects.

**Recommendations:**
{recommendation}

**Patient Management:**
- Monitor for signs of adverse effects
- Report any unusual symptoms to healthcare provider
- Consider therapeutic drug monitoring if available
- Maintain regular follow-up appointments

*Note: This is a basic analysis. For detailed pharmacological information, please configure an API key or consult medical literature.*
        """.strip()
    
    def _call_huggingface_api(self, prompt: str) -> str:
        """Call Hugging Face Inference API"""
        headers = self._get_headers()
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 300,
                "temperature": 0.3,
                "return_full_text": False
            }
        }
        
        try:
            response = requests.post(
                self.endpoints["huggingface"],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get("generated_text", "No response generated")
                return str(result)
            elif response.status_code == 401:
                return "API key required. Please enter your Hugging Face API key in the sidebar."
            elif response.status_code == 429:
                return "Rate limit exceeded. Please wait a moment and try again."
            else:
                return f"API Error: {response.status_code} - {response.text}"
        except requests.exceptions.Timeout:
            return "API request timed out. Please check your internet connection."
        except requests.exceptions.ConnectionError:
            return "Connection error. Please check your internet connection."
        except Exception as e:
            return f"Unexpected error: {str(e)}"
    
    def _call_deepinfra_api(self, prompt: str) -> str:
        """Call DeepInfra API (OpenAI compatible)"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "meta-llama/Llama-2-70b-chat-hf",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 300,
            "temperature": 0.3
        }
        
        response = requests.post(
            self.endpoints["deepinfra"],
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            return f"API Error: {response.status_code} - {response.text}"
    
    def get_drug_info(self, drug_name: str) -> str:
        """Get general information about a drug"""
        prompt = f"""
        Provide a brief medical overview of {drug_name} including:
        1. Drug class/category
        2. Primary uses
        3. Common side effects
        4. Important precautions
        
        Keep response under 200 words.
        """
        
        try:
            if self.api_provider == "huggingface":
                return self._call_huggingface_api(prompt)
            elif self.api_provider == "deepinfra":
                return self._call_deepinfra_api(prompt)
            return "API not configured"
        except Exception as e:
            return f"Drug information unavailable: {str(e)}"
    
    def suggest_alternatives(self, problematic_drugs: List[str], condition: str = "") -> str:
        """Suggest alternative drugs for problematic combinations"""
        drugs_str = ", ".join(problematic_drugs)
        prompt = f"""
        Suggest safer alternative medications for: {drugs_str}
        Condition: {condition if condition else "General use"}
        
        Provide 2-3 alternative options with brief explanations.
        Keep response under 250 words.
        """
        
        try:
            if self.api_provider == "huggingface":
                return self._call_huggingface_api(prompt)
            elif self.api_provider == "deepinfra":
                return self._call_deepinfra_api(prompt)
            return "Alternative suggestions unavailable"
        except Exception as e:
            return f"Alternative suggestions unavailable: {str(e)}"

class AIDrugAnalyzer:
    """
    Main AI analyzer class that integrates with the existing system
    """
    
    def __init__(self, api_key: str = None):
        self.medllama = MedLLaMA2API(api_key=api_key)
        self.analysis_cache = {}
    
    def analyze_interaction(self, drug1: str, drug2: str, interaction_data: Dict) -> Dict:
        """
        Comprehensive analysis of drug interaction
        
        Returns:
            Dictionary with analysis results
        """
        analysis = self.medllama.analyze_drug_interaction(drug1, drug2, interaction_data)
        
        return {
            "ai_analysis": analysis,
            "confidence": self._calculate_confidence(analysis),
            "timestamp": time.time(),
            "model": "MedLLaMA2-7b"
        }
    
    def _calculate_confidence(self, analysis: str) -> float:
        """Calculate confidence score based on response quality"""
        if "unavailable" in analysis.lower() or "error" in analysis.lower():
            return 0.0
        
        # Simple confidence scoring based on response length and content
        if len(analysis) > 100 and "mechanism" in analysis.lower():
            return 0.8
        elif len(analysis) > 50:
            return 0.6
        else:
            return 0.4
