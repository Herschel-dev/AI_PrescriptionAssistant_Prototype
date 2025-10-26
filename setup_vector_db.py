# Simple Vector Database Setup
# Downloads the embedding model and initializes the vector database

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def download_embedding_model():
    """Download the sentence transformer model"""
    print("Downloading embedding model (all-MiniLM-L6-v2)...")
    print("This may take a few minutes on first run...")
    
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Embedding model downloaded successfully!")
        return True
    except Exception as e:
        print(f"Error downloading model: {str(e)}")
        return False

def test_basic_functionality():
    """Test basic vector database functionality"""
    print("\nTesting basic functionality...")
    
    try:
        from utils.vector_database import DrugVectorDatabase
        
        # Create vector database
        vector_db = DrugVectorDatabase()
        print("Vector database created successfully!")
        
        # Test with a simple drug
        test_drug = {
            "name": "Test Drug",
            "category": "Test Category",
            "manufacturer": "Test Manufacturer",
            "warnings": ["Test warning"],
            "adverse_reactions": ["Test reaction"],
            "sources": ["Test source"],
            "data_quality": "High",
            "confidence": 90,
            "last_updated": "2024-01-01T00:00:00"
        }
        
        # Add test drug
        success = vector_db.add_drug_embedding(test_drug)
        if success:
            print("Test drug added successfully!")
            
            # Test search
            results = vector_db.search_similar_drugs("test", n_results=1)
            print(f"Search test completed: {len(results)} results found")
            
            return True
        else:
            print("Failed to add test drug")
            return False
            
    except Exception as e:
        print(f"Error testing functionality: {str(e)}")
        return False

if __name__ == "__main__":
    print("AI Prescription Assistant - Vector Database Setup")
    print("=" * 50)
    
    # Download embedding model
    if download_embedding_model():
        # Test basic functionality
        if test_basic_functionality():
            print("\nVector database setup completed successfully!")
            print("You can now run: streamlit run app.py")
        else:
            print("\nVector database setup failed during testing.")
    else:
        print("\nFailed to download embedding model.")
        print("Please check your internet connection and try again.")
