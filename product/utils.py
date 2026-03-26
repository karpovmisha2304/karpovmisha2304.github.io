import pandas as pd
import re

FALLBACK_PASTRIES = [
    "Рулетик с маком",
    "Ватрушка с творогом",
    "Рулетик с корицей",
    "Пирожок с капустой",
    "Пирожок с картофелем и грибами",
    "Пицца домашняя",
    "Пирожок с мясом",
    "Ватрушка с джемом",
    "Булочка с брусникой",
    "Сосиска в тесте",
    "Пирожок с ветчиной и сыром",
    "Пирожок с яблоком",
    "Булочка с абрикосовым джемом"
]

def parse_menu(file_path):
    df = pd.read_excel(file_path, sheet_name=0, header=None)

    weight_pattern = re.compile(r'\s+\d+(?:/\d+)*.*$')

    def clean_name(cell):
        if pd.isna(cell):
            return None
        cell = str(cell).strip()
        if not cell or cell.startswith('('):
            return None
        cleaned = weight_pattern.sub('', cell).strip().strip('"')
        if not cleaned or cleaned.isdigit() or not any(c.isalpha() for c in cleaned):
            return None
        return cleaned

    DAYS = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт']
    menu_by_day = {day: {'salads': [], 'soups': [], 'mains': [], 'sides': []} for day in DAYS}
    pastries = []
    current_day = None

    COL_DAY = 0
    COL_CAT = 1
    COL_SALAD = 2
    COL_SOUP = 4
    COL_MAIN = 6
    COL_SIDE = 9

    # Отладка колонки B
    print("=== Значения в колонке B (категории) ===")
    for idx, row in df.iterrows():
        cat_val = row[COL_CAT] if pd.notna(row[COL_CAT]) else ''
        print(f"Строка {idx}: {cat_val!r}")

    menu_section = True
    for idx, row in df.iterrows():
        # Остановка, если индекс строки превышает 34 (35-я строка с индексом 34 включительно)
        if idx > 34:
            print("Достигнута строка с индексом 35, парсинг остановлен")
            break

        if not menu_section:
            break

        cat_val = row[COL_CAT] if pd.notna(row[COL_CAT]) else ''
        if isinstance(cat_val, str) and 'выпечка' in cat_val.lower():
            print(f"\n--- Найден раздел 'Выпечка' в строке {idx} ---")
            for j in range(idx + 1, len(df)):
                pastry_cell = df.iloc[j, COL_SALAD] if pd.notna(df.iloc[j, COL_SALAD]) else ''
                name = clean_name(pastry_cell)
                if name:
                    pastries.append(name)
                    print(f"  Добавлена выпечка: {name}")
            menu_section = False
            break

        day_val = row[COL_DAY] if pd.notna(row[COL_DAY]) else ''
        if isinstance(day_val, str) and day_val.strip() in DAYS:
            current_day = day_val.strip()
            print(f"День {current_day} найден в строке {idx}")

        if current_day is None:
            continue

        # Салаты
        name = clean_name(row[COL_SALAD] if pd.notna(row[COL_SALAD]) else '')
        if name:
            menu_by_day[current_day]['salads'].append(name)

        # Супы
        name = clean_name(row[COL_SOUP] if pd.notna(row[COL_SOUP]) else '')
        if name:
            menu_by_day[current_day]['soups'].append(name)

        # Горячие
        name = clean_name(row[COL_MAIN] if pd.notna(row[COL_MAIN]) else '')
        if name:
            menu_by_day[current_day]['mains'].append(name)

        # Гарниры (колонка J, индекс 9)
        side_val = row[COL_SIDE] if pd.notna(row[COL_SIDE]) else ''
        if isinstance(side_val, (int, float)):
            side_val = str(int(side_val)) if side_val == int(side_val) else str(side_val)
        name = clean_name(side_val)
        if name:
            menu_by_day[current_day]['sides'].append(name)

    if not pastries:
        print("\n--- Выпечка не найдена, используется запасной список ---")
        pastries = FALLBACK_PASTRIES.copy()

    print("\n=== ИТОГОВОЕ МЕНЮ ===")
    for day in DAYS:
        print(f"{day}: салаты {len(menu_by_day[day]['salads'])}, супы {len(menu_by_day[day]['soups'])}, "
              f"горячие {len(menu_by_day[day]['mains'])}, гарниры {len(menu_by_day[day]['sides'])}")
    print(f"Выпечка ({len(pastries)} шт.): {pastries}")

    return menu_by_day, pastries