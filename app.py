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
    
    # Sidebar for drug input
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
        
        if st.button("Check Interactions", type="primary"):
            if st.session_state.checker.current_drugs:
                interactions = st.session_state.checker.check_interactions()
                
                if interactions:
                    st.warning("⚠️ Potential Interactions Found:")
                    for interaction in interactions:
                        st.error(f"**{interaction['drug1']}** + **{interaction['drug2']}**: {interaction['severity']} - {interaction['description']}")
                else:
                    st.success("✅ No significant interactions found!")
            else:
                st.warning("Please add at least one medication to check for interactions.")
    
    # Footer
    st.markdown("---")
    st.markdown("*This is a prototype for educational purposes. Always consult with healthcare professionals.*")

if __name__ == "__main__":
    main()
