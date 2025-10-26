# Initialize Vector Database
# Run this script to set up the vector database with existing drug data

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.vector_database import DrugVectorDatabase
from interaction_checker import DrugInteractionChecker

def initialize_vector_database():
    """Initialize the vector database with existing drug data"""
    print("Initializing Vector Database...")
    
    try:
        # Create vector database
        vector_db = DrugVectorDatabase()
        
        # Populate from existing JSON database
        success = vector_db.populate_from_json("drug_db.json")
        
        if success:
            print("Vector database initialized successfully!")
            
            # Get statistics
            stats = vector_db.get_database_stats()
            print(f"Database Statistics:")
            print(f"   - Drug Embeddings: {stats.get('total_drugs', 0)}")
            print(f"   - Interaction Embeddings: {stats.get('total_interactions', 0)}")
            print(f"   - Patient Profiles: {stats.get('total_patient_profiles', 0)}")
            print(f"   - Embedding Model: {stats.get('embedding_model', 'Unknown')}")
            
            return True
        else:
            print("Failed to initialize vector database")
            return False
            
    except Exception as e:
        print(f"Error initializing vector database: {str(e)}")
        return False

def test_vector_search():
    """Test vector search functionality"""
    print("\nTesting Vector Search...")
    
    try:
        vector_db = DrugVectorDatabase()
        
        # Test drug search
        print("Testing drug search...")
        similar_drugs = vector_db.search_similar_drugs("pain medication", n_results=3)
        print(f"Found {len(similar_drugs)} similar drugs for 'pain medication'")
        
        # Test interaction search
        print("Testing interaction search...")
        similar_interactions = vector_db.search_similar_interactions("bleeding risk", n_results=3)
        print(f"Found {len(similar_interactions)} similar interactions for 'bleeding risk'")
        
        # Test drug alternatives
        print("Testing drug alternatives...")
        alternatives = vector_db.find_drug_alternatives("aspirin", n_results=3)
        print(f"Found {len(alternatives)} alternatives for 'aspirin'")
        
        print("Vector search tests completed!")
        return True
        
    except Exception as e:
        print(f"Error testing vector search: {str(e)}")
        return False

if __name__ == "__main__":
    print("AI Prescription Assistant - Vector Database Initialization")
    print("=" * 60)
    
    # Initialize vector database
    if initialize_vector_database():
        # Test functionality
        test_vector_search()
        
        print("\nVector database setup complete!")
        print("You can now use the AI-powered search features in the Streamlit app.")
        print("\nTo start the app, run: streamlit run app.py")
    else:
        print("\nVector database setup failed.")
        print("Please check the error messages above and try again.")
