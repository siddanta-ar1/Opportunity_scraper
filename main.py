import requests
import uvicorn
import logging
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from database import Opportunity, SessionLocal

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


# Input Schema
class ScrapeRequest(BaseModel):
    urls: list[str]
    
    @field_validator('urls')
    def validate_urls(cls, v):
        if not v or len(v) == 0:
            raise ValueError('urls list cannot be empty')
        for url in v:
            if not url.startswith(('http://', 'https://')):
                raise ValueError(f'Invalid URL format: {url}')
        return v


# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Helper to call Scrapyd
def trigger_spider(url: str):
    data = {"project": "scraper", "spider": "universal", "url": url}
    try:
        logger.info(f"Triggering spider for URL: {url}")
        response = requests.post("http://localhost:6800/schedule.json", data=data, timeout=5)
        response.raise_for_status()
        result = response.json()
        logger.info(f"Spider scheduled with jobid: {result.get('jobid')}")
        return result
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to schedule {url}: {e}")
        return None


# API Endpoints
@app.post("/scrape/")
async def start_scraping(request: ScrapeRequest, background_tasks: BackgroundTasks):
    if not request.urls:
        raise HTTPException(status_code=400, detail="urls list cannot be empty")
    
    for url in request.urls:
        background_tasks.add_task(trigger_spider, url)
    return {"status": "success", "message": f"Scraping started for {len(request.urls)} URLs."}


@app.get("/opportunities/")
def read_opportunities(db: Session = Depends(get_db)):
    results = (
        db.query(Opportunity).order_by(Opportunity.created_at.desc()).limit(50).all()
    )
    logger.info(f"Retrieved {len(results)} opportunities from database")
    if not results:
        return {"status": "success", "data": [], "message": "No opportunities found"}
    return {"status": "success", "data": results}


# Debug Endpoints
@app.get("/debug/spider-status/")
def spider_status():
    """Check Scrapyd daemon status"""
    try:
        response = requests.get("http://localhost:6800/daemonstatus.json", timeout=5)
        return response.json()
    except Exception as e:
        logger.error(f"Scrapyd connection failed: {e}")
        return {"status": "error", "message": "Cannot connect to Scrapyd"}


@app.get("/debug/db-count/")
def db_count(db: Session = Depends(get_db)):
    """Check total opportunities in database"""
    count = db.query(Opportunity).count()
    return {"status": "success", "total_opportunities": count}


@app.post("/debug/test-insert/")
def test_insert(db: Session = Depends(get_db)):
    """Test inserting a dummy opportunity"""
    try:
        test_opp = Opportunity(
            title="Test Opportunity",
            url="https://test.example.com",
            description="This is a test"
        )
        db.add(test_opp)
        db.commit()
        logger.info("Test opportunity inserted successfully")
        return {"status": "success", "message": "Test opportunity inserted"}
    except Exception as e:
        logger.error(f"Failed to insert test opportunity: {e}")
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
