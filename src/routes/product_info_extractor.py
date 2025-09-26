
import requests
from bs4 import BeautifulSoup
import re

def extract_info_from_url(url):
    try:
        response = requests.get(url)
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

        # Attempt to extract product name from title or specific tags
        name_tag = soup.find('h1') or soup.find('h2') or soup.find('meta', property='og:title')
        if name_tag:
            product_data["name"] = name_tag.get_text(strip=True) if not name_tag.has_attr('content') else name_tag['content']
            # Clean up name if it contains brand or extra info
            product_data["name"] = re.sub(r'\|.*| - .*| – .*', '', product_data["name"]).strip()
            product_data["name"] = product_data["name"].replace("Nước hoa", "").strip()

        # More specific extraction logic can be added here based on common e-commerce structures
        # For example, looking for specific divs/spans with class names like 'product-price', 'scent-notes', etc.
        # This is a placeholder for more advanced scraping logic.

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



