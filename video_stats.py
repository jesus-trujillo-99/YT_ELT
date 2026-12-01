import requests
import json
import os
from dotenv import load_dotenv
from datetime import date

load_dotenv(dotenv_path="./.env")

API_KEY = os.getenv("API_KEY")
CHANNEL_HANDLE = "MrBeast"

def get_playlist_id():

    try:
        url = f"https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle={CHANNEL_HANDLE}&key={API_KEY}"

        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        json.dumps(data, indent=4) # 4 is a standard indentation

        channel_items = data["items"][0] 

        channel_playlist_id = channel_items["contentDetails"]["relatedPlaylists"]["uploads"]

        return channel_playlist_id

    except requests.exceptions.RequestException as e:
        raise e 





def get_video_ids(playlistId):

    video_ids = []
    maxResults = 50
    pageToken = None
    base_url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults={maxResults}&playlistId={playlistId}&key={API_KEY}"

    """
    This part of the code create an infinite loop until a break statement is encountered. (while True ... break)
    
    url = base_url ===> at the start of every iteration, a brand new URL is created. In this case, the URL is resetted to the initial value of base_url to which later
                it will be concatenated the token for the next page
    
    if pageToken: ===> if the variable pageToken contains a value, then it will return True. On the first iteration, as the value was set to None, this returns False
                so this first block gets skipped
    """
    try:
        while True:
            url = base_url
            
            if pageToken:
                url += f"&pageToken={pageToken}"
            
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            for item in data.get('items', []):
                video_id = item['contentDetails']['videoId']
                video_ids.append(video_id)

            pageToken = data.get('nextPageToken')

            if not pageToken:
                break

        return video_ids

    except requests.exceptions.RequestException as e:
        raise e







def extract_video_data(video_ids):
    extracted_data = []

    try:
        for video_id in video_ids:
            url = f"https://youtube.googleapis.com/youtube/v3/videos?part=contentDetails&part=snippet&part=statistics&id={video_id}&key={API_KEY}"
            
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", []):
                video_id = item['id']
                snippet = item['snippet']
                contentDetails = item['contentDetails']
                statistics = item['statistics']

                video_data = {
                    "video_id": video_id,
                    "title": snippet['title'],
                    "publishedAt": snippet['publishedAt'],
                    "duration": contentDetails['duration'],
                    "viewCount": statistics.get('viewCount', None),
                    "likeCount": statistics.get('likeCount', None),
                    "commentCount": statistics.get('commentCount', None)
                }    

                extracted_data.append(video_data)

        return extracted_data

    except requests.exceptions.RequestException as e:
        raise e






"""
This part of the code saves extracted data on a json file format
utf-8 ===> supports special characters and emojies
json.dump ===> converts python objects in to a json file
extracted_data => data that was extracted
json_outfile => the file where the json data will be written
indent => to make it more readible
ensure_ascii => when False, words with accent remains the same, so no transformation in to english format is needed (José to Jos12as1)
"""



def save_to_json(extracted_data):
    file_path = f"./data/YT_data_{date.today()}.json"

    with open(file_path, "w", encoding="utf-8") as json_outfile:
        json.dump(extracted_data, json_outfile, indent=4, ensure_ascii=False)




playlistId = get_playlist_id()
video_ids = get_video_ids(playlistId)
video_data = extract_video_data(video_ids)
save_to_json(video_data)
