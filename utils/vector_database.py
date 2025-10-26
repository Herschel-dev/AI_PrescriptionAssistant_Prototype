# Vector Database Integration
# ChromaDB for drug and interaction embeddings

import chromadb
import json
import numpy as np
from typing import List, Dict, Optional, Tuple
from sentence_transformers import SentenceTransformer
import os
from datetime import datetime

class DrugVectorDatabase:
    """
    Vector database for drug and interaction embeddings using ChromaDB
    """
    
    def __init__(self, persist_directory: str = "./vector_db"):
        """
        Initialize the vector database
        
        Args:
            persist_directory: Directory to persist the database
        """
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Initialize embedding model
        self.embedding_model = None
        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            print(f"Warning: Could not load embedding model: {str(e)}")
            print("Vector database features will be limited. Please run setup_vector_db.py to download the model.")
        
        # Create collections
        self.drugs_collection = self._get_or_create_collection("drugs")
        self.interactions_collection = self._get_or_create_collection("interactions")
        self.patient_profiles_collection = self._get_or_create_collection("patient_profiles")
    
    def _get_or_create_collection(self, name: str):
        """Get or create a ChromaDB collection"""
        try:
            return self.client.get_collection(name)
        except:
            return self.client.create_collection(
                name=name,
                metadata={"description": f"Collection for {name}"}
            )
    
    def add_drug_embedding(self, drug_data: Dict) -> bool:
        """
        Add drug embedding to the vector database
        
        Args:
            drug_data: Dictionary containing drug information
            
        Returns:
            True if successful
        """
        if not self.embedding_model:
            print("Warning: Embedding model not available. Skipping vector database operations.")
            return False
            
        try:
            # Create drug text for embedding
            drug_text = self._create_drug_text(drug_data)
            
            # Generate embedding
            embedding = self.embedding_model.encode(drug_text).tolist()
            
            # Prepare metadata
            metadata = {
                "name": drug_data.get("name", ""),
                "category": drug_data.get("category", ""),
                "manufacturer": drug_data.get("manufacturer", ""),
                "sources": json.dumps(drug_data.get("sources", [])),
                "data_quality": drug_data.get("data_quality", "Unknown"),
                "confidence": drug_data.get("confidence", 0),
                "last_updated": drug_data.get("last_updated", datetime.now().isoformat())
            }
            
            # Add to collection
            self.drugs_collection.add(
                embeddings=[embedding],
                documents=[drug_text],
                metadatas=[metadata],
                ids=[f"drug_{drug_data.get('name', '').lower().replace(' ', '_')}"]
            )
            
            return True
            
        except Exception as e:
            print(f"Error adding drug embedding: {str(e)}")
            return False
    
    def add_interaction_embedding(self, interaction_data: Dict) -> bool:
        """
        Add interaction embedding to the vector database
        
        Args:
            interaction_data: Dictionary containing interaction information
            
        Returns:
            True if successful
        """
        try:
            # Create interaction text for embedding
            interaction_text = self._create_interaction_text(interaction_data)
            
            # Generate embedding
            embedding = self.embedding_model.encode(interaction_text).tolist()
            
            # Prepare metadata
            metadata = {
                "drug1": interaction_data.get("drug1", ""),
                "drug2": interaction_data.get("drug2", ""),
                "severity": interaction_data.get("severity", ""),
                "description": interaction_data.get("description", ""),
                "sources": json.dumps(interaction_data.get("sources", [])),
                "confidence": interaction_data.get("confidence", 0),
                "last_updated": interaction_data.get("last_updated", datetime.now().isoformat())
            }
            
            # Add to collection
            self.interactions_collection.add(
                embeddings=[embedding],
                documents=[interaction_text],
                metadatas=[metadata],
                ids=[f"interaction_{interaction_data.get('drug1', '').lower()}_{interaction_data.get('drug2', '').lower()}"]
            )
            
            return True
            
        except Exception as e:
            print(f"Error adding interaction embedding: {str(e)}")
            return False
    
    def _create_drug_text(self, drug_data: Dict) -> str:
        """Create text representation of drug for embedding"""
        text_parts = []
        
        # Basic information
        text_parts.append(f"Drug name: {drug_data.get('name', '')}")
        text_parts.append(f"Category: {drug_data.get('category', '')}")
        text_parts.append(f"Manufacturer: {drug_data.get('manufacturer', '')}")
        
        # Warnings and adverse reactions
        warnings = drug_data.get('warnings', [])
        if warnings:
            text_parts.append(f"Warnings: {' '.join(warnings)}")
        
        adverse_reactions = drug_data.get('adverse_reactions', [])
        if adverse_reactions:
            text_parts.append(f"Adverse reactions: {' '.join(adverse_reactions)}")
        
        # Sources
        sources = drug_data.get('sources', [])
        if sources:
            text_parts.append(f"Sources: {' '.join(sources)}")
        
        return " ".join(text_parts)
    
    def _create_interaction_text(self, interaction_data: Dict) -> str:
        """Create text representation of interaction for embedding"""
        text_parts = []
        
        # Basic interaction info
        text_parts.append(f"Drug interaction: {interaction_data.get('drug1', '')} and {interaction_data.get('drug2', '')}")
        text_parts.append(f"Severity: {interaction_data.get('severity', '')}")
        text_parts.append(f"Description: {interaction_data.get('description', '')}")
        
        # AI analysis if available
        ai_analysis = interaction_data.get('ai_analysis', '')
        if ai_analysis:
            text_parts.append(f"AI analysis: {ai_analysis}")
        
        # Sources
        sources = interaction_data.get('sources', [])
        if sources:
            text_parts.append(f"Sources: {' '.join(sources)}")
        
        return " ".join(text_parts)
    
    def search_similar_drugs(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar drugs based on query
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of similar drugs with metadata
        """
        if not self.embedding_model:
            print("Warning: Embedding model not available. Returning empty results.")
            return []
            
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search in drugs collection
            results = self.drugs_collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            # Format results
            similar_drugs = []
            if results['metadatas'] and results['metadatas'][0]:
                for i, metadata in enumerate(results['metadatas'][0]):
                    drug_info = {
                        "name": metadata.get("name", ""),
                        "category": metadata.get("category", ""),
                        "manufacturer": metadata.get("manufacturer", ""),
                        "sources": json.loads(metadata.get("sources", "[]")),
                        "data_quality": metadata.get("data_quality", "Unknown"),
                        "confidence": metadata.get("confidence", 0),
                        "similarity_score": 1 - results['distances'][0][i] if results['distances'] else 0
                    }
                    similar_drugs.append(drug_info)
            
            return similar_drugs
            
        except Exception as e:
            print(f"Error searching similar drugs: {str(e)}")
            return []
    
    def search_similar_interactions(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar interactions based on query
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of similar interactions with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search in interactions collection
            results = self.interactions_collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            # Format results
            similar_interactions = []
            if results['metadatas'] and results['metadatas'][0]:
                for i, metadata in enumerate(results['metadatas'][0]):
                    interaction_info = {
                        "drug1": metadata.get("drug1", ""),
                        "drug2": metadata.get("drug2", ""),
                        "severity": metadata.get("severity", ""),
                        "description": metadata.get("description", ""),
                        "sources": json.loads(metadata.get("sources", "[]")),
                        "confidence": metadata.get("confidence", 0),
                        "similarity_score": 1 - results['distances'][0][i] if results['distances'] else 0
                    }
                    similar_interactions.append(interaction_info)
            
            return similar_interactions
            
        except Exception as e:
            print(f"Error searching similar interactions: {str(e)}")
            return []
    
    def find_drug_alternatives(self, drug_name: str, n_results: int = 3) -> List[Dict]:
        """
        Find alternative drugs based on similarity
        
        Args:
            drug_name: Name of the drug to find alternatives for
            n_results: Number of alternatives to return
            
        Returns:
            List of alternative drugs
        """
        try:
            # Search for similar drugs
            similar_drugs = self.search_similar_drugs(drug_name, n_results + 1)
            
            # Filter out the exact match
            alternatives = []
            for drug in similar_drugs:
                if drug['name'].lower() != drug_name.lower():
                    alternatives.append(drug)
                    if len(alternatives) >= n_results:
                        break
            
            return alternatives
            
        except Exception as e:
            print(f"Error finding drug alternatives: {str(e)}")
            return []
    
    def get_database_stats(self) -> Dict:
        """
        Get vector database statistics
        
        Returns:
            Dictionary with database statistics
        """
        try:
            drugs_count = self.drugs_collection.count()
            interactions_count = self.interactions_collection.count()
            patient_profiles_count = self.patient_profiles_collection.count()
            
            return {
                "total_drugs": drugs_count,
                "total_interactions": interactions_count,
                "total_patient_profiles": patient_profiles_count,
                "embedding_model": "all-MiniLM-L6-v2",
                "last_analyzed": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "error": f"Failed to get database stats: {str(e)}",
                "last_analyzed": datetime.now().isoformat()
            }
    
    def populate_from_json(self, json_file_path: str) -> bool:
        """
        Populate vector database from JSON file
        
        Args:
            json_file_path: Path to the JSON database file
            
        Returns:
            True if successful
        """
        try:
            with open(json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            # Add drugs
            drugs = data.get('drugs', {})
            for drug_name, drug_data in drugs.items():
                drug_data['name'] = drug_name
                self.add_drug_embedding(drug_data)
            
            # Add interactions
            interactions = data.get('interactions', [])
            for interaction in interactions:
                self.add_interaction_embedding(interaction)
            
            return True
            
        except Exception as e:
            print(f"Error populating from JSON: {str(e)}")
            return False
    
    def clear_database(self):
        """Clear all collections"""
        try:
            self.client.delete_collection("drugs")
            self.client.delete_collection("interactions")
            self.client.delete_collection("patient_profiles")
            
            # Recreate collections
            self.drugs_collection = self._get_or_create_collection("drugs")
            self.interactions_collection = self._get_or_create_collection("interactions")
            self.patient_profiles_collection = self._get_or_create_collection("patient_profiles")
            
        except Exception as e:
            print(f"Error clearing database: {str(e)}")
