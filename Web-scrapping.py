import urllib.request
import urllib.error
import re
from urllib.parse import urljoin
from datetime import datetime

# Определяем список ключевых слов:
KEYWORDS = ['дизайн', 'фото', 'web', 'python']


def fetch_page(url):
    """Получает HTML-страницу по URL"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode('utf-8')
    except urllib.error.URLError as e:
        print(f"Ошибка загрузки страницы: {e}")
        return None


def extract_articles(html):
    """Извлекает статьи из HTML с улучшенным парсингом"""
    articles = []

    # Используем регулярное выражение для поиска всех статей
    article_pattern = r'<article[^>]*>(.*?)</article>'
    article_matches = re.finditer(article_pattern, html, re.DOTALL)

    for match in article_matches:
        article_html = match.group(1)
        try:
            # Извлекаем заголовок и ссылку
            title_match = re.search(r'<h2[^>]*>\s*<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', article_html, re.DOTALL)
            if not title_match:
                continue

            relative_url = title_match.group(1)
            title_html = title_match.group(2)
            full_url = urljoin('https://habr.com', relative_url)

            # Очищаем заголовок от HTML-тегов
            title = re.sub(r'<[^>]+>', '', title_html).strip()

            # Извлекаем дату из time тега
            date = "Неизвестно"
            time_match = re.search(r'<time[^>]*datetime="([^"]*)"[^>]*>', article_html)
            if time_match:
                datetime_str = time_match.group(1)
                try:
                    # Преобразуем в читаемый формат даты
                    dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                    date = dt.strftime('%Y-%m-%d %H:%M')
                except:
                    date = datetime_str.split('T')[0]

            # Извлекаем preview-текст (пробуем разные варианты классов)
            preview = ""
            preview_patterns = [
                r'<div[^>]*class="[^"]*article-formatted-body[^"]*"[^>]*>(.*?)</div>',
                r'<div[^>]*class="[^"]*tm-article-body[^"]*"[^>]*>(.*?)</div>',
                r'<div[^>]*class="[^"]*tm-article-snippet[^"]*"[^>]*>(.*?)</div>'
            ]

            for pattern in preview_patterns:
                preview_match = re.search(pattern, article_html, re.DOTALL)
                if preview_match:
                    preview_html = preview_match.group(1)
                    preview = re.sub(r'<[^>]+>', '', preview_html).strip()
                    preview = re.sub(r'\s+', ' ', preview)  # Убираем лишние пробелы
                    if preview:
                        break

            articles.append({
                'date': date,
                'title': title,
                'link': full_url,
                'preview': preview
            })

        except Exception as e:
            continue

    return articles


def contains_keyword(text, keywords):
    """Проверяет, содержит ли текст хотя бы одно ключевое слово (целые слова)"""
    text_lower = text.lower()
    for keyword in keywords:
        # Используем регулярное выражение для поиска целых слов
        if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', text_lower):
            return True
    return False


def main():
    print("Поиск статей по ключевым словам:", ", ".join(KEYWORDS))
    print("-" * 80)

    url = "https://habr.com/ru/articles/"
    html = fetch_page(url)

    if not html:
        print("Не удалось загрузить страницу.")
        return

    articles = extract_articles(html)
    print(f"Найдено статей на странице: {len(articles)}")

    found = False
    for article in articles:
        # Ищем ключевые слова в заголовке и preview
        search_text = f"{article['title']} {article['preview']}"
        if contains_keyword(search_text, KEYWORDS):
            print(f"{article['date']} – {article['title']} – {article['link']}")
            found = True

    if not found:
        print("Статьи с указанными ключевыми словами не найдены.")


if __name__ == "__main__":
    main()