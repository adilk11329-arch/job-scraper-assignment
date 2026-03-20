from scrapy.utils.project import get_project_settings
s = get_project_settings()
print('FEEDS', s.get('FEEDS'))
print('FEED_EXPORT_ENCODING', s.get('FEED_EXPORT_ENCODING'))
print('PROJECT_PATH', s.get('PROJECT_DIR', 'unknown'))
