from controllers import Controllers
import requests
import json
from httpx import AsyncClient
import json
from controllers.map.metadata import Metadata
from s3 import S3

class MapCrawling(Controllers):
    HEADERS = {
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9,id;q=0.8',
    'content-type': 'application/json',
    'origin': 'https://isim.ptsi.co.id',
    'priority': 'u=1, i',
    'sec-ch-ua': '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Linux"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
}

# Cookie juga bisa dimasukkan ke dalam parameter headers, tetapi lebih baik menggunakan parameter cookies
    COOKIES = {
    'sdg_cities_session': 'c567173f4857cbf826b9d0c7155bb6dd3d44711c',
    'XSRF-TOKEN': 'eyJpdiI6Ik9SNlpnMk0zRGZ1djk3T3NlSThkVUE9PSIsInZhbHVlIjoieGdLaTExaEdDZFVrYjFSdTAzWnBuTjk0NkZJYWVWNUF0ZFdhNUZZM2VhbW9XYVovYzMxclpUUWhadFAxT3JoT0FtTFVnVWZ1cldNZVphaDlYMHA2eEtwK3B3QXRPangvSXIvUmExdmhpeWdrbGxhR2NNMmFKd1pVcDJ5T1cxR04iLCJtYWMiOiI0MWRkYjE4MzMzZDYyODBjZjc5OGUxYTU3ZGExZWE2YjMyYTE2NjE4NmUxYzUxNjZlNjcyOGQ1YmQwMjVlZDM2IiwidGFnIjoiIn0%3D',
    'i_sim_session': 'eyJpdiI6IlNmV09iMjNYZ3VXT2taenl2UVlWV0E9PSIsInZhbHVlIjoiaE1Pd2EvaVVpdTN3cEh3eVpici9HZnBvdExJbWN0MzMxUCsyWUxNSEowa2xCNDc1R0E0eGtlWkh0T08zc1pRQW1xK0MzbGE1NWZNaG5sZUJvYTUzR2dhV1M3VlQvaTdGMTRkM2N3cFJYV0hxVDhrVXR6c3pXU0FOcnFqVEk2R0IiLCJtYWMiOiIxYTE0MDg3ZWQ0OTFiNTg5YWE3MGVjZjE0MjE5MjRhZGMzNDhhZmYwYjYxM2Y1MTlmNzI1YjliNzc2NWJhMWU5IiwidGFnIjoiIn0%3D',
}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
    async def fetch_regions(self, year):
        url = f'https://isim.ptsi.co.id/cities/index.php/api/indonesia_map'
        json_data = {'tahun': year}
        
        try:
            async with AsyncClient() as client:
                response = await client.post(url, headers=self.HEADERS, cookies=self.COOKIES, json=json_data)
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"Error saat mengambil wilayah: {e}")
            return None

    async def fetch_indicators(self, year):
        url = f'https://isim.ptsi.co.id/cities/index.php/api/indonesia_map/get_indikator_tahun/{year}'
        
        try:
            async with AsyncClient() as client:
                response = await client.get(url, headers=self.HEADERS, cookies=self.COOKIES)
                response.raise_for_status()
                return response.json()
        except Exception as e:
            print(f"Error saat mengambil data kinerja: {e}")
            return None
    
    
    async def handler(self):
        years = [2022, 2023, 2024]
        data_merged = {}
        
        for year in years:
            regions = await self.fetch_regions(year)
            indicators = await self.fetch_indicators(year)
            
            if regions is None or indicators is None:
                print(f"Error saat mengambil data untuk tahun {year}")
                continue
            
            data_merged= {
                "regions": regions,
                "indicators": indicators,
            }
            
            metadata_generator = Metadata()
            metadata = metadata_generator.generate(
               data=data_merged,
               link=f'https://isim.ptsi.co.id/map#',
               tags=['isim.ptsi.co.id'],
               source='isim',
               title='map',
               path_data_raw=f's3://ai-pipeline-raw-data/data/data_statistics/isim/map/json/map_{year}.json',
               country_name='Indonesia',
               level='kabupaten/kota',
               update_schedule='yearly'
                
            )
            
            file_name = f'region_and_indicators_{year}.json'
            with open(file_name, 'w') as json_file:
                json.dump(metadata, json_file, indent=4)
                
            S3.upload_json(metadata['path_data_raw'][0].replace('s3://ai-pipeline-raw-data/', ''), metadata)
            print(f"Data untuk tahun {year} berhasil dikirim ke S3")

        self.log.info(f"Data Merged successfully")
            
            
    