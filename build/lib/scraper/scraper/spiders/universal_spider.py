import scrapy
from scraper.items import OpportunityItem
from urllib.parse import urlparse

# CRITICAL FIX: Must inherit from (scrapy.Spider)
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
