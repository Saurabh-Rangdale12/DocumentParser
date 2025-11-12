import json
from vertex_agent import ask_llm # Assuming your vertex_agent.py file is in the same directory

def extract_contract_details(contract_text: str) -> dict:
    """
    Uses a Generative AI model to extract structured data from a contract.

    The key is the prompt, which instructs the model to return a JSON object.

    Args:
        contract_text: The full text of the contract.

    Returns:
        A dictionary containing the extracted fields. Returns an error dict on failure.
    """
    # Descriptions are taken directly from your request to guide the AI
    fields_to_extract_description = """
    1.  "vendor_entity_name": "Name of the vendor company.",
    2.  "oyo_entity_name": "OYO Contracting entity name.",
    3.  "agreement_start_date": "The contract/agreement signed/start date.",
    4.  "agreement_expiry_date": "The expiry date of the contract/agreement.",
    5.  "service_description": "A concise summary of the services that are going to be provided.",
    6.  "amount_and_currency": "The monetary value (lump sum, recurring, fee, per unit) including currency. Example: '$5,000 USD per month'.",
    7.  "auto_renew_clause_present": "A 'Yes' or 'No' string. It is 'Yes' if the contract mentions automatic renewal.",
    8.  "notice_days_for_auto_renewal": "The number of days notice needed to cancel auto-renewal. Example: '30 days'.",
    9.  "duration_of_agreement": "The time period the agreement remains valid. Example: '2 years', '18 months'.",
    10. "termination_notice_days": "The notice period in days for terminating the contract. Example: '60 days'.",
    11. "payment_terms": "The number of days from the date of Tax Invoice to make payment. Example: 'Net 30', '45 days'.",
    """
    

    prompt = f"""
    You are a highly skilled data extraction specialist for legal documents. Your task is to analyze the provided contract text and extract specific pieces of information.

    Please adhere to the following rules:
    1.  Extract the information for the fields described below.
    2.  Your response MUST be a single, valid JSON object. Do not include any text, explanations, or markdown formatting like ```json before or after the JSON object.
    3.  If you cannot find a specific piece of information for a field, use the value "Not Found".
    4. If you didn't find the expiry date but found start Date and Agreement Duration, then calculate the expiry date base on these two.
    **Fields to Extract:**
    {fields_to_extract_description}

    **Contract Text to Analyze:**
    ---
    {contract_text}
    ---

    **Your JSON Response:**
    """

    # Call the AI model
    response_text = ask_llm(prompt)
    
    # Clean the response to ensure it's valid JSON
    # Models sometimes add markdown wrappers that we need to remove.
    clean_response_text = response_text.strip()
    if clean_response_text.startswith("```json"):
        clean_response_text = clean_response_text[7:-3].strip()

    try:
        # Parse the JSON string into a Python dictionary
        return json.loads(clean_response_text)
    except json.JSONDecodeError:
        # If parsing fails, return an error and the raw text for debugging
        return {
            "error": "Failed to parse the AI's response as JSON.",
            "raw_response": response_text
        }