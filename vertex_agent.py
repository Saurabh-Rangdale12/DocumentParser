import os
from dotenv import load_dotenv
import vertexai
from vertexai.generative_models import GenerativeModel

# Load environment variables from your .env file
load_dotenv()  

# Get Project ID and Location from the environment variables
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
LOCATION = os.getenv("GCP_LOCATION")

# Initialize the Vertex AI SDK
vertexai.init(project=PROJECT_ID, location=LOCATION)

# Load the specific generative model you want to use
# gemini-1.5-pro is a powerful and good choice for this task
model = GenerativeModel("gemini-2.5-pro")

def ask_llm(prompt: str) -> str:
    """
    Sends a prompt to the Vertex AI Generative Model and returns the text response.
    
    Args:
        prompt: The question or instruction for the AI model.
        
    Returns:
        The text part of the model's response.
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"An error occurred while calling the Vertex AI API: {e}")
        return f"Error: Could not get a response from the model. Details: {e}"