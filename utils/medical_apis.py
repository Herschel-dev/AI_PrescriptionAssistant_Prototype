# Medical APIs Integration
# External data sources for drug information and interactions

import requests
import json
import time
from typing import Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

class MedicalDataFetcher:
    """
    Fetches drug data from various external medical APIs
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'AI-Prescription-Assistant/1.0'
        })
        self.cache = {}
        self.cache_duration = 3600  # 1 hour cache
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        
        cache_time = self.cache[cache_key].get('timestamp', 0)
        return time.time() - cache_time < self.cache_duration
    
    def _cache_data(self, cache_key: str, data: Dict) -> None:
        """Cache data with timestamp"""
        self.cache[cache_key] = {
            'data': data,
            'timestamp': time.time()
        }

class OpenFDAClient(MedicalDataFetcher):
    """
    FDA OpenFDA API client for drug information
    Free tier: 1000 requests per hour
    """
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://api.fda.gov"
        self.rate_limit_delay = 0.1  # 100ms between requests
    
    def search_drug(self, drug_name: str) -> Dict:
        """
        Search for drug information in FDA database
        
        Args:
            drug_name: Name of the drug to search
            
        Returns:
            Dictionary with drug information
        """
        cache_key = f"fda_drug_{drug_name.lower()}"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']
        
        try:
            # Search in drug labels
            url = f"{self.base_url}/drug/label.json"
            params = {
                'search': f'openfda.generic_name:"{drug_name}" OR openfda.brand_name:"{drug_name}"',
                'limit': 1
            }
            
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('results'):
                    drug_info = self._parse_fda_drug_data(data['results'][0])
                    self._cache_data(cache_key, drug_info)
                    return drug_info
            
            return {"error": "Drug not found in FDA database"}
            
        except Exception as e:
            return {"error": f"FDA API error: {str(e)}"}
    
    def _parse_fda_drug_data(self, fda_data: Dict) -> Dict:
        """Parse FDA drug data into standardized format"""
        openfda = fda_data.get('openfda', {})
        
        return {
            "name": openfda.get('generic_name', ['Unknown'])[0] if openfda.get('generic_name') else 'Unknown',
            "brand_names": openfda.get('brand_name', []),
            "manufacturer": openfda.get('manufacturer_name', ['Unknown'])[0] if openfda.get('manufacturer_name') else 'Unknown',
            "drug_class": openfda.get('pharm_class_epc', ['Unknown'])[0] if openfda.get('pharm_class_epc') else 'Unknown',
            "route": openfda.get('route', ['Unknown'])[0] if openfda.get('route') else 'Unknown',
            "dosage_form": openfda.get('dosage_form', ['Unknown'])[0] if openfda.get('dosage_form') else 'Unknown',
            "warnings": fda_data.get('warnings', []),
            "adverse_reactions": fda_data.get('adverse_reactions', []),
            "source": "FDA OpenFDA",
            "last_updated": datetime.now().isoformat()
        }
    
    def get_drug_interactions(self, drug_name: str) -> List[Dict]:
        """
        Get drug interactions from FDA database
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            List of interaction dictionaries
        """
        cache_key = f"fda_interactions_{drug_name.lower()}"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']
        
        try:
            # Search for drug interactions in adverse events
            url = f"{self.base_url}/drug/event.json"
            params = {
                'search': f'patient.drug.medicinalproduct:"{drug_name}"',
                'limit': 100
            }
            
            time.sleep(self.rate_limit_delay)
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                interactions = self._parse_fda_interactions(data, drug_name)
                self._cache_data(cache_key, interactions)
                return interactions
            
            return []
            
        except Exception as e:
            return []

class RxNormClient(MedicalDataFetcher):
    """
    RxNorm API client for standardized drug names
    Free tier: 1000 requests per hour
    """
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://rxnav.nlm.nih.gov/REST"
    
    def get_drug_info(self, drug_name: str) -> Dict:
        """
        Get standardized drug information from RxNorm
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            Dictionary with standardized drug information
        """
        cache_key = f"rxnorm_{drug_name.lower()}"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']
        
        try:
            # Search for drug
            url = f"{self.base_url}/drugs.json"
            params = {'name': drug_name}
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('drugGroup', {}).get('conceptGroup'):
                    drug_info = self._parse_rxnorm_data(data, drug_name)
                    self._cache_data(cache_key, drug_info)
                    return drug_info
            
            return {"error": "Drug not found in RxNorm"}
            
        except Exception as e:
            return {"error": f"RxNorm API error: {str(e)}"}
    
    def _parse_rxnorm_data(self, rxnorm_data: Dict, original_name: str) -> Dict:
        """Parse RxNorm data into standardized format"""
        concept_groups = rxnorm_data.get('drugGroup', {}).get('conceptGroup', [])
        
        # Extract drug concepts
        concepts = []
        for group in concept_groups:
            if group.get('conceptProperties'):
                concepts.extend(group['conceptProperties'])
        
        if not concepts:
            return {"error": "No concepts found"}
        
        # Get the first concept as primary
        primary_concept = concepts[0]
        
        return {
            "name": primary_concept.get('name', original_name),
            "rxcui": primary_concept.get('rxcui'),
            "synonym": primary_concept.get('synonym'),
            "tty": primary_concept.get('tty'),
            "all_concepts": concepts,
            "source": "RxNorm",
            "last_updated": datetime.now().isoformat()
        }

class DrugBankClient(MedicalDataFetcher):
    """
    DrugBank API client (requires registration)
    Free tier: Limited requests per day
    """
    
    def __init__(self, api_key: str = None):
        super().__init__()
        self.api_key = api_key
        self.base_url = "https://api.drugbank.com/v1"
        
        if api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {api_key}'
            })
    
    def search_drug(self, drug_name: str) -> Dict:
        """
        Search for drug in DrugBank database
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            Dictionary with drug information
        """
        if not self.api_key:
            return {"error": "DrugBank API key required"}
        
        cache_key = f"drugbank_{drug_name.lower()}"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']
        
        try:
            url = f"{self.base_url}/drugs"
            params = {'q': drug_name, 'limit': 1}
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('drugs'):
                    drug_info = self._parse_drugbank_data(data['drugs'][0])
                    self._cache_data(cache_key, drug_info)
                    return drug_info
            
            return {"error": "Drug not found in DrugBank"}
            
        except Exception as e:
            return {"error": f"DrugBank API error: {str(e)}"}

class ExternalDataIntegrator:
    """
    Main class for integrating external medical data sources
    """
    
    def __init__(self, drugbank_api_key: str = None):
        self.fda_client = OpenFDAClient()
        self.rxnorm_client = RxNormClient()
        self.drugbank_client = DrugBankClient(drugbank_api_key)
    
    def get_comprehensive_drug_info(self, drug_name: str) -> Dict:
        """
        Get comprehensive drug information from multiple sources
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            Dictionary with comprehensive drug information
        """
        # Fetch from multiple sources
        fda_data = self.fda_client.search_drug(drug_name)
        rxnorm_data = self.rxnorm_client.get_drug_info(drug_name)
        drugbank_data = self.drugbank_client.search_drug(drug_name) if self.drugbank_client.api_key else {}
        
        # Merge and prioritize data
        comprehensive_info = {
            "name": drug_name,
            "sources": [],
            "last_updated": datetime.now().isoformat()
        }
        
        # Add FDA data
        if not fda_data.get('error'):
            comprehensive_info.update(fda_data)
            comprehensive_info["sources"].append("FDA")
        
        # Add RxNorm data
        if not rxnorm_data.get('error'):
            comprehensive_info.update(rxnorm_data)
            comprehensive_info["sources"].append("RxNorm")
        
        # Add DrugBank data
        if not drugbank_data.get('error'):
            comprehensive_info.update(drugbank_data)
            comprehensive_info["sources"].append("DrugBank")
        
        return comprehensive_info
    
    def get_drug_interactions(self, drug_name: str) -> List[Dict]:
        """
        Get drug interactions from multiple sources
        
        Args:
            drug_name: Name of the drug
            
        Returns:
            List of interaction dictionaries
        """
        interactions = []
        
        # Get FDA interactions
        fda_interactions = self.fda_client.get_drug_interactions(drug_name)
        interactions.extend(fda_interactions)
        
        # TODO: Add DrugBank interactions when API key is available
        
        return interactions
    
    def validate_drug_name(self, drug_name: str) -> Tuple[bool, str]:
        """
        Validate drug name against external sources
        
        Args:
            drug_name: Name of the drug to validate
            
        Returns:
            Tuple of (is_valid, standardized_name)
        """
        # Check RxNorm for standardized name
        rxnorm_data = self.rxnorm_client.get_drug_info(drug_name)
        
        if not rxnorm_data.get('error'):
            return True, rxnorm_data.get('name', drug_name)
        
        # Check FDA database
        fda_data = self.fda_client.search_drug(drug_name)
        
        if not fda_data.get('error'):
            return True, fda_data.get('name', drug_name)
        
        return False, drug_name
