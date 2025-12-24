import scrapy
from scraper.items import OpportunityItem
from urllib.parse import urlparse

class UniversalSpider(scrapy.Spider):
    name = "universal"  # <--- THE NAME WE WANT
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    def __init__(self, url=None, *args, **kwargs):
        super(UniversalSpider, self).__init__(*args, **kwargs)
        if url:
            self.start_urls = [url]

    def parse(self, response):
        domain = urlparse(response.url).netloc
        
        # LOGIC: YCombinator
        if "ycombinator.com" in domain:
            for job_row in response.css('.titleline'):
                link_tag = job_row.css('a::attr(href)').get()
                title_text = job_row.css('a::text').get()
                company_text = job_row.css('.sitebit a span::text').get()
                
                if link_tag and title_text:
                    item = OpportunityItem()
                    item['title'] = title_text
                    item['company'] = company_text if company_text else "YCombinator"
                    item['link'] = response.urljoin(link_tag)
                    item['description'] = "YC Job Post"
                    item['source_domain'] = domain
                    yield item
        else:
            # Fallback
            for element in response.css('a'):
                link = element.css('::attr(href)').get()
                text = element.css('::text').get()
                if link and text and len(text) > 10:
                    item = OpportunityItem()
                    item['title'] = text.strip()
                    item['company'] = "Unknown"
                    item['link'] = response.urljoin(link)
                    item['description'] = "Generic Link"
                    item['source_domain'] = domain
                    yield item
