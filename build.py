"""
build.py — NordicWeld v5 Unified Build Script
===============================================
Reads one JSON translation file per language and generates all 15 language pages.

HOW TO USE:
  python build.py

OUTPUT:
  lang/no/index.html   lang/no/clients.html   lang/no/welders.html
  lang/et/index.html   lang/et/clients.html   lang/et/welders.html
  lang/pl/index.html   lang/pl/clients.html   lang/pl/welders.html
  lang/ro/index.html   lang/ro/clients.html   lang/ro/welders.html
  lang/ru/index.html   lang/ru/clients.html   lang/ru/welders.html

TO EDIT TRANSLATIONS:
  Open the corresponding dict_XX.json file:
    dict_no.json  — Norwegian
    dict_et.json  — Estonian
    dict_pl.json  — Polish
    dict_ro.json  — Romanian
    dict_ru.json  — Russian
  Keys are English text as it appears in the HTML source files.
  Values are the translated replacement text.
"""

import os
import re
import json

# ── Configuration ─────────────────────────────────────────────────────────────

BASE_DIR = r"g:\My Drive\Thomas Andersson\Nordicweld\nordicweld_v5"
HTML_FILES = ["index.html", "clients.html", "welders.html"]
LANGS = ["no", "et", "pl", "ro", "ru"]

FLAGS = {
    "en": "gb",
    "no": "no",
    "et": "ee",
    "pl": "pl",
    "ro": "ro",
    "ru": "ru",
}
LANG_NAMES = {
    "en": "English (EN)",
    "no": "Norsk (NO)",
    "et": "Eesti (ET)",
    "pl": "Polski (PL)",
    "ro": "Română (RO)",
    "ru": "Русский (RU)",
}

# ── Path Fixes ────────────────────────────────────────────────────────────────

def fix_paths(content: str, lang: str) -> str:
    """
    Fix all relative asset/page paths for pages living at lang/{lang}/.
    Root pages use ./  but translated pages need to go up two levels: ../../
    """
    # HTML lang attribute
    content = content.replace('lang="en"', f'lang="{lang}"')
    # Images and assets (src= attributes)
    content = content.replace('src="./hero.jpg"',            'src="../../hero.jpg"')
    content = content.replace('src="./shipyard_welding.png"','src="../../shipyard_welding.png"')
    content = content.replace('src="./logos/',               'src="../../logos/')
    # CSS url() references in <style> block
    content = content.replace("url('./hero.jpg')",           "url('../../hero.jpg')")
    # Nav links: home logo link must go up to root
    content = content.replace('href="index.html"',           'href="../../index.html"')
    # clients.html / welders.html are siblings — no change needed
    return content

# ── Language Switcher ─────────────────────────────────────────────────────────

def build_switcher(lang: str, filename: str) -> str:
    """Build the complete HTML for the language switcher for a given lang/filename combo."""

    def make_link(target_lang: str) -> str:
        is_active = (target_lang == lang)
        a_class = (
            "flex items-center gap-3 px-4 py-2 hover:bg-primary transition-colors text-sm font-bold text-accent-orange"
            if is_active else
            "flex items-center gap-3 px-4 py-2 hover:bg-primary transition-colors text-sm text-secondary hover:text-primary"
        )
        # From lang/{lang}/ context:
        #   - English → go up two levels to root
        #   - Self (current lang) → same directory
        #   - Other langs → ../other_lang/filename
        if target_lang == "en":
            href = f"../../{filename}"
        elif target_lang == lang:
            href = filename
        else:
            href = f"../{target_lang}/{filename}"

        flag_src = f"https://flagcdn.com/w40/{FLAGS[target_lang]}.png"
        return f'<li><a href="{href}" class="{a_class}"><img src="{flag_src}" class="w-5 h-3.5 object-cover rounded-sm"> {LANG_NAMES[target_lang]}</a></li>'

    links = "\n                            ".join(
        make_link(l) for l in ["en", "no", "et", "pl", "ro", "ru"]
    )
    active_flag_src = f"https://flagcdn.com/w40/{FLAGS[lang]}.png"
    active_code = lang.upper()

    return f"""<!-- Global Language Switcher -->
                <div class="relative group cursor-pointer border-r md:border-r-0 md:border-l border-theme pr-4 md:pr-0 md:pl-4">
                    <div class="flex items-center gap-2 text-primary hover:text-accent-orange transition-colors font-head font-bold uppercase text-sm tracking-wider">
                        <img src="{active_flag_src}" alt="{LANG_NAMES[lang]}" class="w-6 h-4 md:w-8 md:h-5.5 object-cover shadow-sm rounded-sm">
                        <span class="hidden md:inline">{active_code}</span>
                        <svg class="w-4 h-4 transition-transform group-hover:rotate-180 hidden md:block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
                    </div>
                    <!-- Dropdown -->
                    <div class="absolute right-0 top-full mt-4 w-48 bg-secondary border border-border-card rounded-sm shadow-2xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-300 transform origin-top-right">
                        <ul class="py-2 flex flex-col">
                            {links}
                        </ul>
                    </div>
                </div>"""


