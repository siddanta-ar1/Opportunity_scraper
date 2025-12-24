import os

# 1. Define the correct content for all files
files = {
    "scraper/scraper/items.py": """
import scrapy

class OpportunityItem(scrapy.Item):
    title = scrapy.Field()
    company = scrapy.Field()
    link = scrapy.Field()
    description = scrapy.Field()
    source_domain = scrapy.Field()
""",
    "scraper/scraper/pipelines.py": """
import sys
import os
from sqlalchemy.orm import sessionmaker

# Add the project root to python path so we can find 'database.py'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from database import engine, Opportunity

class PostgresPipeline:
    def __init__(self):
        self.Session = sessionmaker(bind=engine)

    def open_spider(self, spider):
        self.session = self.Session()

    def close_spider(self, spider):
        self.session.close()

    def process_item(self, item, spider):
        try:
            # Check for duplicates
            exists = self.session.query(Opportunity).filter_by(link=item['link']).first()
            if not exists:
                opp = Opportunity(**item)
                self.session.add(opp)
                self.session.commit()
                print(f"--> SAVED TO DB: {item['title'][:20]}...")
            else:
                print(f"--> DUPLICATE SKIPPED: {item['link']}")
        except Exception as e:
            print(f"--> DATABASE ERROR: {e}")
            self.session.rollback()
        return item
""",
    "scraper/scraper/settings.py": """
BOT_NAME = "scraper"
SPIDER_MODULES = ["scraper.spiders"]
NEWSPIDER_MODULE = "scraper.spiders"

# ENABLE THE PIPELINE TO SAVE DATA
ITEM_PIPELINES = {
   "scraper.pipelines.PostgresPipeline": 300,
}

ROBOTSTXT_OBEY = True
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
""",
    "scraper/scraper/spiders/universal_spider.py": """
import scrapy
from scraper.items import OpportunityItem
from urllib.parse import urlparse

class UniversalSpider(scrapy.Spider):
    name = "universal"

    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    def __init__(self, url=None, *args, **kwargs):
        super(UniversalSpider, self).__init__(*args, **kwargs)
        if url:
            self.start_urls = [url]

    def parse(self, response):
        domain = urlparse(response.url).netloc
        print(f"--> SPIDER VISITED: {response.url}")

        # VACUUM MODE
        for element in response.css('a'):
            link = element.css('::attr(href)').get()
            text = element.css('::text').get()

            if link and text and len(text.strip()) > 5:
                item = OpportunityItem()
                item['title'] = text.strip()[:100]
                item['company'] = "Unknown"
                item['link'] = response.urljoin(link)
                item['description'] = "Found on " + domain
                item['source_domain'] = domain
                yield item
""",
}

# 2. Write the files
print("Starting Repair...")
for path, content in files.items():
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(content.strip())
        print(f"✅ Fixed: {path}")
    except Exception as e:
        print(f"❌ Error fixing {path}: {e}")

# 3. Clean Build Artifacts
os.system("rm -rf scraper/build scraper/project.egg-info scraper/scraper/__pycache__")
print("✅ Cleaned build cache")
print("Repair Complete. Now run: cd scraper && ../venv/bin/scrapyd-deploy default")
