import google.generativeai as genai
from celery import shared_task
from django.conf import settings
from .models import Review

@shared_task
def analyze_review_task(review_id):
    try:
        review = Review.objects.get(id=review_id)
        
        # Настройка API
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        Ти — суворий автоматичний модератор. 
        Якщо текст містить нецензурну лексику, образи або спам — відповідай: REJECT.
        Якщо текст нормальний — відповідай: APPROVE.
        
        Текст: "{review.text}"
        """
        
        response = model.generate_content(prompt)
        
        # Проверка наличия текста в ответе (защита от пустых ответов API)
        if response and response.text:
            result = response.text.strip().upper()
            
            if "APPROVE" in result:
                review.is_approved = True
            else:
                review.is_approved = False
                
            review.save()
            return f"Рецензія {review_id} оброблена. Вердикт: {result}"
        else:
            return f"Помилка: API вернув порожню відповідь для рецензії {review_id}"

    except Exception as e:
        # Логируем ошибку, чтобы видеть её в терминале Celery
        print(f"CRITICAL ERROR in analyze_review_task: {str(e)}")
        return f"Помилка при обробці рецензії {review_id}: {str(e)}"