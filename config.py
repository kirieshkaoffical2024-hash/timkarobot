import os
from dotenv import load_dotenv

load_dotenv()

# Только токен бота - больше ничего!
BOT_TOKEN = os.getenv('BOT_TOKEN')

# Прокси (если нужен)
PROXY_URL = os.getenv('PROXY_URL')

# Правила замены слов
WORD_REPLACEMENTS = {
    'тимурус': 'дамирус',
    'тимур': 'дамир',
    'timurus': 'damirus',
    'timur': 'damir',
}

SIMILAR_REPLACEMENTS = {
    'тимурчик': 'дамирчик',
    'тимурка': 'дамирка',
    'тимуша': 'дамуша',
    'тимоха': 'дамоха',
    'тимон': 'дамон',
    'тимурик': 'дамирик',
    'тимурушка': 'дамирушка',
    'тимурочек': 'дамирочек',
    'тимурчег': 'дамирчег',
    'тимка': 'дамка',
    'тимыч': 'дамыч',
}

ALL_REPLACEMENTS = {**WORD_REPLACEMENTS, **SIMILAR_REPLACEMENTS}
