# AI Prescription Assistant Prototype
# Streamlit UI for drug interaction checking

import streamlit as st
import json
from interaction_checker import DrugInteractionChecker

def main():
    st.set_page_config(
        page_title="AI Prescription Assistant",
        page_icon="💊",
        layout="wide"
    )
    
    st.title("💊 AI Prescription Assistant")
    st.markdown("Check for potential drug interactions and get prescription recommendations")
    
    # Initialize the interaction checker
    if 'checker' not in st.session_state:
        st.session_state.checker = DrugInteractionChecker()
    
    # Sidebar for drug input and AI configuration
    with st.sidebar:
        st.header("Add Medications")
        
        # Drug input form
        with st.form("drug_form"):
            drug_name = st.text_input("Drug Name", placeholder="e.g., Aspirin")
            dosage = st.text_input("Dosage", placeholder="e.g., 100mg")
            frequency = st.selectbox("Frequency", ["Once daily", "Twice daily", "Three times daily", "As needed"])
            
            if st.form_submit_button("Add Drug"):
                if drug_name:
                    st.session_state.checker.add_drug(drug_name, dosage, frequency)
                    st.success(f"Added {drug_name}")
                    st.rerun()
        
        st.markdown("---")
        st.header("🤖 AI Configuration")
        
        # API Key input (optional)
        api_key = st.text_input(
            "API Key (Optional)", 
            type="password", 
            help="Enter Hugging Face API key for AI analysis"
        )
        
        if api_key and api_key != st.session_state.get('api_key', ''):
            st.session_state.api_key = api_key
            st.session_state.checker = DrugInteractionChecker(ai_api_key=api_key)
            st.success("API key updated!")
        
        # API Setup Instructions
        with st.expander("🔑 How to Get API Key"):
            st.markdown("""
            **Free Hugging Face API Key:**
            1. Go to [huggingface.co](https://huggingface.co)
            2. Sign up for free account
            3. Go to [Settings > Access Tokens](https://huggingface.co/settings/tokens)
            4. Create new token
            5. Copy and paste above
            
            **Without API Key:**
            - Basic fallback analysis available
            - Limited AI features
            - May have rate limits
            """)
        
        # AI Features
        st.markdown("**AI Features:**")
        st.markdown("• Drug interaction analysis")
        st.markdown("• Medical explanations")
        st.markdown("• Alternative suggestions")
        st.markdown("• Confidence scoring")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("Current Medications")
        
        if st.session_state.checker.current_drugs:
            for i, drug in enumerate(st.session_state.checker.current_drugs):
                with st.container():
                    st.write(f"**{drug['name']}** - {drug['dosage']} - {drug['frequency']}")
                    if st.button(f"Remove", key=f"remove_{i}"):
                        st.session_state.checker.remove_drug(i)
                        st.rerun()
        else:
            st.info("No medications added yet. Use the sidebar to add drugs.")
    
    with col2:
        st.header("Interaction Check")
        
        # AI Analysis toggle
        use_ai = st.checkbox("🤖 Enable AI Analysis", value=True, help="Get detailed AI explanations of drug interactions")
        
        if st.button("Check Interactions", type="primary"):
            if st.session_state.checker.current_drugs:
                if use_ai:
                    # Use AI-enhanced interaction checking
                    interactions = st.session_state.checker.check_interactions_with_ai()
                else:
                    # Use basic interaction checking
                    interactions = st.session_state.checker.check_interactions()
                
                if interactions:
                    st.warning("⚠️ Potential Interactions Found:")
                    for interaction in interactions:
                        # Display basic interaction info
                        severity_color = "🔴" if interaction['severity'] == 'major' else "🟡"
                        st.error(f"{severity_color} **{interaction['drug1']}** + **{interaction['drug2']}**: {interaction['severity']} - {interaction['description']}")
                        
                        # Display AI analysis if available
                        if use_ai and 'ai_analysis' in interaction:
                            with st.expander(f"🤖 AI Analysis for {interaction['drug1']} + {interaction['drug2']}"):
                                st.write(interaction['ai_analysis'])
                                confidence = interaction.get('ai_confidence', 0)
                                st.caption(f"Confidence: {confidence:.1%} | Model: {interaction.get('ai_model', 'Unknown')}")
                else:
                    st.success("✅ No significant interactions found!")
            else:
                st.warning("Please add at least one medication to check for interactions.")
    
    # Footer
    st.markdown("---")
    st.markdown("*This is a prototype for educational purposes. Always consult with healthcare professionals.*")

if __name__ == "__main__":
    main()
