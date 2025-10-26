# Automatic Database Updater
# Continuously updates drug database with external data

import json
import time
import threading
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from utils.medical_apis import ExternalDataIntegrator
from utils.data_validator import DatabaseUpdater

class AutoUpdater:
    """
    Automatic database updater that continuously fetches and updates drug data
    """
    
    def __init__(self, drug_db_path: str = "drug_db.json", ai_api_key: str = None, drugbank_api_key: str = None):
        self.drug_db_path = drug_db_path
        self.data_integrator = ExternalDataIntegrator(drugbank_api_key)
        self.db_updater = DatabaseUpdater(drug_db_path, ai_api_key)
        self.is_running = False
        self.update_thread = None
        self.update_interval = 3600  # 1 hour
        self.last_update = None
        self.update_stats = {
            "total_updates": 0,
            "successful_updates": 0,
            "failed_updates": 0,
            "drugs_added": 0,
            "interactions_added": 0
        }
    
    def start_auto_update(self, interval_hours: int = 1):
        """
        Start automatic database updates
        
        Args:
            interval_hours: Update interval in hours
        """
        if self.is_running:
            return False
        
        self.update_interval = interval_hours * 3600  # Convert to seconds
        self.is_running = True
        
        # Start update thread
        self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self.update_thread.start()
        
        return True
    
    def stop_auto_update(self):
        """Stop automatic database updates"""
        self.is_running = False
        if self.update_thread:
            self.update_thread.join(timeout=5)
    
    def _update_loop(self):
        """Main update loop"""
        while self.is_running:
            try:
                # Perform update
                self._perform_update()
                
                # Wait for next update
                time.sleep(self.update_interval)
                
            except Exception as e:
                print(f"Auto-update error: {str(e)}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def _perform_update(self):
        """Perform a single database update"""
        try:
            # Load current database to see what we have
            with open(self.drug_db_path, 'r', encoding='utf-8') as file:
                current_db = json.load(file)
            
            current_drugs = list(current_db.get('drugs', {}).keys())
            
            # Find drugs that might need updates
            drugs_to_update = self._identify_drugs_for_update(current_drugs)
            
            # Fetch new data for these drugs
            new_drugs = []
            new_interactions = []
            
            for drug_name in drugs_to_update:
                # Get comprehensive drug info
                drug_info = self.data_integrator.get_comprehensive_drug_info(drug_name)
                if not drug_info.get('error'):
                    new_drugs.append(drug_info)
                
                # Get drug interactions
                interactions = self.data_integrator.get_drug_interactions(drug_name)
                new_interactions.extend(interactions)
            
            # Update database
            if new_drugs:
                success = self.db_updater.update_drug_database(new_drugs)
                if success:
                    self.update_stats["drugs_added"] += len(new_drugs)
                    self.update_stats["successful_updates"] += 1
                else:
                    self.update_stats["failed_updates"] += 1
            
            if new_interactions:
                success = self.db_updater.update_interaction_database(new_interactions)
                if success:
                    self.update_stats["interactions_added"] += len(new_interactions)
                    self.update_stats["successful_updates"] += 1
                else:
                    self.update_stats["failed_updates"] += 1
            
            self.update_stats["total_updates"] += 1
            self.last_update = datetime.now().isoformat()
            
        except Exception as e:
            self.update_stats["failed_updates"] += 1
            print(f"Update failed: {str(e)}")
    
    def _identify_drugs_for_update(self, current_drugs: List[str]) -> List[str]:
        """
        Identify which drugs need updates based on various criteria
        
        Args:
            current_drugs: List of current drug names in database
            
        Returns:
            List of drug names that need updates
        """
        drugs_to_update = []
        
        # For now, update all drugs (in production, you'd implement smarter logic)
        # You could check last update time, data quality, etc.
        drugs_to_update = current_drugs[:5]  # Limit to 5 drugs per update cycle
        
        return drugs_to_update
    
    def manual_update_drug(self, drug_name: str) -> bool:
        """
        Manually update a specific drug
        
        Args:
            drug_name: Name of the drug to update
            
        Returns:
            True if update successful
        """
        try:
            # Get comprehensive drug info
            drug_info = self.data_integrator.get_comprehensive_drug_info(drug_name)
            if drug_info.get('error'):
                return False
            
            # Update database
            success = self.db_updater.update_drug_database([drug_info])
            
            if success:
                self.update_stats["drugs_added"] += 1
                self.update_stats["successful_updates"] += 1
                self.last_update = datetime.now().isoformat()
            
            return success
            
        except Exception as e:
            self.update_stats["failed_updates"] += 1
            print(f"Manual update failed: {str(e)}")
            return False
    
    def get_update_status(self) -> Dict:
        """
        Get current update status and statistics
        
        Returns:
            Dictionary with update status information
        """
        return {
            "is_running": self.is_running,
            "last_update": self.last_update,
            "update_interval_hours": self.update_interval / 3600,
            "statistics": self.update_stats.copy(),
            "update_log": self.db_updater.get_update_log()[-10:]  # Last 10 updates
        }
    
    def search_and_add_drug(self, drug_name: str) -> Dict:
        """
        Search for a drug in external sources and add to database
        
        Args:
            drug_name: Name of the drug to search for
            
        Returns:
            Dictionary with search and add results
        """
        try:
            # Validate drug name first
            is_valid, standardized_name = self.data_integrator.validate_drug_name(drug_name)
            
            if not is_valid:
                return {
                    "success": False,
                    "error": "Drug not found in external sources",
                    "searched_name": drug_name
                }
            
            # Get comprehensive drug info
            drug_info = self.data_integrator.get_comprehensive_drug_info(standardized_name)
            
            if drug_info.get('error'):
                return {
                    "success": False,
                    "error": drug_info['error'],
                    "searched_name": drug_name,
                    "standardized_name": standardized_name
                }
            
            # Update database
            success = self.db_updater.update_drug_database([drug_info])
            
            if success:
                # Get interactions for this drug
                interactions = self.data_integrator.get_drug_interactions(standardized_name)
                if interactions:
                    self.db_updater.update_interaction_database(interactions)
                
                return {
                    "success": True,
                    "drug_name": standardized_name,
                    "sources": drug_info.get('sources', []),
                    "data_quality": drug_info.get('data_quality', 'Medium'),
                    "interactions_found": len(interactions)
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to update database",
                    "searched_name": drug_name,
                    "standardized_name": standardized_name
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Search failed: {str(e)}",
                "searched_name": drug_name
            }

class DatabaseMonitor:
    """
    Monitors database health and provides insights
    """
    
    def __init__(self, drug_db_path: str = "drug_db.json"):
        self.drug_db_path = drug_db_path
    
    def get_database_stats(self) -> Dict:
        """
        Get database statistics and health metrics
        
        Returns:
            Dictionary with database statistics
        """
        try:
            with open(self.drug_db_path, 'r', encoding='utf-8') as file:
                db = json.load(file)
            
            drugs = db.get('drugs', {})
            interactions = db.get('interactions', [])
            
            # Calculate statistics
            total_drugs = len(drugs)
            total_interactions = len(interactions)
            
            # Count drugs by source
            source_counts = {}
            for drug_data in drugs.values():
                sources = drug_data.get('sources', [])
                for source in sources:
                    source_counts[source] = source_counts.get(source, 0) + 1
            
            # Count interactions by severity
            severity_counts = {}
            for interaction in interactions:
                severity = interaction.get('severity', 'unknown')
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            # Calculate data quality
            quality_counts = {}
            for drug_data in drugs.values():
                quality = drug_data.get('data_quality', 'Unknown')
                quality_counts[quality] = quality_counts.get(quality, 0) + 1
            
            return {
                "total_drugs": total_drugs,
                "total_interactions": total_interactions,
                "source_distribution": source_counts,
                "severity_distribution": severity_counts,
                "quality_distribution": quality_counts,
                "last_analyzed": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "error": f"Failed to analyze database: {str(e)}",
                "last_analyzed": datetime.now().isoformat()
            }
    
    def find_missing_drugs(self, drug_list: List[str]) -> List[str]:
        """
        Find drugs that are not in the database
        
        Args:
            drug_list: List of drug names to check
            
        Returns:
            List of drugs not found in database
        """
        try:
            with open(self.drug_db_path, 'r', encoding='utf-8') as file:
                db = json.load(file)
            
            existing_drugs = set(db.get('drugs', {}).keys())
            missing_drugs = []
            
            for drug in drug_list:
                if drug.lower() not in existing_drugs:
                    missing_drugs.append(drug)
            
            return missing_drugs
            
        except Exception as e:
            print(f"Error finding missing drugs: {str(e)}")
            return drug_list
