# backend/app/core/multimodal.py
import cv2
import pytesseract
from PIL import Image
import fitz  # PyMuPDF

class MultimodalAnalyzer:
    """多模态分析器"""
    
    def extract_ppt_text(self, ppt_path: str) -> list:
        """从PPT中提取每页的文字和图片"""
        pages = []
        doc = fitz.open(ppt_path)
        for page_num, page in enumerate(doc):
            # 提取文字
            text = page.get_text()
            
            # 提取图片
            images = []
            for img in page.get_images():
                pix = fitz.Pixmap(doc, img[0])
                img_data = pix.tobytes("png")
                # OCR识别图片中的文字
                ocr_text = pytesseract.image_to_string(Image.open(io.BytesIO(img_data)))
                images.append(ocr_text)
            
            pages.append({
                'page_num': page_num + 1,
                'text': text,
                'ocr_text': ' '.join(images),
                'full_text': text + ' ' + ' '.join(images)
            })
        return pages
    
    def align_audio_with_ppt(self, transcript_segments: list, ppt_pages: list) -> list:
        """将音频片段与PPT页面关联"""
        aligned = []
        
        for seg in transcript_segments:
            # 提取关键词
            keywords = extract_keywords(seg['text'])
            
            # 找到最相关的PPT页面
            best_match = None
            best_score = 0
            
            for page in ppt_pages:
                score = calculate_similarity(keywords, page['full_text'])
                if score > best_score:
                    best_score = score
                    best_match = page
            
            aligned.append({
                'timestamp': seg['start'],
                'text': seg['text'],
                'related_ppt_page': best_match['page_num'] if best_match else None,
                'relevance_score': best_score
            })
        
        return aligned
    
    def generate_multimodal_summary(self, aligned_data: list, ppt_pages: list) -> dict:
        """生成多模态摘要"""
        summary = {
            'timeline': [],
            'key_slides': [],
            'discussion_per_slide': {}
        }
        
        for item in aligned_data:
            if item['related_ppt_page']:
                page = item['related_ppt_page']
                if page not in summary['discussion_per_slide']:
                    summary['discussion_per_slide'][page] = []
                summary['discussion_per_slide'][page].append(item['text'])
        
        return summary