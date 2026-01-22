import logging
from typing import List, Optional
from sentence_transformers import SentenceTransformer, util
from PIL import Image
import os

logger = logging.getLogger(__name__)

class HybridClassifier:
    def __init__(self):
        # 1. rules (Exact Keywords - High Precision)
        self.rules = {
            "Code / Errors": ["def ", "import ", "function", "class ", "error", "exception", "traceback", "const ", "var ", "return ", "console.log", "java", "python", "cpp"],
            "Receipts / Payments": ["total", "amount", "paid", "transaction", "order", "invoice", "payment", "rupees", "tax", "bill", "upi"],
            "Events / Posters": ["venue", "date:", "time:", "speaker", "register", "join us", "webinar", "hackathon", "rsvp", "presents"],
            "Chat Conversations": ["typing...", "online", "last seen", "message", "whatsapp", "telegram", "sent", "read", "chat"],
            "Study Notes": ["chapter", "unit", "theorem", "definition", "formula", "lecture", "summary", "introduction", "conclusion"],
            "Shopping / Products": ["buy", "cart", "add to bag", "price", "discount", "off", "sale", "order", "shipping"],
        }
        
        # 2. Semantic Descriptions (for fallback)
        self.category_descriptions = {
            "Code / Errors": "programming code source code python javascript function error stacktrace exception compiler terminal screen",
            "Receipts / Payments": "invoice bill receipt payment transaction money total price tax purchase financial record paper",
            "Events / Posters": "event poster flyer advertisement webinar presentation conference meetup graphic design banner",
            "Chat Conversations": "chat messages messaging conversation sms dialogue text bubbles social media discussion phone screen",
            "Study Notes": "educational notes textbook handwriting study materials summary definition school university lecture notebook page",
            "Shopping / Products": "e-commerce product page online shopping buy button discount price tag item details marketplace",
        }

        # Text Model
        try:
            logger.info("Loading Text Classifier Model (all-MiniLM-L6-v2)...")
            self.text_model = SentenceTransformer('all-MiniLM-L6-v2')
            self.category_names = list(self.category_descriptions.keys())
            self.text_category_embeddings = self.text_model.encode(list(self.category_descriptions.values()), convert_to_tensor=True)
            self.has_text_model = True
        except Exception as e:
            logger.error(f"Failed to load Text Classifier: {e}")
            self.has_text_model = False

        # Vision Model (CLIP)
        try:
            logger.info("Loading Vision Classifier Model (clip-ViT-B-32)...")
            # We use the same 'clip-ViT-B-32' for both image and text encoding in CLIP space
            self.vision_model = SentenceTransformer('clip-ViT-B-32')
            self.vision_category_embeddings = self.vision_model.encode(list(self.category_descriptions.values()), convert_to_tensor=True)
            self.has_vision_model = True
        except Exception as e:
            logger.error(f"Failed to load Vision Classifier: {e}")
            self.has_vision_model = False

    def classify(self, text: str, image_path: str = None) -> List[str]:
        categories = []
        text_lower = text.lower() if text else ""
        
        # A. Keyword Matching (Fastest)
        if text_lower:
            for category, keywords in self.rules.items():
                if any(keyword in text_lower for keyword in keywords):
                    if category not in categories:
                        categories.append(category)

        # B. Text Semantic Matching (If no keywords & text exists)
        if not categories and text_lower and self.has_text_model:
            try:
                text_embedding = self.text_model.encode(text, convert_to_tensor=True)
                cosine_scores = util.cos_sim(text_embedding, self.text_category_embeddings)[0]
                best_idx = int(cosine_scores.argmax())
                best_score = float(cosine_scores[best_idx])
                
                if best_score > 0.25:
                    categories.append(self.category_names[best_idx])
                    logger.info(f"Text Semantic Match: {self.category_names[best_idx]} ({best_score:.2f})")
            except Exception as e:
                logger.error(f"Text semantic error: {e}")

        # C. Vision Semantic Matching (If still no categories & image exists)
        if not categories and image_path and self.has_vision_model and os.path.exists(image_path):
            try:
                image = Image.open(image_path)
                image_embedding = self.vision_model.encode(image, convert_to_tensor=True)
                
                cosine_scores = util.cos_sim(image_embedding, self.vision_category_embeddings)[0]
                best_idx = int(cosine_scores.argmax())
                best_score = float(cosine_scores[best_idx])
                
                # CLIP scores are often lower, so threshold might need adjustment (e.g. 0.2)
                logger.info(f"Vision Best Match: {self.category_names[best_idx]} (Score: {best_score:.4f})")
                
                if best_score > 0.20: 
                    categories.append(self.category_names[best_idx])
            except Exception as e:
                logger.error(f"Vision classification error: {e}")

        if not categories:
            categories.append("Uncategorized")
            
        return list(set(categories))

classifier = HybridClassifier()
