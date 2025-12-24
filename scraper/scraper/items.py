import scrapy

class OpportunityItem(scrapy.Item):
    title = scrapy.Field()
    company = scrapy.Field()
    link = scrapy.Field()
    description = scrapy.Field()
    source_domain = scrapy.Field()
