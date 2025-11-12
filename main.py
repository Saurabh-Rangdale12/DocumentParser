import streamlit as st
from database import SessionLocal, Contract
from extractor import extract_contract_details
from utils import extract_text_from_file

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Contract Analyzer",
    page_icon="📄",
    layout="wide"
)

# --- Main Application UI ---
st.title("📄 AI Contract Analyzer Agent")
st.markdown("Upload a contract (PDF, DOCX, or TXT) to automatically extract key details.")

# Use session state to hold data between interactions
if 'extracted_data' not in st.session_state:
    st.session_state.extracted_data = None

uploaded_file = st.file_uploader(
    "Choose a contract file",
    type=["pdf", "docx", "txt"]
)

if uploaded_file is not None:
    if st.button("Analyze Contract"):
        with st.spinner("Reading document and consulting the AI agent... Please wait."):
            try:
                # 1. Extract text from the file
                text = extract_text_from_file(uploaded_file)
                if text is None or len(text) < 20:
                    st.error("Could not extract sufficient text from the document. It may be empty, corrupted, or an image-based file.")
                else:
                    # 2. Call the AI extractor
                    data = extract_contract_details(text)
                    if "error" in data:
                        st.error(f"AI Agent Error: {data['error']}")
                        st.code(data['raw_response'])
                    else:
                        st.session_state.extracted_data = data
                        st.success("✅ Analysis Complete!")
            except Exception as e:
                st.error(f"An unexpected error occurred during analysis: {e}")

# Display the extracted data if it exists in the session state
if st.session_state.extracted_data:
    st.markdown("---")
    st.subheader("📝 Extracted Information")
    
    data = st.session_state.extracted_data
    
    # Use columns for a cleaner layout
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"**Vendor Name:** {data.get('vendor_entity_name', 'N/A')}")
        st.info(f"**Start Date:** {data.get('agreement_start_date', 'N/A')}")
        st.info(f"**Agreement Duration:** {data.get('duration_of_agreement', 'N/A')}")
        st.info(f"**Auto-Renewal:** {data.get('auto_renew_clause_present', 'N/A')}")
        st.info(f"**Termination Notice:** {data.get('termination_notice_days', 'N/A')}")
        
    with col2:
        st.info(f"**OYO Entity Name:** {data.get('oyo_entity_name', 'N/A')}")
        st.info(f"**Expiry Date:** {data.get('agreement_expiry_date', 'N/A')}")
        st.info(f"**Amount & Currency:** {data.get('amount_and_currency', 'N/A')}")
        st.info(f"**Auto-Renewal Notice:** {data.get('notice_days_for_auto_renewal', 'N/A')}")
        st.info(f"**Payment Terms:** {data.get('payment_terms', 'N/A')}")

    st.text_area("**Service Description:**", value=data.get('service_description', 'N/A'), height=120)

    # --- Save to Database Button ---
    if st.button("Confirm and Save to Database"):
        try:
            db = SessionLocal()
            new_contract = Contract(
                vendor_entity_name=data.get('vendor_entity_name'),
                oyo_entity_name=data.get('oyo_entity_name'),
                agreement_start_date=data.get('agreement_start_date'),
                agreement_expiry_date=data.get('agreement_expiry_date'),
                service_description=data.get('service_description'),
                amount_and_currency=data.get('amount_and_currency'),
                auto_renew_clause_present=data.get('auto_renew_clause_present'),
                notice_days_for_auto_renewal=data.get('notice_days_for_auto_renewal'),
                duration_of_agreement=data.get('duration_of_agreement'),
                termination_notice_days=data.get('termination_notice_days'),
                payment_terms=data.get('payment_terms'),
                source_filename=uploaded_file.name
            )
            db.add(new_contract)
            db.commit()
            db.close()
            st.success(f"✅ Contract details for '{uploaded_file.name}' have been saved to the database!")
            
            # Clear state to be ready for the next file
            st.session_state.extracted_data = None
            st.rerun()

        except Exception as e:
            st.error(f"A database error occurred: {e}")