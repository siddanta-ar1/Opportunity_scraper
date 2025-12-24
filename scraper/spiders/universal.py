import scrapy
import logging

logger = logging.getLogger(__name__)

class UniversalSpider(scrapy.Spider):
    name = 'universal'
    allowed_domains = []
    
    def __init__(self, url=None, *args, **kwargs):
        super(UniversalSpider, self).__init__(*args, **kwargs)
        self.start_urls = [url] if url else []
        logger.info(f"Spider initialized with URL: {url}")
    
    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, errback=self.errback)
    
    def parse(self, response):
        logger.info(f"Parsing: {response.url}")
        
        # Extract opportunities (customize based on your target site)
        opportunities = response.xpath('//div[@class="opportunity"]')
        
        for opp in opportunities:
            yield {
                'title': opp.xpath('.//h2/text()').get(),
                'url': response.url,
                'description': opp.xpath('.//p/text()').get(),
            }
    
    def errback(self, failure):
        logger.error(f"Request failed: {failure.value}")
