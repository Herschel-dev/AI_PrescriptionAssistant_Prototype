# Advanced AI Features
# Patient-specific recommendations and intelligent drug suggestions

import json
import time
from typing import List, Dict, Optional, Tuple
from datetime import datetime, date
from utils.ai_models import AIDrugAnalyzer
from utils.vector_database import DrugVectorDatabase

class PatientProfile:
    """
    Patient profile for personalized recommendations
    """
    
    def __init__(self, patient_id: str, age: int = None, weight: float = None, 
                 conditions: List[str] = None, allergies: List[str] = None,
                 current_medications: List[str] = None):
        self.patient_id = patient_id
        self.age = age
        self.weight = weight
        self.conditions = conditions or []
        self.allergies = allergies or []
        self.current_medications = current_medications or []
        self.created_at = datetime.now().isoformat()
        self.last_updated = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert patient profile to dictionary"""
        return {
            "patient_id": self.patient_id,
            "age": self.age,
            "weight": self.weight,
            "conditions": self.conditions,
            "allergies": self.allergies,
            "current_medications": self.current_medications,
            "created_at": self.created_at,
            "last_updated": self.last_updated
        }
    
    def update_medications(self, medications: List[str]):
        """Update current medications"""
        self.current_medications = medications
        self.last_updated = datetime.now().isoformat()

class AdvancedAIAnalyzer:
    """
    Advanced AI analyzer with patient-specific recommendations
    """
    
    def __init__(self, ai_api_key: str = None, vector_db: DrugVectorDatabase = None):
        self.ai_analyzer = AIDrugAnalyzer(api_key=ai_api_key)
        self.vector_db = vector_db
        self.patient_profiles = {}
    
    def create_patient_profile(self, patient_id: str, **kwargs) -> PatientProfile:
        """
        Create a new patient profile
        
        Args:
            patient_id: Unique patient identifier
            **kwargs: Patient information (age, weight, conditions, etc.)
            
        Returns:
            PatientProfile object
        """
        profile = PatientProfile(patient_id, **kwargs)
        self.patient_profiles[patient_id] = profile
        return profile
    
    def get_patient_profile(self, patient_id: str) -> Optional[PatientProfile]:
        """Get patient profile by ID"""
        return self.patient_profiles.get(patient_id)
    
    def analyze_patient_interactions(self, patient_id: str, new_drug: str) -> Dict:
        """
        Analyze drug interactions for a specific patient
        
        Args:
            patient_id: Patient identifier
            new_drug: New drug to analyze
            
        Returns:
            Dictionary with patient-specific analysis
        """
        profile = self.get_patient_profile(patient_id)
        if not profile:
            return {"error": "Patient profile not found"}
        
        # Get current medications
        current_meds = profile.current_medications
        
        # Analyze interactions with each current medication
        interactions = []
        for current_drug in current_meds:
            interaction_analysis = self._analyze_drug_pair(current_drug, new_drug, profile)
            if interaction_analysis:
                interactions.append(interaction_analysis)
        
        # Get AI-powered patient-specific recommendations
        ai_recommendations = self._get_patient_recommendations(profile, new_drug, interactions)
        
        return {
            "patient_id": patient_id,
            "new_drug": new_drug,
            "current_medications": current_meds,
            "interactions": interactions,
            "ai_recommendations": ai_recommendations,
            "analysis_timestamp": datetime.now().isoformat()
        }
    
    def _analyze_drug_pair(self, drug1: str, drug2: str, profile: PatientProfile) -> Optional[Dict]:
        """Analyze interaction between two drugs for a specific patient"""
        try:
            # Create patient-specific prompt
            prompt = self._create_patient_specific_prompt(drug1, drug2, profile)
            
            # Get AI analysis
            ai_response = self.ai_analyzer.medllama._call_huggingface_api(prompt)
            
            # If API fails, use fallback
            if "API key required" in ai_response or "Error" in ai_response:
                ai_response = self._generate_patient_fallback_analysis(drug1, drug2, profile)
            
            return {
                "drug1": drug1,
                "drug2": drug2,
                "patient_specific_analysis": ai_response,
                "severity": self._extract_severity(ai_response),
                "recommendations": self._extract_recommendations(ai_response)
            }
            
        except Exception as e:
            return None
    
    def _create_patient_specific_prompt(self, drug1: str, drug2: str, profile: PatientProfile) -> str:
        """Create patient-specific prompt for AI analysis"""
        return f"""
        As a medical AI assistant, analyze this drug interaction for a specific patient:

        Patient Profile:
        - Age: {profile.age if profile.age else 'Not specified'}
        - Weight: {profile.weight if profile.weight else 'Not specified'} kg
        - Medical Conditions: {', '.join(profile.conditions) if profile.conditions else 'None specified'}
        - Allergies: {', '.join(profile.allergies) if profile.allergies else 'None specified'}
        - Current Medications: {', '.join(profile.current_medications) if profile.current_medications else 'None'}

        Drug Interaction:
        - Drug 1: {drug1}
        - Drug 2: {drug2}

        Please provide:
        1. Patient-specific risk assessment
        2. Age and weight considerations
        3. Interaction with existing conditions
        4. Allergy considerations
        5. Personalized recommendations
        6. Monitoring requirements

        Keep response under 400 words and medically accurate.
        """
    
    def _generate_patient_fallback_analysis(self, drug1: str, drug2: str, profile: PatientProfile) -> str:
        """Generate fallback analysis when AI API is unavailable"""
        age_consideration = ""
        if profile.age:
            if profile.age < 18:
                age_consideration = "Pediatric considerations: Monitor closely for age-appropriate dosing and side effects."
            elif profile.age > 65:
                age_consideration = "Geriatric considerations: Increased risk of adverse effects, consider lower doses."
        
        weight_consideration = ""
        if profile.weight:
            weight_consideration = f"Weight-based dosing considerations for {profile.weight}kg patient."
        
        condition_consideration = ""
        if profile.conditions:
            condition_consideration = f"Consider interactions with existing conditions: {', '.join(profile.conditions)}."
        
        allergy_consideration = ""
        if profile.allergies:
            allergy_consideration = f"Check for allergies to: {', '.join(profile.allergies)}."
        
        return f"""
        **Patient-Specific Analysis (Fallback Mode)**

        **Drug Interaction:** {drug1} + {drug2}
        **Patient ID:** {profile.patient_id}

        **Patient Considerations:**
        {age_consideration}
        {weight_consideration}
        {condition_consideration}
        {allergy_consideration}

        **Recommendations:**
        - Monitor patient closely for adverse effects
        - Consider therapeutic drug monitoring
        - Adjust dosing based on patient characteristics
        - Regular follow-up appointments
        - Patient education on potential side effects

        **Monitoring Requirements:**
        - Vital signs monitoring
        - Laboratory tests as indicated
        - Patient-reported symptoms
        - Regular medication review

        *Note: This is a basic analysis. For detailed pharmacological information, please configure an API key or consult medical literature.*
        """.strip()
    
    def _extract_severity(self, analysis: str) -> str:
        """Extract severity from AI analysis"""
        analysis_lower = analysis.lower()
        if "high risk" in analysis_lower or "severe" in analysis_lower:
            return "major"
        elif "moderate" in analysis_lower:
            return "moderate"
        elif "low risk" in analysis_lower or "minor" in analysis_lower:
            return "minor"
        else:
            return "unknown"
    
    def _extract_recommendations(self, analysis: str) -> List[str]:
        """Extract recommendations from AI analysis"""
        recommendations = []
        lines = analysis.split('\n')
        
        for line in lines:
            if line.strip().startswith('-') or line.strip().startswith('•'):
                recommendations.append(line.strip()[1:].strip())
        
        return recommendations
    
    def _get_patient_recommendations(self, profile: PatientProfile, new_drug: str, interactions: List[Dict]) -> str:
        """Get AI-powered patient-specific recommendations"""
        try:
            prompt = f"""
            As a medical AI assistant, provide personalized recommendations for this patient:

            Patient: {profile.patient_id}
            Age: {profile.age if profile.age else 'Not specified'}
            Conditions: {', '.join(profile.conditions) if profile.conditions else 'None'}
            Allergies: {', '.join(profile.allergies) if profile.allergies else 'None'}
            Current Medications: {', '.join(profile.current_medications) if profile.current_medications else 'None'}

            New Drug: {new_drug}
            Interactions Found: {len(interactions)}

            Provide:
            1. Overall risk assessment
            2. Specific monitoring recommendations
            3. Patient education points
            4. Follow-up schedule
            5. Alternative considerations

            Keep response under 300 words.
            """
            
            ai_response = self.ai_analyzer.medllama._call_huggingface_api(prompt)
            
            if "API key required" in ai_response or "Error" in ai_response:
                return self._generate_fallback_recommendations(profile, new_drug, interactions)
            
            return ai_response
            
        except Exception as e:
            return self._generate_fallback_recommendations(profile, new_drug, interactions)
    
    def _generate_fallback_recommendations(self, profile: PatientProfile, new_drug: str, interactions: List[Dict]) -> str:
        """Generate fallback recommendations"""
        risk_level = "HIGH" if any(i.get('severity') == 'major' for i in interactions) else "MODERATE" if interactions else "LOW"
        
        return f"""
        **Patient-Specific Recommendations (Fallback Mode)**

        **Overall Risk Assessment:** {risk_level}
        **Patient:** {profile.patient_id}
        **New Drug:** {new_drug}

        **Monitoring Recommendations:**
        - Regular vital signs monitoring
        - Laboratory tests as indicated
        - Patient-reported symptoms tracking
        - Medication adherence monitoring

        **Patient Education:**
        - Explain potential side effects
        - Discuss drug interactions
        - Emphasize importance of adherence
        - Provide emergency contact information

        **Follow-up Schedule:**
        - Initial follow-up in 1-2 weeks
        - Regular medication review
        - Adjust based on patient response

        **Alternative Considerations:**
        - Consider alternative medications if interactions are severe
        - Discuss with healthcare provider
        - Monitor for therapeutic response

        *Note: This is a basic recommendation. For detailed analysis, please configure an API key.*
        """.strip()
    
    def suggest_drug_alternatives(self, patient_id: str, problematic_drug: str, reason: str = "") -> List[Dict]:
        """
        Suggest alternative drugs for a patient
        
        Args:
            patient_id: Patient identifier
            problematic_drug: Drug that needs alternatives
            reason: Reason for needing alternatives
            
        Returns:
            List of alternative drug suggestions
        """
        profile = self.get_patient_profile(patient_id)
        if not profile:
            return []
        
        # Use vector database to find similar drugs
        if self.vector_db:
            similar_drugs = self.vector_db.find_drug_alternatives(problematic_drug, n_results=5)
        else:
            similar_drugs = []
        
        # Get AI-powered alternatives
        ai_alternatives = self._get_ai_alternatives(profile, problematic_drug, reason)
        
        # Combine and rank alternatives
        alternatives = []
        
        # Add vector-based alternatives
        for drug in similar_drugs:
            alternatives.append({
                "name": drug["name"],
                "category": drug.get("category", ""),
                "similarity_score": drug.get("similarity_score", 0),
                "source": "vector_similarity",
                "reason": "Similar pharmacological profile"
            })
        
        # Add AI alternatives
        if ai_alternatives:
            alternatives.append({
                "name": "AI Suggested",
                "description": ai_alternatives,
                "source": "ai_analysis",
                "reason": reason
            })
        
        return alternatives
    
    def _get_ai_alternatives(self, profile: PatientProfile, problematic_drug: str, reason: str) -> str:
        """Get AI-powered alternative suggestions"""
        try:
            prompt = f"""
            As a medical AI assistant, suggest alternative medications for this patient:

            Patient Profile:
            - Age: {profile.age if profile.age else 'Not specified'}
            - Conditions: {', '.join(profile.conditions) if profile.conditions else 'None'}
            - Allergies: {', '.join(profile.allergies) if profile.allergies else 'None'}
            - Current Medications: {', '.join(profile.current_medications) if profile.current_medications else 'None'}

            Problematic Drug: {problematic_drug}
            Reason for Alternative: {reason}

            Suggest 2-3 alternative medications with brief explanations.
            Consider patient's age, conditions, and current medications.

            Keep response under 250 words.
            """
            
            ai_response = self.ai_analyzer.medllama._call_huggingface_api(prompt)
            
            if "API key required" in ai_response or "Error" in ai_response:
                return f"Consider consulting with a healthcare provider for alternative medications to {problematic_drug}. Patient-specific factors such as age, weight, and existing conditions should be considered."
            
            return ai_response
            
        except Exception as e:
            return f"Alternative suggestions unavailable. Please consult with a healthcare provider."
    
    def get_patient_summary(self, patient_id: str) -> Dict:
        """
        Get comprehensive patient summary
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            Dictionary with patient summary
        """
        profile = self.get_patient_profile(patient_id)
        if not profile:
            return {"error": "Patient profile not found"}
        
        # Analyze all current medications
        medication_analysis = []
        for i, med1 in enumerate(profile.current_medications):
            for med2 in profile.current_medications[i+1:]:
                interaction = self._analyze_drug_pair(med1, med2, profile)
                if interaction:
                    medication_analysis.append(interaction)
        
        return {
            "patient_id": patient_id,
            "profile": profile.to_dict(),
            "current_medications": profile.current_medications,
            "interactions_analysis": medication_analysis,
            "total_interactions": len(medication_analysis),
            "high_risk_interactions": len([i for i in medication_analysis if i.get('severity') == 'major']),
            "summary_timestamp": datetime.now().isoformat()
        }
