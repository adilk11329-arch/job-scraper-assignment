# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


class DuplicatesPipeline:
    """
    Pipeline to filter out duplicate job entries based on URL.
    This prevents saving the same job multiple times.
    """

    def __init__(self):
        self.seen_urls = set()  # Set to track URLs we've already processed

    def process_item(self, item, spider):
        """
        Process each scraped item and drop duplicates.
        """
        adapter = ItemAdapter(item)
        url = adapter.get('url')

        if url in self.seen_urls:
            spider.logger.info(f"Duplicate job found: {url}")
            from scrapy.exceptions import DropItem
            raise DropItem(f"Duplicate item found: {url}")
        else:
            self.seen_urls.add(url)
            return item


class JobscraperPipeline:
    """
    Default pipeline for processing scraped items.
    Can be extended for additional data cleaning or validation.
    """

    def process_item(self, item, spider):
        """
        Process the item - currently just returns it as-is.
        Add custom processing logic here if needed.
        """
        return item
