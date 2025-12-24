import scrapy
from scrapy import Spider

class UniversalSpider(scrapy.Spider):
    name = 'universal'
    allowed_domains = []
    start_urls = []

    def __init__(self, *args, **kwargs):
        super(UniversalSpider, self).__init__(*args, **kwargs)

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse)

    def parse(self, response):
        pass