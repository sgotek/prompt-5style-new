from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
import re
import json
from .product_info_extractor import get_product_details

prompt_bp = Blueprint("prompt", __name__)

# Template prompts for each image type
PROMPT_TEMPLATES = {
    "image_type_1": """Tạo hình ảnh sản phẩm nước hoa {name} được lồng thông tin vào trong khung hình theo phong cách infographic chuyên nghiệp. Hình ảnh phải bao gồm:
- Chai nước hoa {name} được đặt ở vị trí trung tâm, kích thước cân đối với khung cảnh, không quá lớn.
- Khung thông tin sản phẩm với nền trong suốt hoặc màu nhẹ
- Thông tin chi tiết bằng tiếng Việt với font Unicode rõ ràng, dễ đọc (ví dụ: Arial, Times New Roman hoặc font có phong cách tương tự Canva, không lỗi tiếng Việt):
  + Tên sản phẩm: {name}
  + Loại: {type}
  + Lưu hương: {longevity}
  + Tỏa hương: {sillage}
  + Dùng khi nào: {occasion}
  + Dịp sử dụng: {usage_context}
  + Hợp với ai: {target_audience}
  + Cảm giác: {mood}
  + Điểm đặc biệt: {special_notes}
- Phong cách thiết kế hiện đại, chuyên nghiệp, phù hợp với {gender}
- Màu sắc hài hòa với tông màu của chai nước hoa
- Layout cân đối, dễ đọc, thông tin được sắp xếp khoa học""",

    "image_type_2": """Tạo hình ảnh sản phẩm {name} theo phong cách đồ họa thông tin (infographic) với các chi tiết chính được tích hợp một cách tinh tế bằng tiếng Việt - font Unicode rõ ràng, dễ đọc (ví dụ: Arial, Times New Roman hoặc font có phong cách tương tự Canva, không lỗi tiếng Việt):
- Chai nước hoa {name} là điểm nhấn chính, kích thước cân đối với tổng thể hình ảnh.
- Các biểu tượng và icon minh họa cho từng đặc tính
- Thông tin được trình bày dưới dạng infographic:
  + Biểu đồ lưu hương: {longevity}
  + Biểu đồ tỏa hương: {sillage}
  + Timeline sử dụng trong ngày: {daily_usage}
  + Wheel mùi hương với các note chính
- Màu sắc phù hợp với {gender} và tính cách sản phẩm
- Typography hiện đại, dễ đọc với font Unicode Việt Nam
- Layout sáng tạo, thông tin được visualize một cách hấp dẫn
- Background gradient hoặc pattern tinh tế""",

    "image_type_3": """Tạo hình ảnh chai nước hoa {name} hòa mình vào môi trường tự nhiên, phản chiếu mùi hương của nó:
- Chai {name} được đặt trong bối cảnh tự nhiên phù hợp với notes mùi hương, kích thước cân đối, không quá lớn so với khung cảnh.
- Môi trường tự nhiên: {natural_environment}
- Ánh sáng tự nhiên tạo hiệu ứng lung linh trên chai
- Các yếu tố tự nhiên xung quanh phản ánh mùi hương: {scent_elements}
- Thông tin sản phẩm ngắn gọn được tích hợp tinh tế, sử dụng font Unicode rõ ràng, dễ đọc (ví dụ: Arial, Times New Roman hoặc font có phong cách tương tự Canva, không lỗi tiếng Việt):
  + Tên: {name}
  + Phong cách: {style_description}
  + Cảm xúc: {emotion}
- Text overlay với font Unicode Việt Nam, màu sắc hài hòa với môi trường
- Composition cân đối giữa sản phẩm và thiên nhiên, tạo cảm giác tự nhiên, hài hòa.
- Mood phù hợp với {gender} và tính cách mùi hương""",

    "image_type_4": """Tạo một bức ảnh sản phẩm {name} độc đáo gợi lên trực quan mùi hương hoặc tâm trạng của sản phẩm:
- Góc chụp sáng tạo, khác biệt cho chai {name}, kích thước cân đối, không quá lớn so với tổng thể hình ảnh.
- Visual metaphor thể hiện mùi hương: {scent_metaphor}
- Hiệu ứng ánh sáng và bóng đổ tạo drama
- Màu sắc và texture gợi lên cảm giác mùi hương
- Props và styling phù hợp với concept: {styling_props}
- Thông tin sản phẩm ngắn gọn được tích hợp tinh tế, sử dụng font Unicode rõ ràng, dễ đọc (ví dụ: Arial, Times New Roman hoặc font có phong cách tương tự Canva, không lỗi tiếng Việt):
  + {name}
  + Đặc trưng: {signature_trait}
  + Cảm giác: {sensory_description}
- Typography nghệ thuật với font Unicode Việt Nam
- Composition tạo focus mạnh vào sản phẩm, đảm bảo sự hài hòa và tự nhiên.
- Mood và atmosphere phù hợp với {gender}""",

    "image_type_5": """Tạo hình ảnh một mô hình với sản phẩm {name} trong bối cảnh thực tế liên quan đến đặc tính của nước hoa:
- Model {gender_model} trong bối cảnh: {lifestyle_context}
- Chai {name} được tích hợp tự nhiên vào scene, kích thước cân đối, không quá lớn so với model và khung cảnh.
- Styling và makeup phù hợp với tính cách mùi hương
- Lighting và mood phản ánh đặc tính sản phẩm: {product_personality}
- Background và props hỗ trợ storytelling: {story_elements}
- Thông tin sản phẩm được đặt tinh tế, sử dụng font Unicode rõ ràng, dễ đọc (ví dụ: Arial, Times New Roman hoặc font có phong cách tương tự Canva, không lỗi tiếng Việt):
  + {name}
  + Phù hợp: {suitable_for}
  + Phong cách: {lifestyle_style}
- Text integration tự nhiên với font Unicode Việt Nam
- Color grading phù hợp với brand và {gender}
- Composition cân bằng giữa model, sản phẩm và thông tin, tạo cảm giác tự nhiên và hài hòa."""
}

