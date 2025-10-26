# AI-Powered Data Validation and Synthesis
# Validates and synthesizes data from multiple external sources

import json
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from utils.ai_models import AIDrugAnalyzer

class DataValidator:
    """
    AI-powered data validation and synthesis for external medical data
    """
    
    def __init__(self, ai_api_key: str = None):
        self.ai_analyzer = AIDrugAnalyzer(api_key=ai_api_key)
        self.validation_cache = {}
    
    def validate_drug_data(self, drug_name: str, external_data: Dict) -> Dict:
        """
        Validate drug data from external sources using AI
        
        Args:
            drug_name: Name of the drug
            external_data: Data from external sources
            
        Returns:
            Validated and synthesized drug data
        """
        cache_key = f"validation_{drug_name.lower()}"
        if cache_key in self.validation_cache:
            return self.validation_cache[cache_key]
        
        # Create validation prompt
        validation_prompt = self._create_validation_prompt(drug_name, external_data)
        
        # Get AI validation
        ai_validation = self.ai_analyzer.medllama._call_huggingface_api(validation_prompt)
        
        # Parse AI response and create validated data
        validated_data = self._parse_validation_response(drug_name, external_data, ai_validation)
        
        # Cache the result
        self.validation_cache[cache_key] = validated_data
        
        return validated_data
    
    def _create_validation_prompt(self, drug_name: str, external_data: Dict) -> str:
        """Create prompt for AI validation"""
        return f"""
        As a medical AI assistant, validate and synthesize this drug information:

        Drug Name: {drug_name}
        External Data Sources: {external_data.get('sources', [])}
        
        Data to validate:
        - Name: {external_data.get('name', 'Unknown')}
        - Drug Class: {external_data.get('drug_class', 'Unknown')}
        - Manufacturer: {external_data.get('manufacturer', 'Unknown')}
        - Warnings: {external_data.get('warnings', [])}
        - Adverse Reactions: {external_data.get('adverse_reactions', [])}
        
        Please provide:
        1. Data quality assessment (High/Medium/Low)
        2. Any inconsistencies found
        3. Recommended standardized information
        4. Confidence level (0-100%)
        
        Keep response concise and structured.
        """
    
    def _parse_validation_response(self, drug_name: str, external_data: Dict, ai_response: str) -> Dict:
        """Parse AI validation response and create validated data"""
        # Extract quality assessment
        quality = "Medium"  # Default
        if "high" in ai_response.lower():
            quality = "High"
        elif "low" in ai_response.lower():
            quality = "Low"
        
        # Extract confidence
        confidence = 70  # Default
        if "confidence" in ai_response.lower():
            # Try to extract confidence percentage
            import re
            confidence_match = re.search(r'(\d+)%', ai_response)
            if confidence_match:
                confidence = int(confidence_match.group(1))
        
        # Create validated data structure
        validated_data = {
            "name": drug_name,
            "validated_name": external_data.get('name', drug_name),
            "drug_class": external_data.get('drug_class', 'Unknown'),
            "manufacturer": external_data.get('manufacturer', 'Unknown'),
            "warnings": external_data.get('warnings', []),
            "adverse_reactions": external_data.get('adverse_reactions', []),
            "sources": external_data.get('sources', []),
            "data_quality": quality,
            "confidence": confidence,
            "ai_validation": ai_response,
            "last_validated": datetime.now().isoformat(),
            "validation_status": "validated"
        }
        
        return validated_data
    
    def synthesize_interaction_data(self, drug1: str, drug2: str, interaction_sources: List[Dict]) -> Dict:
        """
        Synthesize interaction data from multiple sources using AI
        
        Args:
            drug1: First drug name
            drug2: Second drug name
            interaction_sources: List of interaction data from different sources
            
        Returns:
            Synthesized interaction data
        """
        # Create synthesis prompt
        synthesis_prompt = self._create_synthesis_prompt(drug1, drug2, interaction_sources)
        
        # Get AI synthesis
        ai_synthesis = self.ai_analyzer.medllama._call_huggingface_api(synthesis_prompt)
        
        # Parse and create synthesized interaction
        synthesized_interaction = self._parse_synthesis_response(drug1, drug2, interaction_sources, ai_synthesis)
        
        return synthesized_interaction
    
    def _create_synthesis_prompt(self, drug1: str, drug2: str, interaction_sources: List[Dict]) -> str:
        """Create prompt for AI synthesis"""
        sources_text = "\n".join([f"Source {i+1}: {source}" for i, source in enumerate(interaction_sources)])
        
        return f"""
        As a medical AI assistant, synthesize drug interaction information from multiple sources:

        Drug 1: {drug1}
        Drug 2: {drug2}
        
        Interaction Sources:
        {sources_text}
        
        Please provide:
        1. Overall interaction severity (Major/Moderate/Minor/None)
        2. Synthesized mechanism of interaction
        3. Clinical significance
        4. Patient management recommendations
        5. Confidence in synthesis (0-100%)
        
        Resolve any conflicts between sources and provide the most clinically relevant information.
        """
    
    def _parse_synthesis_response(self, drug1: str, drug2: str, interaction_sources: List[Dict], ai_response: str) -> Dict:
        """Parse AI synthesis response"""
        # Extract severity
        severity = "moderate"  # Default
        if "major" in ai_response.lower():
            severity = "major"
        elif "minor" in ai_response.lower():
            severity = "minor"
        elif "none" in ai_response.lower():
            severity = "none"
        
        # Extract confidence
        confidence = 70  # Default
        if "confidence" in ai_response.lower():
            import re
            confidence_match = re.search(r'(\d+)%', ai_response)
            if confidence_match:
                confidence = int(confidence_match.group(1))
        
        # Create synthesized interaction
        synthesized_interaction = {
            "drug1": drug1,
            "drug2": drug2,
            "severity": severity,
            "description": ai_response,
            "sources": [source.get('source', 'Unknown') for source in interaction_sources],
            "confidence": confidence,
            "ai_synthesis": ai_response,
            "last_synthesized": datetime.now().isoformat(),
            "synthesis_status": "synthesized"
        }
        
        return synthesized_interaction

