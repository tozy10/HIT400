import os
from dotenv import load_dotenv
load_dotenv()


url = f"http://api.openweathermap.org/data/2.5/weather?q=Harare,zw&APPID={os.getenv('API_KEY')}&units=metric"
print(url)