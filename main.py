import requests
import json
import os
from urllib.parse import urlparse
from tqdm import tqdm

def get_subbreeds(breed):
    url = f'https://dog.ceo/api/breed/{breed}/list'
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception(f"Не удалось получить под-породы породы {breed}")
    return response.json()['message']

def get_random_image_url(breed, sub_breed=None):
    if sub_breed:
        url = f'https://dog.ceo/api/breed/{breed}/{sub_breed}/images/random'
    else:
        url = f'https://dog.ceo/api/breed/{breed}/images/random'
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception("Ошибка при получении изображения")
    return response.json()['message']

def upload_to_yadisk(yandex_token, disk_path, image_url):
    headers = {"Authorization": f"OAuth {yandex_token}"}
    upload_url = "https://cloud-api.yandex.net/v1/disk/resources/upload"
    params = {
        "path": disk_path,
        "url": image_url,
        "overwrite": "true"
    }
    response = requests.post(upload_url, headers=headers, params=params)
    if response.status_code != 202:
        raise Exception(f"Ошибка загрузки в Яндекс.Диск: {response.text}")

if __name__ == '__main__':
    breed = input("Введите породу (например, australian): ").lower()
    token = input("Введите OAuth токен от Яндекс.Диска: ")

    try:
        subbreeds = get_subbreeds(breed)
    except Exception as e:
        print(f"Ошибка: {e}")

    uploaded_files = []
    folder_path = f"{breed}"

    headers = {"Authorization": f"OAuth {token}"}
    response = requests.put("https://cloud-api.yandex.net/v1/disk/resources",
                            headers=headers, params={"path": folder_path})
    if response.status_code not in [201, 409]:
        print("Ошибка создания папки")

    print("Загрузка изображений...")
    if subbreeds:
        for sub in tqdm(subbreeds):
            try:
                image_url = get_random_image_url(breed, sub)
                filename = f"{breed}_{os.path.basename(urlparse(image_url).path)}"
                disk_path = f"{folder_path}/{filename}"
                upload_to_yadisk(token, disk_path, image_url)
                uploaded_files.append({"file_name": filename})
            except Exception as e:
                print(f"Ошибка при загрузке {sub}: {e}")
    else:
        try:
            image_url = get_random_image_url(breed)
            filename = f"{breed}_{os.path.basename(urlparse(image_url).path)}"
            disk_path = f"{folder_path}/{filename}"
            upload_to_yadisk(token, disk_path, image_url)
            uploaded_files.append({"file_name": filename})
        except Exception as e:
            print(f"Ошибка при загрузке: {e}")

    with open("output.json", "w", encoding='utf-8') as f:
        json.dump(uploaded_files, f, indent=2, ensure_ascii=False)

    print("Готово! Список загруженных файлов записан в output.json")