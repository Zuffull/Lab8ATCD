"""
Лабораторна робота 2.2 — Дослідження алгоритмів ідентифікації
Варіант 11:
  Рівень 1 (табл.Д8.1, варіант 11):
    Слово починається '#', далі може йти послідовність цифр,
    потім обов'язково '%' або '*' або послідовність A-Z.
    Закінчується символом '#'.
    Регулярний вираз: \d+(%|\*|([A-Z])+)#
  Рівень 2 (табл.Д8.2, варіант 11): regex = \d+(%|\*|([A-Z])+)#
    Скінченний автомат на основі оператора match/if (аналог switch)
  Рівень 3 (табл.Д8.3, варіант 11): роздільники: ' ' та ':'
    Файл → читання → розбиття регулярним виразом → перевірка кожного слова автоматом
"""

import re
import os
import tempfile


# ══════════════════════════════════════════════════════════
# Регулярний вираз для варіанту 11
# Синтаксис слова:
#   '#' потім цифри (0 або більше), потім ('%'|'*'|[A-Z]+), потім '#'
# ══════════════════════════════════════════════════════════

PATTERN_STR = r"^#\d*(%|\*|[A-Z]+)#$"
PATTERN = re.compile(PATTERN_STR)


# ══════════════════════════════════════════════════════════
# РІВЕНЬ 1 — Регулярні вирази; пошук у файлі
# ══════════════════════════════════════════════════════════

SAMPLE_WORDS = [
    "#123ABC#",      # відповідає: цифри + [A-Z]+
    "#0%#",          # відповідає: цифри + %
    "#**#",          # НЕ відповідає: ** не є одиничним *
    "#ABC#",         # відповідає: без цифр + [A-Z]+
    "##",            # НЕ відповідає: немає % * [A-Z]
    "#99*#",         # відповідає
    "#XYZ#",         # відповідає
    "ABC#",          # НЕ відповідає: не починається з #
    "#123",          # НЕ відповідає: не закінчується #
    "#7%#",          # відповідає
    "#777ZZZ#",      # відповідає
    "#%#",           # відповідає: 0 цифр + %
    "#*#",           # відповідає: 0 цифр + *
    "hello",         # НЕ відповідає
    "#44AB#",        # відповідає
]


def create_sample_file(path: str):
    with open(path, "w", encoding="utf-8") as f:
        for word in SAMPLE_WORDS:
            f.write(word + "\n")


def demo_level1():
    print("\n" + "═" * 68)
    print("  РІВЕНЬ 1 — Регулярний вираз; пошук у файлі")
    print("═" * 68)
    print(f"\n  Синтаксис: слово починається '#', потім 0+ цифр,")
    print(f"  потім '%' або '*' або 1+ великих літер, закінчується '#'")
    print(f"\n  Регулярний вираз: {PATTERN_STR}")

    file_path = os.path.join(tempfile.gettempdir(), "lab2_2_words.txt")
    create_sample_file(file_path)

    print(f"\n  Читаємо файл: {file_path}")
    matches = []
    with open(file_path, encoding="utf-8") as f:
        for line in f:
            word = line.strip()
            if PATTERN.match(word):
                matches.append(word)

    print(f"\n  {'Слово':<20} {'Відповідає?'}")
    print("  " + "-" * 35)
    for word in SAMPLE_WORDS:
        ok = "✓ Так" if PATTERN.match(word) else "✗ Ні"
        print(f"  {word:<20} {ok}")

    print(f"\n  Знайдено {len(matches)} слів, що відповідають шаблону:")
    for m in matches:
        print(f"  → {m}")


# ══════════════════════════════════════════════════════════
# РІВЕНЬ 2 — Скінченний автомат (оператор match/if-elif)
# Стани: START → HASH1 → DIGITS → SUFFIX → END → ACCEPT / REJECT
# ══════════════════════════════════════════════════════════

class State:
    """Перелічувані стани автомата."""
    START  = "START"
    HASH1  = "HASH1"     # прочитано '#' на початку
    DIGITS = "DIGITS"    # читаємо цифри
    SUFFIX = "SUFFIX"    # читаємо '%', '*' або [A-Z]+
    HASH2  = "HASH2"     # прочитано кінцевий '#'
    DEAD   = "DEAD"      # помилковий стан


def finite_automaton(word: str) -> tuple[bool, list[tuple]]:
    """
    Скінченний автомат для розпізнавання:
    # {digit}* (%|*|[A-Z]+) #
    Повертає (accepted, transitions).
    """
    state = State.START
    transitions = []

    for ch in word:
        old = state
        if state == State.START:
            if ch == "#":
                state = State.HASH1
            else:
                state = State.DEAD
        elif state == State.HASH1:
            if ch.isdigit():
                state = State.DIGITS
            elif ch in ("%", "*"):
                state = State.SUFFIX
            elif ch.isupper():
                state = State.SUFFIX
            elif ch == "#":
                state = State.DEAD  # ## без суфіксу
            else:
                state = State.DEAD
        elif state == State.DIGITS:
            if ch.isdigit():
                state = State.DIGITS
            elif ch in ("%", "*"):
                state = State.SUFFIX
            elif ch.isupper():
                state = State.SUFFIX
            else:
                state = State.DEAD
        elif state == State.SUFFIX:
            if ch == "#":
                state = State.HASH2
            elif ch.isupper():
                state = State.SUFFIX  # продовжуємо [A-Z]+
            else:
                state = State.DEAD
        elif state == State.HASH2:
            state = State.DEAD  # після фінального '#' нічого не має бути
        elif state == State.DEAD:
            pass

        transitions.append((old, ch, state))

    # Приймальний стан
    accepted = (state == State.HASH2)
    return accepted, transitions


