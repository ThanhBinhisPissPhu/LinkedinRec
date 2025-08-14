from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv
import os
import logging
from colorama import Fore, Style

logger = logging.getLogger(__name__)

load_dotenv(override=True)

gemini_api = os.getenv("GOOGLE_API_KEY")

def load_gemini(temperature=.0, model_name="gemini-flash", verbose=True, max_retries=3, timeout=None):
    if model_name == "gemini-flash":
        llm =  ChatGoogleGenerativeAI(
            model="gemini-2.5-flash-preview-05-20",
            temperature=temperature,
            top_p=0.01,
            top_k=1,
            api_key=gemini_api,
            verbose=verbose,
            max_retries=max_retries,
            timeout=timeout
        )
    elif model_name == "gemini-pro":
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-pro-preview-05-06",
            temperature=temperature,
            top_p=0.01,
            top_k=1,
            api_key=gemini_api,
            verbose=verbose,
            max_retries=max_retries,
            timeout=timeout
        )   
    print(f'Successfully loaded {model_name} model')
    return llm


# Initialize models only once using a function to prevent multiple initializations
def initialize_generation_models():
    global gemini_flash, gemini_pro
    gemini_flash = load_gemini(model_name='gemini-flash')
    gemini_pro = load_gemini(model_name='gemini-pro')

# Initialize the models when the module is imported
initialize_generation_models()