class DatabaseUpdater:
    """
    Updates local database with validated external data
    """
    
    def __init__(self, drug_db_path: str = "drug_db.json", ai_api_key: str = None):
        self.drug_db_path = drug_db_path
        self.validator = DataValidator(ai_api_key)
        self.update_log = []
    
    def update_drug_database(self, new_drugs: List[Dict]) -> bool:
        """
        Update local drug database with new validated drugs
        
        Args:
            new_drugs: List of new drug data to add
            
        Returns:
            True if update successful
        """
        try:
            # Load existing database
            with open(self.drug_db_path, 'r', encoding='utf-8') as file:
                existing_db = json.load(file)
            
            # Validate and add new drugs
            updated_drugs = existing_db.get('drugs', {})
            for drug_data in new_drugs:
                drug_name = drug_data.get('name', '').lower()
                if drug_name:
                    # Validate the drug data
                    validated_data = self.validator.validate_drug_data(drug_name, drug_data)
                    
                    # Add to database
                    updated_drugs[drug_name] = {
                        "name": validated_data.get('validated_name', drug_name),
                        "category": validated_data.get('drug_class', 'Unknown'),
                        "manufacturer": validated_data.get('manufacturer', 'Unknown'),
                        "warnings": validated_data.get('warnings', []),
                        "adverse_reactions": validated_data.get('adverse_reactions', []),
                        "sources": validated_data.get('sources', []),
                        "data_quality": validated_data.get('data_quality', 'Medium'),
                        "confidence": validated_data.get('confidence', 70),
                        "last_updated": validated_data.get('last_validated', datetime.now().isoformat())
                    }
            
            # Update database
            existing_db['drugs'] = updated_drugs
            
            # Save updated database
            with open(self.drug_db_path, 'w', encoding='utf-8') as file:
                json.dump(existing_db, file, indent=2, ensure_ascii=False)
            
            # Log the update
            self.update_log.append({
                "timestamp": datetime.now().isoformat(),
                "drugs_added": len(new_drugs),
                "status": "success"
            })
            
            return True
            
        except Exception as e:
            # Log the error
            self.update_log.append({
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "status": "failed"
            })
            return False
    
    def update_interaction_database(self, new_interactions: List[Dict]) -> bool:
        """
        Update local interaction database with new validated interactions
        
        Args:
            new_interactions: List of new interaction data to add
            
        Returns:
            True if update successful
        """
        try:
            # Load existing database
            with open(self.drug_db_path, 'r', encoding='utf-8') as file:
                existing_db = json.load(file)
            
            # Validate and add new interactions
            existing_interactions = existing_db.get('interactions', [])
            for interaction_data in new_interactions:
                # Validate the interaction data
                validated_interaction = self.validator.synthesize_interaction_data(
                    interaction_data.get('drug1', ''),
                    interaction_data.get('drug2', ''),
                    [interaction_data]
                )
                
                # Check if interaction already exists
                interaction_exists = False
                for existing_interaction in existing_interactions:
                    if (existing_interaction.get('drug1') == validated_interaction['drug1'] and 
                        existing_interaction.get('drug2') == validated_interaction['drug2']):
                        interaction_exists = True
                        break
                
                # Add if not exists
                if not interaction_exists:
                    existing_interactions.append(validated_interaction)
            
            # Update database
            existing_db['interactions'] = existing_interactions
            
            # Save updated database
            with open(self.drug_db_path, 'w', encoding='utf-8') as file:
                json.dump(existing_db, file, indent=2, ensure_ascii=False)
            
            # Log the update
            self.update_log.append({
                "timestamp": datetime.now().isoformat(),
                "interactions_added": len(new_interactions),
                "status": "success"
            })
            
            return True
            
        except Exception as e:
            # Log the error
            self.update_log.append({
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "status": "failed"
            })
            return False
    
    def get_update_log(self) -> List[Dict]:
        """Get the update log"""
        return self.update_log
