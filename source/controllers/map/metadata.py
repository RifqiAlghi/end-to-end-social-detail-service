from datetime import datetime

class Metadata:
    def __init__(self):
        pass
    
    def generate(self, data, **kwargs):
        tags = kwargs.get('tags')
        path_data_raw = kwargs.get('path_data_raw')
        
        metadata = {
            "link" : kwargs.get('link'),
            "id" : kwargs.get('id'),
            "tags": tags if isinstance(tags, list) else [tags],
            "source": kwargs.get('source'),
            "title": kwargs.get('title'),
            "sub_title": None,
            "range_data": kwargs.get('range_data'),
            "create_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "update_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "desc": kwargs.get('desc'),
            "category": kwargs.get('category'),
            "sub_category": kwargs.get('sub_category'),
            "path_data_raw": path_data_raw if isinstance(path_data_raw, list) else [path_data_raw],
            "crawling_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "crawling_time_epoch": int(datetime.now().timestamp()),
            "table_name": kwargs.get('table_name'),
            "country_name": kwargs.get('country_name'),
            "level": kwargs.get('level'),
            "stage": "Crawling data",
            "update_schedule": kwargs.get('update_schedule'),
            "data": data
        }
        
        return metadata
    