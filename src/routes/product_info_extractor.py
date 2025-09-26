
import requests
from bs4 import BeautifulSoup
import re
import json

def extract_info_from_url(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
        soup = BeautifulSoup(response.text, 'html.parser')

        product_data = {
            "name": "",
            "type": "Eau de Parfum", # Default
            "longevity": "6-8 giờ",
            "sillage": "1-1.5 mét",
            "occasion": "Mọi mùa, Mọi thời điểm",
            "usage_context": "Đa dụng, phù hợp mọi hoàn cảnh",
            "target_audience": "Mọi giới tính, mọi độ tuổi",
            "mood": "Cân bằng, hài hòa, linh hoạt",
            "special_notes": "",
            "daily_usage": "Mọi lúc trong ngày",
            "natural_environment": "",
            "scent_elements": "",
            "style_description": "",
            "emotion": "",
            "scent_metaphor": "",
            "styling_props": "",
            "signature_trait": "",
            "sensory_description": "",
            "gender_model": "",
            "lifestyle_context": "",
            "product_personality": "",
            "story_elements": "",
            "suitable_for": "",
            "lifestyle_style": ""
        }

        # Extract product name
        name_tag = soup.find('h1', class_=re.compile(r'product|title', re.I)) or \
                   soup.find('h2', class_=re.compile(r'product|title', re.I)) or \
                   soup.find('meta', property='og:title')
        if name_tag:
            product_data["name"] = name_tag.get_text(strip=True) if not name_tag.has_attr('content') else name_tag['content']
            product_data["name"] = re.sub(r'\|.*| - .*| – .*', '', product_data["name"]).strip()
            product_data["name"] = product_data["name"].replace("Nước hoa", "").strip()

        # Extract description/special notes
        description_tag = soup.find('div', class_=re.compile(r'description|content', re.I)) or \
                          soup.find('p', class_=re.compile(r'description|content', re.I))
        if description_tag:
            text_content = description_tag.get_text(separator=' ', strip=True)
            product_data["special_notes"] = (text_content[:200] + '...') if len(text_content) > 200 else text_content

        # Extract scent notes (Mùi hương chính) from the right sidebar
        scent_accords_div = soup.find('div', class_='muichinh')
        if scent_accords_div:
            scent_elements = [a.get_text(strip=True) for a in scent_accords_div.find_all('a')]
            if scent_elements:
                product_data["scent_elements"] = ", ".join(scent_elements)

        # Extract longevity and sillage from the right sidebar (icons)
        # This requires more specific parsing of the icon-based information
        # For now, we'll look for text patterns near these icons
        longevity_sillage_div = soup.find('div', class_='thongso-nuochoa')
        if longevity_sillage_div:
            longevity_match = re.search(r'Lưu đến (\d+h)', longevity_sillage_div.get_text())
            if longevity_match: product_data["longevity"] = longevity_match.group(1)
            sillage_match = re.search(r'Toả (\~\d+\.\d+ mét)', longevity_sillage_div.get_text())
            if sillage_match: product_data["sillage"] = sillage_match.group(1)

        # Extract occasion (Dùng khi nào) - Mùa (Xuân, Hè, Thu, Đông) and Thời điểm (Ngày, Đêm)
        occasion_elements = []
        for season in ['Xuân', 'Hè', 'Thu', 'Đông']:
            if soup.find('div', string=season, class_='active'): # Assuming 'active' class for selected
                occasion_elements.append(season)
        for time_of_day in ['Ngày', 'Đêm']:
            if soup.find('div', string=time_of_day, class_='active'):
                occasion_elements.append(time_of_day)
        if occasion_elements: product_data["occasion"] = ", ".join(occasion_elements)

        return product_data

    except requests.exceptions.RequestException as e:
        print(f"Error accessing URL {url}: {e}")
        return None
    except Exception as e:
        print(f"Error parsing URL {url}: {e}")
        return None

def search_product_info(product_name):
    # This function would ideally use omni_search to find product details
    # For now, it's a placeholder that returns a generic structure
    print(f"Searching for product information for: {product_name}")
    # In a real scenario, this would involve calling omni_search and parsing results
    # For demonstration, returning a simplified structure
    return {
        "name": product_name,
        "type": "Eau de Parfum",
        "longevity": "6-8 giờ",
        "sillage": "1-1.5 mét",
        "occasion": "Mọi mùa, Mọi thời điểm",
        "usage_context": "Đa dụng, phù hợp mọi hoàn cảnh",
        "target_audience": "Mọi giới tính, mọi độ tuổi",
        "mood": "Cân bằng, hài hòa, linh hoạt",
        "special_notes": "Hương thơm độc đáo, lưu hương lâu",
        "daily_usage": "Mọi lúc trong ngày",
        "natural_environment": "Khu vườn xanh mát, bờ hồ yên ả",
        "scent_elements": "Hương hoa, gỗ, xạ hương",
        "style_description": "Hiện đại, tinh tế",
        "emotion": "Tự tin, cuốn hút",
        "scent_metaphor": "Như làn gió thoảng qua",
        "styling_props": "Chai nước hoa, hoa, lá",
        "signature_trait": "Độc đáo, khó quên",
        "sensory_description": "Mềm mại, dễ chịu",
        "gender_model": "",
        "lifestyle_context": "",
        "product_personality": "",
        "story_elements": "",
        "suitable_for": "",
        "lifestyle_style": ""
    }


def get_product_details(product_input):
    if product_input.startswith("http"):
        return extract_info_from_url(product_input)
    else:
        return search_product_info(product_input)