def extract_product_info(product_input, gender):
    """Extract or generate product information based on input and gender"""
    
    # Use the new get_product_details to fetch information
    product_details = get_product_details(product_input)

    if not product_details:
        # Fallback to basic extraction if detailed info not found
        if "http" in product_input:
            product_name = product_input.split("/")[-1].replace("-", " ").replace("_", " ").title()
        else:
            product_name = product_input.strip()
        product_details = {"name": product_name}

    # Gender-based defaults
    if gender == "female":
        defaults = {
            "longevity": "6-8 giờ",
            "sillage": "1-1.5 mét", 
            "occasion": "Xuân, Hè, Ban ngày",
            "usage_context": "Đi làm, hẹn hò, gặp gỡ ban bè, dạo phố, tiệc nhẹ",
            "target_audience": "Nữ giới mọi độ tuổi, đặc biệt hợp người trẻ trung, hiện đại",
            "mood": "Nhẹ nhàng, tinh tế, nữ tính, tự do",
            "special_notes": "Mùi hoa trắng thuần khiết, không nồng, không gắt",
            "daily_usage": "Sáng và chiều",
            "natural_environment": "Vườn hoa, cánh đồng lavender, bờ biển",
            "scent_elements": "Hoa tươi, lá xanh, sương mai",
            "style_description": "Thanh lịch, nữ tính",
            "emotion": "Tươi mới, tự tin",
            "scent_metaphor": "Như làn gió xuân nhẹ nhàng",
            "styling_props": "Hoa tươi, vải lụa, ánh sáng mềm",
            "signature_trait": "Tinh tế, quyến rũ",
            "sensory_description": "Mềm mại, dịu dàng",
            "gender_model": "nữ",
            "lifestyle_context": "Café sáng, công viên, studio nghệ thuật",
            "product_personality": "Tươi trẻ, năng động",
            "story_elements": "Sách, hoa, ánh sáng tự nhiên",
            "suitable_for": "Phụ nữ hiện đại, yêu thích sự tinh tế",
            "lifestyle_style": "Minimalist, thanh lịch"
        }
    elif gender == "male":
        defaults = {
            "longevity": "8-10 giờ",
            "sillage": "1.5-2 mét",
            "occasion": "Thu, Đông, Tối, Ban đêm", 
            "usage_context": "Công việc, hẹn hò, sự kiện quan trọng, tiệc tối",
            "target_audience": "Nam giới trưởng thành, thành đạt, có cá tính mạnh mẽ",
            "mood": "Mạnh mẽ, nam tính, quyền lực, tự tin",
            "special_notes": "Gỗ đàn hương, xạ hương, gia vị ấm áp",
            "daily_usage": "Chiều và tối",
            "natural_environment": "Rừng thông, núi đá, bờ biển hoang sơ",
            "scent_elements": "Gỗ, đá, sương mù",
            "style_description": "Mạnh mẽ, nam tính",
            "emotion": "Tự tin, quyền lực",
            "scent_metaphor": "Như sức mạnh của đại dương",
            "styling_props": "Gỗ, kim loại, ánh sáng dramatic",
            "signature_trait": "Mạnh mẽ, cuốn hút",
            "sensory_description": "Ấm áp, từ tính",
            "gender_model": "nam",
            "lifestyle_context": "Văn phòng hiện đại, bar sang trọng, gym",
            "product_personality": "Mạnh mẽ, tự tin",
            "story_elements": "Laptop, đồng hồ, ánh sáng đô thị",
            "suitable_for": "Nam giới thành đạt, có cá tính",
            "lifestyle_style": "Business, hiện đại"
        }
    else:  # unisex
        defaults = {
            "longevity": "6-8 giờ",
            "sillage": "1-1.5 mét",
            "occasion": "Mọi mùa, Mọi thời điểm",
            "usage_context": "Đa dụng, phù hợp mọi hoàn cảnh",
            "target_audience": "Mọi giới tính, mọi độ tuổi",
            "mood": "Cân bằng, hài hòa, linh hoạt",
            "special_notes": "Cân bằng giữa tươi mát và ấm áp",
            "daily_usage": "Mọi lúc trong ngày",
            "natural_environment": "Công viên thành phố, bờ hồ",
            "scent_elements": "Cây xanh, nước, ánh sáng",
            "style_description": "Hiện đại, linh hoạt",
            "emotion": "Cân bằng, thoải mái",
            "scent_metaphor": "Như làn gió dịu mát",
            "styling_props": "Thiết kế tối giản, ánh sáng tự nhiên",
            "signature_trait": "Linh hoạt, dễ chịu",
            "sensory_description": "Cân bằng, dễ chịu",
            "gender_model": "unisex",
            "lifestyle_context": "Không gian mở, thiên nhiên đô thị",
            "product_personality": "Linh hoạt, hiện đại",
            "story_elements": "Thiết kế tối giản, thiên nhiên",
            "suitable_for": "Mọi người yêu thích sự đơn giản",
            "lifestyle_style": "Minimalist, đa năng"
        }
    
    # Merge fetched details with defaults, prioritizing fetched details
    final_product_info = defaults.copy()
    final_product_info.update(product_details)
    final_product_info["gender"] = gender # Ensure gender is always from input
    
    return final_product_info

