from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import List

app = FastAPI()

class ScrapeRequest(BaseModel):
    urls: List[HttpUrl]

@app.post("/scrape")
async def scrape(request: ScrapeRequest):
    """
    Expected JSON format:
    {
        "urls": ["https://example.com", "https://example2.com"]
    }
    """
    if not request.urls or len(request.urls) == 0:
        raise HTTPException(status_code=400, detail="urls list cannot be empty")
    
    results = []
    for url in request.urls:
        # Simulate scraping logic
        results.append({"url": url, "title": "Example Title"})
    
    return {"status": "success", "data": results}