def demo_level2():
    print("\n" + "═" * 68)
    print("  РІВЕНЬ 2 — Скінченний автомат (if-elif, без бібліотек)")
    print("═" * 68)

    print("\n  Граф автомата (стани та переходи):")
    print("  START → '#' → HASH1 → digit* → DIGITS → '%'/'*'/[A-Z] → SUFFIX → '#' → HASH2(accept)")
    print("  Будь-який некоректний символ → DEAD")

    test_words = ["#123ABC#", "#%#", "##", "#99*#", "#XYZ#", "abc", "#*#", "#5Z#", "#5%ABC#"]

    print(f"\n  {'Слово':<20} {'Стани':<40} {'Результат'}")
    print("  " + "-" * 78)
    for word in test_words:
        ok, trans = finite_automaton(word)
        states_str = " → ".join(t[2] for t in trans)
        res = "✓ ПРИЙНЯТО" if ok else "✗ ВІДХИЛЕНО"
        print(f"  {word:<20} {states_str:<40} {res}")

    # Інтерактивна перевірка (один рядок)
    user = input("\n  Введіть рядок для перевірки (Enter — пропустити): ").strip()
    if user:
        ok, _ = finite_automaton(user)
        print(f"  → {'ПРИЙНЯТО ✓' if ok else 'ВІДХИЛЕНО ✗'}")


# ══════════════════════════════════════════════════════════
# РІВЕНЬ 3 — Файл з роздільниками ' ' та ':', таблиця переходів
# ══════════════════════════════════════════════════════════

DELIMITER_PATTERN = re.compile(r"[ :]+")

SAMPLE_TEXT_LINES = [
    "#ABC# hello #7%# world",
    "#99*#:#XYZ#:invalid",
    "word1 #Z# #12A# check:this",
    "## bad: #*# good",
    "#55ZZZ# test:case #%#",
]


def create_text_file(path: str):
    with open(path, "w", encoding="utf-8") as f:
        for line in SAMPLE_TEXT_LINES:
            f.write(line + "\n")


def demo_level3():
    print("\n" + "═" * 68)
    print("  РІВЕНЬ 3 — Таблиця переходів + читання файлу з роздільниками")
    print("═" * 68)

    # Таблиця переходів
    print("\n  Таблиця переходів скінченного автомата:")
    print(f"  {'Стан':<12} {'#':<8} {'digit':<8} {'%/*':<8} {'[A-Z]':<8} {'інше':<8}")
    print("  " + "-" * 54)
    table = [
        ("START",  "HASH1", "DEAD",  "DEAD",  "DEAD",  "DEAD"),
        ("HASH1",  "DEAD",  "DIGITS","SUFFIX","SUFFIX","DEAD"),
        ("DIGITS", "DEAD",  "DIGITS","SUFFIX","SUFFIX","DEAD"),
        ("SUFFIX", "HASH2", "DEAD",  "DEAD",  "SUFFIX","DEAD"),
        ("HASH2",  "DEAD",  "DEAD",  "DEAD",  "DEAD",  "DEAD"),
        ("DEAD",   "DEAD",  "DEAD",  "DEAD",  "DEAD",  "DEAD"),
    ]
    for row in table:
        print(f"  {row[0]:<12} {row[1]:<8} {row[2]:<8} {row[3]:<8} {row[4]:<8} {row[5]:<8}")

    # Читання файлу
    file_path = os.path.join(tempfile.gettempdir(), "lab2_2_text.txt")
    create_text_file(file_path)

    print(f"\n  Вміст файлу (роздільники: ' ' та ':'):")
    for line in SAMPLE_TEXT_LINES:
        print(f"  | {line}")

    print(f"\n  Результати перевірки слів:")
    accepted_total, rejected_total = 0, 0
    with open(file_path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            words = [w for w in DELIMITER_PATTERN.split(line.strip()) if w]
            for word in words:
                ok, _ = finite_automaton(word)
                mark = "✓" if ok else "✗"
                if ok:
                    accepted_total += 1
                else:
                    rejected_total += 1
                print(f"  Рядок {line_no}: {word:<22} {mark}")

    print(f"\n  Підсумок: прийнято {accepted_total}, відхилено {rejected_total}")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║  Лабораторна робота 2.2 — Ідентифікація  |  Варіант 11          ║")
    print("╚══════════════════════════════════════════════════════════════════╝")

    demo_level1()
    demo_level2()
    demo_level3()

    print("\n" + "═" * 68)
    print("  Виконання завершено.")
    print("═" * 68)