def generate_prompts_for_product(product_input, gender):
    """Generate all 5 image type prompts for a single product"""
    
    product_info = extract_product_info(product_input, gender)
    
    prompts = {}
    for image_type, template in PROMPT_TEMPLATES.items():
        try:
            prompts[image_type] = template.format(**product_info)
        except KeyError as e:
            # Handle missing keys gracefully
            prompts[image_type] = f"Error generating prompt for {image_type}: Missing key {e}"
    
    return {
        "productName": product_info.get("name", product_info.get("product_name", f"Sản phẩm {product_input}")),
        "imageType1": prompts["image_type_1"],
        "imageType2": prompts["image_type_2"], 
        "imageType3": prompts["image_type_3"],
        "imageType4": prompts["image_type_4"],
        "imageType5": prompts["image_type_5"]
    }

@prompt_bp.route("/generate_prompts", methods=["POST"])
@cross_origin()
def generate_prompts():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        product_inputs = data.get("productInputs", [])
        gender = data.get("gender", "")
        
        if not product_inputs or not gender:
            return jsonify({"error": "Missing productInputs or gender"}), 400
            
        if len(product_inputs) > 10:
            return jsonify({"error": "Maximum 10 products allowed"}), 400
        
        # Generate prompts for each product
        all_prompts = []
        for product_input in product_inputs:
            if product_input.strip():  # Skip empty inputs
                product_prompts = generate_prompts_for_product(product_input.strip(), gender)
                all_prompts.append(product_prompts)
        
        return jsonify({"prompts": all_prompts})
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@prompt_bp.route("/generate_manus_task", methods=["POST"])
@cross_origin()
def generate_manus_task():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        prompts = data.get("prompts", [])
        
        if not prompts:
            return jsonify({"error": "No prompts provided"}), 400
        
        # Format task description for Manus
        task_description = "Tạo 5 loại hình ảnh sản phẩm nước hoa theo các prompt sau:\n\n"
        
        for i, product_prompts in enumerate(prompts, 1):
            product_name = product_prompts.get("productName", f"Sản phẩm {i}")
            task_description += f"=== {product_name} ===\n\n"
            
            task_description += f'**Hình ảnh 1 - Khung thông tin sản phẩm cho {product_name}:**\n{product_prompts.get("imageType1", "")}\n\n'
            task_description += f'**Hình ảnh 2 - Phong cách infographic cho {product_name}:**\n{product_prompts.get("imageType2", "")}\n\n'
            task_description += f'**Hình ảnh 3 - Sản phẩm trong thiên nhiên cho {product_name}:**\n{product_prompts.get("imageType3", "")}\n\n'
            task_description += f'**Hình ảnh 4 - Góc chụp thay thế cho {product_name}:**\n{product_prompts.get("imageType4", "")}\n\n'
            task_description += f'**Hình ảnh 5 - Mô hình trong môi trường cho {product_name}:**\n{product_prompts.get("imageType5", "")}\n\n'
            task_description += "---\n\n"
        
        task_description += "Lưu ý: Tất cả hình ảnh phải sử dụng font Unicode cho tiếng Việt, tối ưu theo format tham khảo, thay đổi ngữ cảnh tùy theo sản phẩm và giới tính."
        
        return jsonify({
            "instructions": "Sao chép nội dung bên dưới và dán vào Manus.im để tạo hình ảnh",
            "task_description": task_description
        })
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500



