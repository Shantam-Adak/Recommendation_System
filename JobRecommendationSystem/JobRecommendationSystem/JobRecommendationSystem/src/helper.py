import fitz # PyMuPDF
import json
import os
import urllib.error
import urllib.request
from dotenv import load_dotenv

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-medium")


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extracts text from a PDF file.

    Args:
        uploaded_file (str): The path to the PDF file.

    Returns:
        str: The extracted text.
    """
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    text: str = ""
    for page in doc:
        page_text = page.get_text()
        if isinstance(page_text, str):
            text += page_text
    return text


def _extract_mistral_text(response_json):
    if not isinstance(response_json, dict):
        return ""

    results = response_json.get("results")
    if isinstance(results, list) and results:
        first = results[0]
        if isinstance(first, dict):
            content = first.get("content")
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "output_text":
                        return item.get("text", "").strip()
                if content and isinstance(content[0], str):
                    return content[0].strip()
            if isinstance(first.get("output_text"), str):
                return first.get("output_text").strip()
            if isinstance(first.get("text"), str):
                return first.get("text").strip()

    if isinstance(response_json.get("output"), str):
        return response_json["output"].strip()

    return json.dumps(response_json)


def ask_mistral(prompt: str, max_tokens: int = 1000) -> str:
    """
    Sends a prompt to the Mistral API and returns the response text.

    Args:
        prompt (str): The prompt to send.
        max_tokens (int): The maximum number of tokens in the response.

    Returns:
        str: The response text from the Mistral model.
    """
    if not MISTRAL_API_KEY:
        raise EnvironmentError("MISTRAL_API_KEY is not set. Please add it to your environment variables.")

    url = "https://api.mistral.ai/v1/chat/completions"
    payload = {
        "model": MISTRAL_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }

    request_data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=request_data, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response_text = response.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        error_body = err.read().decode("utf-8", errors="ignore")
        if err.code == 401:
            raise RuntimeError(
                "Unauthorized: the Mistral API key is invalid or does not have access to the requested model. "
                "Check MISTRAL_API_KEY in your environment and verify your Mistral account permissions. "
                f"Server returned: {error_body}"
            )
        raise RuntimeError(f"Mistral API HTTP error {err.code}: {error_body}")
    except urllib.error.URLError as err:
        raise RuntimeError(f"Mistral API request failed: {err.reason}")

    try:
        response_json = json.loads(response_text)
    except json.JSONDecodeError:
        return response_text.strip()

    # The chat completions response is nested inside choices
    if isinstance(response_json, dict) and response_json.get("choices"):
        first_choice = response_json["choices"][0]
        if isinstance(first_choice, dict):
            message = first_choice.get("message")
            if isinstance(message, dict):
                return message.get("content", "").strip()
            if isinstance(first_choice.get("text"), str):
                return first_choice.get("text", "").strip()

    return _extract_mistral_text(response_json)

# def featch_linkedin_jobes(search_query, location="india", num_jobs=50):
    

#       # Initialize the ApifyClient with your API token
#       client = ApifyClient("<YOUR_API_TOKEN>")

#       # Prepare the Actor input
#       run_input = {
#           "title": search_query,
#           "location": location,
#           "companyName": [
#               "Google",
#               "Microsoft",
#           ],
#           "companyId": [
#               "76987811",
#               "1815218",
#           ],
#           "publishedAt": "",
#           "rows": 50,
#           "proxy": {
#               "useApifyProxy": True,
#               "apifyProxyGroups": ["RESIDENTIAL"],
#           },
#       }

#       # Run the Actor and wait for it to finish
#       run = client.actor("BHzefUZlZRKWxkTck").call(run_input=run_input)

#       # Fetch and print Actor results from the run's dataset (if there are any)
#       for item in client.dataset(run["defaultDatasetId"]).iterate_items():
#           print(item)


# def fetch_naukri_jobs(search_query, location="india", num_jobs=50):


#       # Initialize the ApifyClient with your API token
#       client = ApifyClient("<YOUR_API_TOKEN>")

#       # Prepare the Actor input
#       run_input = {
#           "searchUrls": ["https://www.naukri.com/it-jobs"],
#           "maxItems": 30,
#           "proxyConfiguration": { "useApifyProxy": False },
#       }

#       # Run the Actor and wait for it to finish
#       run = client.actor("wsrn5gy5C4EDeYCcD").call(run_input=run_input)

#       # Fetch and print Actor results from the run's dataset (if there are any)
#       for item in client.dataset(run["defaultDatasetId"]).iterate_items():
#           print(item)



