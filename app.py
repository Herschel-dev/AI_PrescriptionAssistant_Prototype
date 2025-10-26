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
            "AI API Key (Optional)", 
            type="password", 
            help="Enter Hugging Face API key for AI analysis"
        )
        
        # DrugBank API Key input (optional)
        drugbank_api_key = st.text_input(
            "DrugBank API Key (Optional)", 
            type="password", 
            help="Enter DrugBank API key for enhanced drug data"
        )
        
        if (api_key and api_key != st.session_state.get('api_key', '')) or (drugbank_api_key and drugbank_api_key != st.session_state.get('drugbank_api_key', '')):
            st.session_state.api_key = api_key
            st.session_state.drugbank_api_key = drugbank_api_key
            st.session_state.checker = DrugInteractionChecker(ai_api_key=api_key, drugbank_api_key=drugbank_api_key)
            st.success("API keys updated!")
        
        # API Setup Instructions
        with st.expander("🔑 How to Get API Keys"):
            st.markdown("""
            **Free Hugging Face API Key:**
            1. Go to [huggingface.co](https://huggingface.co)
            2. Sign up for free account
            3. Go to [Settings > Access Tokens](https://huggingface.co/settings/tokens)
            4. Create new token
            5. Copy and paste above
            
            **DrugBank API Key (Optional):**
            1. Go to [drugbank.com](https://drugbank.com)
            2. Sign up for free account
            3. Request API access
            4. Get API key from dashboard
            
            **Without API Keys:**
            - Basic fallback analysis available
            - Limited AI features
            - May have rate limits
            """)
        
        # External Data Features
        st.markdown("**External Data Features:**")
        st.markdown("• FDA drug database integration")
        st.markdown("• RxNorm standardization")
        st.markdown("• Automatic database updates")
        st.markdown("• Drug validation")
        
        # AI Features
        st.markdown("**AI Features:**")
        st.markdown("• Drug interaction analysis")
        st.markdown("• Medical explanations")
        st.markdown("• Alternative suggestions")
        st.markdown("• Confidence scoring")
    
    # Main content area with tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["💊 Drug Interactions", "🔍 External Data", "📊 Database Stats", "🧠 AI Search", "👤 Patient Profiles"])
    
    with tab1:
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
    
    with tab2:
        st.header("🔍 External Data Management")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Search External Sources")
            
            # Search for new drug
            search_drug = st.text_input("Search for Drug", placeholder="e.g., Metformin")
            
            if st.button("Search External Sources"):
                if search_drug:
                    with st.spinner("Searching external sources..."):
                        result = st.session_state.checker.search_external_drug(search_drug)
                        
                        if result.get('success'):
                            st.success(f"✅ Found: {result['drug_name']}")
                            st.write(f"**Sources:** {', '.join(result.get('sources', []))}")
                            st.write(f"**Data Quality:** {result.get('data_quality', 'Unknown')}")
                            st.write(f"**Interactions Found:** {result.get('interactions_found', 0)}")
                            
                            # Refresh database
                            st.session_state.checker.refresh_database()
                            st.rerun()
                        else:
                            st.error(f"❌ {result.get('error', 'Search failed')}")
                else:
                    st.warning("Please enter a drug name to search")
            
            st.subheader("Manual Drug Update")
            
            # Manual update
            update_drug = st.text_input("Update Drug Information", placeholder="e.g., Aspirin")
            
            if st.button("Update from External Sources"):
                if update_drug:
                    with st.spinner("Updating drug information..."):
                        success = st.session_state.checker.manual_update_drug(update_drug)
                        
                        if success:
                            st.success(f"✅ Updated: {update_drug}")
                            st.session_state.checker.refresh_database()
                        else:
                            st.error(f"❌ Failed to update: {update_drug}")
                else:
                    st.warning("Please enter a drug name to update")
        
        with col2:
            st.subheader("Auto-Update Settings")
            
            # Auto-update controls
            update_status = st.session_state.checker.get_update_status()
            
            st.write(f"**Status:** {'🟢 Running' if update_status['is_running'] else '🔴 Stopped'}")
            st.write(f"**Last Update:** {update_status.get('last_update', 'Never')}")
            st.write(f"**Interval:** {update_status.get('update_interval_hours', 0)} hours")
            
            # Start/Stop auto-update
            col_start, col_stop = st.columns(2)
            
            with col_start:
                if st.button("Start Auto-Update"):
                    interval = st.selectbox("Update Interval", [1, 6, 12, 24], index=0)
                    success = st.session_state.checker.start_auto_update(interval)
                    if success:
                        st.success("Auto-update started!")
                    else:
                        st.error("Failed to start auto-update")
            
            with col_stop:
                if st.button("Stop Auto-Update"):
                    st.session_state.checker.stop_auto_update()
                    st.success("Auto-update stopped!")
            
            # Update statistics
            stats = update_status.get('statistics', {})
            st.subheader("Update Statistics")
            st.write(f"**Total Updates:** {stats.get('total_updates', 0)}")
            st.write(f"**Successful:** {stats.get('successful_updates', 0)}")
            st.write(f"**Failed:** {stats.get('failed_updates', 0)}")
            st.write(f"**Drugs Added:** {stats.get('drugs_added', 0)}")
            st.write(f"**Interactions Added:** {stats.get('interactions_added', 0)}")
    
    with tab3:
        st.header("📊 Database Statistics")
        
        # Get database stats
        db_stats = st.session_state.checker.get_database_stats()
        
        if 'error' not in db_stats:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Drugs", db_stats.get('total_drugs', 0))
                st.metric("Total Interactions", db_stats.get('total_interactions', 0))
            
            with col2:
                st.subheader("Source Distribution")
                source_dist = db_stats.get('source_distribution', {})
                for source, count in source_dist.items():
                    st.write(f"**{source}:** {count}")
            
            with col3:
                st.subheader("Severity Distribution")
                severity_dist = db_stats.get('severity_distribution', {})
                for severity, count in severity_dist.items():
                    st.write(f"**{severity.title()}:** {count}")
            
            # Data quality
            st.subheader("Data Quality")
            quality_dist = db_stats.get('quality_distribution', {})
            for quality, count in quality_dist.items():
                st.write(f"**{quality}:** {count}")
            
            st.caption(f"Last analyzed: {db_stats.get('last_analyzed', 'Unknown')}")
        else:
            st.error(f"Error loading database stats: {db_stats['error']}")
    
    with tab4:
        st.header("🧠 AI-Powered Search")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Similar Drug Search")
            
            # Search for similar drugs
            drug_query = st.text_input("Search for Similar Drugs", placeholder="e.g., pain medication, blood thinner")
            
            if st.button("Find Similar Drugs"):
                if drug_query:
                    with st.spinner("Searching for similar drugs..."):
                        similar_drugs = st.session_state.checker.search_similar_drugs(drug_query, n_results=5)
                        
                        if similar_drugs:
                            st.success(f"Found {len(similar_drugs)} similar drugs:")
                            for drug in similar_drugs:
                                with st.expander(f"{drug['name']} (Similarity: {drug.get('similarity_score', 0):.2f})"):
                                    st.write(f"**Category:** {drug.get('category', 'Unknown')}")
                                    st.write(f"**Manufacturer:** {drug.get('manufacturer', 'Unknown')}")
                                    st.write(f"**Data Quality:** {drug.get('data_quality', 'Unknown')}")
                                    st.write(f"**Confidence:** {drug.get('confidence', 0)}%")
                        else:
                            st.warning("No similar drugs found. Try a different search term.")
                else:
                    st.warning("Please enter a search query")
            
            st.subheader("Drug Alternatives")
            
            # Find drug alternatives
            alternative_drug = st.text_input("Find Alternatives For", placeholder="e.g., Aspirin")
            
            if st.button("Find Alternatives"):
                if alternative_drug:
                    with st.spinner("Finding alternatives..."):
                        alternatives = st.session_state.checker.find_drug_alternatives(alternative_drug, n_results=3)
                        
                        if alternatives:
                            st.success(f"Found {len(alternatives)} alternatives for {alternative_drug}:")
                            for alt in alternatives:
                                with st.expander(f"{alt['name']} (Similarity: {alt.get('similarity_score', 0):.2f})"):
                                    st.write(f"**Category:** {alt.get('category', 'Unknown')}")
                                    st.write(f"**Reason:** {alt.get('reason', 'Similar pharmacological profile')}")
                        else:
                            st.warning("No alternatives found. Try a different drug name.")
                else:
                    st.warning("Please enter a drug name")
        
        with col2:
            st.subheader("Similar Interaction Search")
            
            # Search for similar interactions
            interaction_query = st.text_input("Search for Similar Interactions", placeholder="e.g., bleeding risk, liver toxicity")
            
            if st.button("Find Similar Interactions"):
                if interaction_query:
                    with st.spinner("Searching for similar interactions..."):
                        similar_interactions = st.session_state.checker.search_similar_interactions(interaction_query, n_results=5)
                        
                        if similar_interactions:
                            st.success(f"Found {len(similar_interactions)} similar interactions:")
                            for interaction in similar_interactions:
                                severity_color = "🔴" if interaction.get('severity') == 'major' else "🟡" if interaction.get('severity') == 'moderate' else "🟢"
                                with st.expander(f"{severity_color} {interaction['drug1']} + {interaction['drug2']} (Similarity: {interaction.get('similarity_score', 0):.2f})"):
                                    st.write(f"**Severity:** {interaction.get('severity', 'Unknown')}")
                                    st.write(f"**Description:** {interaction.get('description', 'No description')}")
                                    st.write(f"**Confidence:** {interaction.get('confidence', 0)}%")
                        else:
                            st.warning("No similar interactions found. Try a different search term.")
                else:
                    st.warning("Please enter a search query")
            
            st.subheader("Vector Database Stats")
            
            # Vector database statistics
            if st.button("Get Vector DB Stats"):
                with st.spinner("Loading vector database statistics..."):
                    vector_stats = st.session_state.checker.get_vector_database_stats()
                    
                    if 'error' not in vector_stats:
                        col_a, col_b = st.columns(2)
                        
                        with col_a:
                            st.metric("Drug Embeddings", vector_stats.get('total_drugs', 0))
                            st.metric("Interaction Embeddings", vector_stats.get('total_interactions', 0))
                        
                        with col_b:
                            st.metric("Patient Profiles", vector_stats.get('total_patient_profiles', 0))
                            st.write(f"**Model:** {vector_stats.get('embedding_model', 'Unknown')}")
                        
                        st.caption(f"Last analyzed: {vector_stats.get('last_analyzed', 'Unknown')}")
                    else:
                        st.error(f"Error loading vector database stats: {vector_stats['error']}")
    
    with tab5:
        st.header("👤 Patient Profiles")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Create Patient Profile")
            
            # Patient profile creation
            with st.form("patient_profile_form"):
                patient_id = st.text_input("Patient ID", placeholder="e.g., P001")
                age = st.number_input("Age", min_value=0, max_value=120, value=None)
                weight = st.number_input("Weight (kg)", min_value=0.0, value=None)
                conditions = st.text_area("Medical Conditions (one per line)", placeholder="e.g.,\nDiabetes\nHypertension")
                allergies = st.text_area("Allergies (one per line)", placeholder="e.g.,\nPenicillin\nShellfish")
                current_meds = st.text_area("Current Medications (one per line)", placeholder="e.g.,\nMetformin\nLisinopril")
                
                if st.form_submit_button("Create Profile"):
                    if patient_id:
                        # Parse text areas
                        conditions_list = [c.strip() for c in conditions.split('\n') if c.strip()] if conditions else []
                        allergies_list = [a.strip() for a in allergies.split('\n') if a.strip()] if allergies else []
                        meds_list = [m.strip() for m in current_meds.split('\n') if m.strip()] if current_meds else []
                        
                        # Create profile
                        profile = st.session_state.checker.create_patient_profile(
                            patient_id=patient_id,
                            age=age if age else None,
                            weight=weight if weight else None,
                            conditions=conditions_list,
                            allergies=allergies_list,
                            current_medications=meds_list
                        )
                        
                        st.success(f"✅ Created profile for patient {patient_id}")
                        st.rerun()
                    else:
                        st.warning("Please enter a patient ID")
        
        with col2:
            st.subheader("Patient Analysis")
            
            # Patient selection
            patient_id_analysis = st.text_input("Patient ID for Analysis", placeholder="e.g., P001")
            new_drug_analysis = st.text_input("New Drug to Analyze", placeholder="e.g., Warfarin")
            
            if st.button("Analyze Patient Interactions"):
                if patient_id_analysis and new_drug_analysis:
                    with st.spinner("Analyzing patient interactions..."):
                        analysis = st.session_state.checker.analyze_patient_interactions(patient_id_analysis, new_drug_analysis)
                        
                        if 'error' not in analysis:
                            st.success(f"✅ Analysis complete for patient {patient_id_analysis}")
                            
                            # Display analysis
                            st.write(f"**New Drug:** {analysis['new_drug']}")
                            st.write(f"**Current Medications:** {', '.join(analysis['current_medications']) if analysis['current_medications'] else 'None'}")
                            st.write(f"**Interactions Found:** {len(analysis['interactions'])}")
                            
                            # Show interactions
                            if analysis['interactions']:
                                st.subheader("Patient-Specific Interactions:")
                                for interaction in analysis['interactions']:
                                    severity_color = "🔴" if interaction.get('severity') == 'major' else "🟡" if interaction.get('severity') == 'moderate' else "🟢"
                                    with st.expander(f"{severity_color} {interaction['drug1']} + {interaction['drug2']}"):
                                        st.write(interaction.get('patient_specific_analysis', 'No analysis available'))
                            
                            # Show AI recommendations
                            if analysis.get('ai_recommendations'):
                                st.subheader("AI Recommendations:")
                                st.write(analysis['ai_recommendations'])
                        else:
                            st.error(f"❌ {analysis['error']}")
                else:
                    st.warning("Please enter both patient ID and new drug")
            
            st.subheader("Drug Alternatives for Patient")
            
            # Patient alternatives
            patient_id_alt = st.text_input("Patient ID", key="alt_patient", placeholder="e.g., P001")
            problematic_drug = st.text_input("Problematic Drug", placeholder="e.g., Aspirin")
            reason = st.text_input("Reason for Alternative", placeholder="e.g., Allergy, Interaction")
            
            if st.button("Get Patient Alternatives"):
                if patient_id_alt and problematic_drug:
                    with st.spinner("Finding patient-specific alternatives..."):
                        alternatives = st.session_state.checker.suggest_drug_alternatives(patient_id_alt, problematic_drug, reason)
                        
                        if alternatives:
                            st.success(f"Found {len(alternatives)} alternatives for {problematic_drug}:")
                            for alt in alternatives:
                                with st.expander(f"{alt['name']}"):
                                    st.write(f"**Source:** {alt.get('source', 'Unknown')}")
                                    st.write(f"**Reason:** {alt.get('reason', 'No reason provided')}")
                                    if alt.get('description'):
                                        st.write(f"**Description:** {alt['description']}")
                        else:
                            st.warning("No alternatives found for this patient.")
                else:
                    st.warning("Please enter patient ID and problematic drug")
    
    # Footer
    st.markdown("---")
    st.markdown("*This is a prototype for educational purposes. Always consult with healthcare professionals.*")

if __name__ == "__main__":
    main()
