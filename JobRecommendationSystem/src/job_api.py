
from apify_client import ApifyClient
import os 
from dotenv import load_dotenv
from typing import List, Dict, Any

__all__ = ["fetch_linkedin_jobs", "fetch_naukri_jobs"]

load_dotenv()

apify_client = ApifyClient(os.getenv("APIFY_API_TOKEN"))

# Fetch LinkedIn jobs based on search query and location
def fetch_linkedin_jobs(search_query: str, location: str = "india", rows: int = 60) -> List[Dict[str, Any]]:
    run_input = {
            "title": search_query,
            "location": location,
            "rows": rows,
            "proxy": {
                "useApifyProxy": True,
                "apifyProxyGroups": ["RESIDENTIAL"],
            }
        }
    run = apify_client.actor("BHzefUZlZRKWxkTck").call(run_input=run_input)
    if run is None:
        return []
    jobs = list(apify_client.dataset(run["defaultDatasetId"]).iterate_items())
    return jobs


# Fetch Naukri jobs based on search query and location
def fetch_naukri_jobs(search_query: str, location: str = "india", rows: int = 60) -> List[Dict[str, Any]]:
    run_input = {
        "keyword": search_query,
        "maxJobs": 60,
        "freshness": "all",
        "sortBy": "relevance",
        "experience": "all",
    }
    run = apify_client.actor("wsrn5gy5C4EDeYCcD").call(run_input=run_input)
    if run is None:
        return []
    jobs = list(apify_client.dataset(run["defaultDatasetId"]).iterate_items())
    return jobs
