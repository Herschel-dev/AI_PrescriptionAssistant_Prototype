# AI Prescription Assistant - Core Logic
# Drug interaction checking and prescription management

import json
import os
from typing import List, Dict, Optional
from utils.ai_models import AIDrugAnalyzer
from utils.medical_apis import ExternalDataIntegrator
from utils.auto_updater import AutoUpdater, DatabaseMonitor
from utils.vector_database import DrugVectorDatabase
from utils.advanced_ai import AdvancedAIAnalyzer, PatientProfile

class DrugInteractionChecker:
    """
    Core class for managing drug interactions and prescription checking.
    """
    
    def __init__(self, drug_db_path: str = "drug_db.json", ai_api_key: str = None, drugbank_api_key: str = None):
        """
        Initialize the interaction checker with drug database, AI integration, and external data sources.
        
        Args:
            drug_db_path: Path to the drug database JSON file
            ai_api_key: API key for AI services (optional)
            drugbank_api_key: API key for DrugBank (optional)
        """
        self.drug_db_path = drug_db_path
        self.drug_db = self._load_drug_database()
        self.current_drugs = []
        self.ai_analyzer = AIDrugAnalyzer(api_key=ai_api_key)
        self.external_integrator = ExternalDataIntegrator(drugbank_api_key)
        self.auto_updater = AutoUpdater(drug_db_path, ai_api_key, drugbank_api_key)
        self.db_monitor = DatabaseMonitor(drug_db_path)
        self.vector_db = DrugVectorDatabase()
        self.advanced_ai = AdvancedAIAnalyzer(ai_api_key, self.vector_db)
    
    def _load_drug_database(self) -> Dict:
        """
        Load the drug database from JSON file.
        
        Returns:
            Dictionary containing drug information and interactions
        """
        try:
            with open(self.drug_db_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            print(f"Warning: Drug database file {self.drug_db_path} not found.")
            return {"drugs": {}, "interactions": []}
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON in {self.drug_db_path}")
            return {"drugs": {}, "interactions": []}
    
    def add_drug(self, name: str, dosage: str, frequency: str) -> bool:
        """
        Add a drug to the current prescription list.
        
        Args:
            name: Drug name
            dosage: Drug dosage
            frequency: How often to take the drug
            
        Returns:
            True if drug was added successfully
        """
        drug_info = {
            "name": name.lower().strip(),
            "dosage": dosage,
            "frequency": frequency,
            "display_name": name.strip()
        }
        
        # Check if drug already exists
        for existing_drug in self.current_drugs:
            if existing_drug["name"] == drug_info["name"]:
                return False
        
        self.current_drugs.append(drug_info)
        return True
    
    def remove_drug(self, index: int) -> bool:
        """
        Remove a drug from the current prescription list.
        
        Args:
            index: Index of the drug to remove
            
        Returns:
            True if drug was removed successfully
        """
        if 0 <= index < len(self.current_drugs):
            self.current_drugs.pop(index)
            return True
        return False
    
    def check_interactions(self) -> List[Dict]:
        """
        Check for drug interactions in the current prescription list.
        
        Returns:
            List of interaction dictionaries with severity and description
        """
        interactions = []
        
        if len(self.current_drugs) < 2:
            return interactions
        
        # Get all drug names in lowercase for comparison
        current_drug_names = [drug["name"] for drug in self.current_drugs]
        
        # Check each interaction in the database
        for interaction in self.drug_db.get("interactions", []):
            drug1 = interaction["drug1"].lower()
            drug2 = interaction["drug2"].lower()
            
            # Check if both drugs are in current prescription
            if drug1 in current_drug_names and drug2 in current_drug_names:
                interactions.append({
                    "drug1": self._get_display_name(drug1),
                    "drug2": self._get_display_name(drug2),
                    "severity": interaction["severity"],
                    "description": interaction["description"]
                })
        
        return interactions
    
    def _get_display_name(self, drug_name: str) -> str:
        """
        Get the display name for a drug from the current prescription list.
        
        Args:
            drug_name: Lowercase drug name
            
        Returns:
            Display name of the drug
        """
        for drug in self.current_drugs:
            if drug["name"] == drug_name:
                return drug["display_name"]
        return drug_name.title()
    
    def get_drug_info(self, drug_name: str) -> Optional[Dict]:
        """
        Get information about a specific drug from the database.
        
        Args:
            drug_name: Name of the drug to look up
            
        Returns:
            Drug information dictionary or None if not found
        """
        return self.drug_db.get("drugs", {}).get(drug_name.lower())
    
    def get_all_drugs(self) -> List[str]:
        """
        Get a list of all available drugs in the database.
        
        Returns:
            List of drug names
        """
        return list(self.drug_db.get("drugs", {}).keys())
    
    def clear_prescription(self):
        """
        Clear all drugs from the current prescription list.
        """
        self.current_drugs = []
    
    def get_prescription_summary(self) -> Dict:
        """
        Get a summary of the current prescription.
        
        Returns:
            Dictionary with prescription summary
        """
        interactions = self.check_interactions()
        
        return {
            "total_drugs": len(self.current_drugs),
            "interactions_found": len(interactions),
            "severe_interactions": len([i for i in interactions if i["severity"] == "major"]),
            "moderate_interactions": len([i for i in interactions if i["severity"] == "moderate"]),
            "drugs": self.current_drugs,
            "interactions": interactions
        }
    
    def get_ai_analysis(self, drug1: str, drug2: str, interaction_data: Dict) -> Dict:
        """
        Get AI-powered analysis of a drug interaction.
        
        Args:
            drug1: First drug name
            drug2: Second drug name
            interaction_data: Known interaction information
            
        Returns:
            Dictionary with AI analysis results
        """
        return self.ai_analyzer.analyze_interaction(drug1, drug2, interaction_data)
    
    def get_ai_drug_info(self, drug_name: str) -> str:
        """
        Get AI-generated information about a drug.
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            AI-generated drug information
        """
        return self.ai_analyzer.medllama.get_drug_info(drug_name)
    
    def get_ai_alternatives(self, problematic_drugs: List[str], condition: str = "") -> str:
        """
        Get AI-suggested alternative medications.
        
        Args:
            problematic_drugs: List of drugs causing interactions
            condition: Medical condition being treated
            
        Returns:
            AI-generated alternative suggestions
        """
        return self.ai_analyzer.medllama.suggest_alternatives(problematic_drugs, condition)
    
    def check_interactions_with_ai(self) -> List[Dict]:
        """
        Check for interactions and enhance with AI analysis.
        
        Returns:
            List of interaction dictionaries with AI analysis
        """
        interactions = self.check_interactions()
        enhanced_interactions = []
        
        for interaction in interactions:
            # Get AI analysis for each interaction
            ai_analysis = self.get_ai_analysis(
                interaction['drug1'], 
                interaction['drug2'], 
                interaction
            )
            
            # Combine original interaction data with AI analysis
            enhanced_interaction = {
                **interaction,
                'ai_analysis': ai_analysis['ai_analysis'],
                'ai_confidence': ai_analysis['confidence'],
                'ai_model': ai_analysis['model']
            }
            enhanced_interactions.append(enhanced_interaction)
        
        return enhanced_interactions
    
    def search_external_drug(self, drug_name: str) -> Dict:
        """
        Search for a drug in external sources and add to database
        
        Args:
            drug_name: Name of the drug to search for
            
        Returns:
            Dictionary with search results
        """
        return self.auto_updater.search_and_add_drug(drug_name)
    
    def get_database_stats(self) -> Dict:
        """
        Get database statistics and health metrics
        
        Returns:
            Dictionary with database statistics
        """
        return self.db_monitor.get_database_stats()
    
    def start_auto_update(self, interval_hours: int = 1) -> bool:
        """
        Start automatic database updates
        
        Args:
            interval_hours: Update interval in hours
            
        Returns:
            True if auto-update started successfully
        """
        return self.auto_updater.start_auto_update(interval_hours)
    
    def stop_auto_update(self):
        """Stop automatic database updates"""
        self.auto_updater.stop_auto_update()
    
    def get_update_status(self) -> Dict:
        """
        Get current update status and statistics
        
        Returns:
            Dictionary with update status information
        """
        return self.auto_updater.get_update_status()
    
    def manual_update_drug(self, drug_name: str) -> bool:
        """
        Manually update a specific drug from external sources
        
        Args:
            drug_name: Name of the drug to update
            
        Returns:
            True if update successful
        """
        return self.auto_updater.manual_update_drug(drug_name)
    
    def check_missing_drugs(self, drug_list: List[str]) -> List[str]:
        """
        Find drugs that are not in the database
        
        Args:
            drug_list: List of drug names to check
            
        Returns:
            List of drugs not found in database
        """
        return self.db_monitor.find_missing_drugs(drug_list)
    
    def get_external_drug_info(self, drug_name: str) -> Dict:
        """
        Get comprehensive drug information from external sources
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            Dictionary with comprehensive drug information
        """
        return self.external_integrator.get_comprehensive_drug_info(drug_name)
    
    def validate_drug_name(self, drug_name: str) -> tuple:
        """
        Validate drug name against external sources
        
        Args:
            drug_name: Name of the drug to validate
            
        Returns:
            Tuple of (is_valid, standardized_name)
        """
        return self.external_integrator.validate_drug_name(drug_name)
    
    def refresh_database(self):
        """Refresh the database from file (useful after external updates)"""
        self.drug_db = self._load_drug_database()
        # Also refresh vector database
        self._update_vector_database()
    
    def _update_vector_database(self):
        """Update vector database with current drug data"""
        try:
            # Clear and repopulate vector database
            self.vector_db.clear_database()
            self.vector_db.populate_from_json(self.drug_db_path)
        except Exception as e:
            print(f"Error updating vector database: {str(e)}")
    
    # Advanced AI and Vector Database Methods
    
    def create_patient_profile(self, patient_id: str, **kwargs) -> PatientProfile:
        """
        Create a new patient profile for personalized recommendations
        
        Args:
            patient_id: Unique patient identifier
            **kwargs: Patient information (age, weight, conditions, etc.)
            
        Returns:
            PatientProfile object
        """
        return self.advanced_ai.create_patient_profile(patient_id, **kwargs)
    
    def get_patient_profile(self, patient_id: str) -> Optional[PatientProfile]:
        """Get patient profile by ID"""
        return self.advanced_ai.get_patient_profile(patient_id)
    
    def analyze_patient_interactions(self, patient_id: str, new_drug: str) -> Dict:
        """
        Analyze drug interactions for a specific patient
        
        Args:
            patient_id: Patient identifier
            new_drug: New drug to analyze
            
        Returns:
            Dictionary with patient-specific analysis
        """
        return self.advanced_ai.analyze_patient_interactions(patient_id, new_drug)
    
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
        return self.advanced_ai.suggest_drug_alternatives(patient_id, problematic_drug, reason)
    
    def get_patient_summary(self, patient_id: str) -> Dict:
        """
        Get comprehensive patient summary
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            Dictionary with patient summary
        """
        return self.advanced_ai.get_patient_summary(patient_id)
    
    def search_similar_drugs(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar drugs using vector similarity
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of similar drugs with metadata
        """
        return self.vector_db.search_similar_drugs(query, n_results)
    
    def search_similar_interactions(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar interactions using vector similarity
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of similar interactions with metadata
        """
        return self.vector_db.search_similar_interactions(query, n_results)
    
    def find_drug_alternatives(self, drug_name: str, n_results: int = 3) -> List[Dict]:
        """
        Find alternative drugs based on vector similarity
        
        Args:
            drug_name: Name of the drug to find alternatives for
            n_results: Number of alternatives to return
            
        Returns:
            List of alternative drugs
        """
        return self.vector_db.find_drug_alternatives(drug_name, n_results)
    
    def get_vector_database_stats(self) -> Dict:
        """
        Get vector database statistics
        
        Returns:
            Dictionary with vector database statistics
        """
        return self.vector_db.get_database_stats()
    
    def initialize_vector_database(self) -> bool:
        """
        Initialize vector database with current drug data
        
        Returns:
            True if successful
        """
        try:
            return self.vector_db.populate_from_json(self.drug_db_path)
        except Exception as e:
            print(f"Error initializing vector database: {str(e)}")
            return False