def replace_switcher(content: str, lang: str, filename: str) -> str:
    """Replace the <!-- Global Language Switcher --> block in the HTML."""
    pattern = re.compile(
        r'<!-- Global Language Switcher -->.*?</ul>\s*</div>\s*</div>',
        re.DOTALL
    )
    new_switcher = build_switcher(lang, filename)
    result, count = pattern.subn(new_switcher, content)
    if count == 0:
        print(f"  WARNING: Language switcher block not found in {filename}")
    return result

# ── Translation ───────────────────────────────────────────────────────────────

def load_dict(lang: str) -> dict:
    """Load translations from dict_{lang}.json."""
    dict_path = os.path.join(BASE_DIR, f"dict_{lang}.json")
    if not os.path.exists(dict_path):
        print(f"  ERROR: {dict_path} not found — skipping translations for {lang.upper()}.")
        return {}
    with open(dict_path, "r", encoding="utf-8") as f:
        return json.load(f)


def apply_translations(content: str, lang_dict: dict) -> str:
    """
    Replace English strings with their translations.
    Keys are sorted longest-first to avoid short keys partially matching longer keys.
    Also handles multi-line HTML text by normalizing whitespace before matching.
    """
    sorted_keys = sorted(lang_dict.keys(), key=len, reverse=True)
    for eng_text in sorted_keys:
        translated = lang_dict[eng_text]
        if eng_text in content:
            # Direct match
            content = content.replace(eng_text, translated)
        else:
            # Try matching with normalized whitespace (handles multi-line HTML text nodes)
            # Build a pattern that matches any run of whitespace between words
            parts = eng_text.split()
            if len(parts) > 1:
                # Try to find in content by collapsing whitespace versions
                normalized_key = ' '.join(parts)
                # Search for runs of whitespace between the parts
                escaped_parts = [re.escape(p) for p in parts]
                pattern = r'\s+'.join(escaped_parts)
                new_content = re.sub(pattern, lambda m: translated, content, count=1)
                if new_content != content:
                    content = new_content
    return content

# ── Main Build ────────────────────────────────────────────────────────────────

def build_file(lang: str, filename: str) -> None:
    source_path = os.path.join(BASE_DIR, filename)
    dest_dir = os.path.join(BASE_DIR, "lang", lang)
    dest_path = os.path.join(dest_dir, filename)

    os.makedirs(dest_dir, exist_ok=True)

    with open(source_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Fix asset / nav paths for nested directory
    content = fix_paths(content, lang)

    # 2. Replace language switcher with correctly-built one for this lang+page
    content = replace_switcher(content, lang, filename)

    # 3. Apply all dictionary translations
    lang_dict = load_dict(lang)
    content = apply_translations(content, lang_dict)

    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"  Built: lang/{lang}/{filename}")


def main() -> None:
    print("NordicWeld v5 — Build Starting")
    print("=" * 40)
    for lang in LANGS:
        print(f"\n[{lang.upper()}]")
        for filename in HTML_FILES:
            build_file(lang, filename)
    print("\n" + "=" * 40)
    print(f"Build complete! {len(LANGS) * len(HTML_FILES)} files generated.")
    print("\nTo edit translations, open the appropriate dict file:")
    for lang in LANGS:
        print(f"  {lang.upper()}: dict_{lang}.json")


if __name__ == "__main__":
    main()
