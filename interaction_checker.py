# AI Prescription Assistant - Core Logic
# Drug interaction checking and prescription management

import json
import os
from typing import List, Dict, Optional

class DrugInteractionChecker:
    """
    Core class for managing drug interactions and prescription checking.
    """
    
    def __init__(self, drug_db_path: str = "drug_db.json"):
        """
        Initialize the interaction checker with drug database.
        
        Args:
            drug_db_path: Path to the drug database JSON file
        """
        self.drug_db_path = drug_db_path
        self.drug_db = self._load_drug_database()
        self.current_drugs = []
    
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
