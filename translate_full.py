import os
import re
from bs4 import BeautifulSoup
import time
from deep_translator import GoogleTranslator

base_dir = r"g:\My Drive\Thomas Andersson\Nordicweld\nordicweld_v5"
html_files = ["index.html", "clients.html", "welders.html"]
langs = ["no", "et", "pl", "ro", "ru"]

flags = {"en": "gb", "no": "no", "et": "ee", "pl": "pl", "ro": "ro", "ru": "ru"}
names = {"en": "English (EN)", "no": "Norsk (NO)", "et": "Eesti (ET)", "pl": "Polski (PL)", "ro": "Română (RO)", "ru": "Русский (RU)"}

def fix_switcher(content, lang, filename):
    switcher_pattern = re.compile(r'<!-- Global Language Switcher -->.*?</ul>\s*</div>\s*</div>', re.DOTALL)
    active_flag = flags[lang]
    active_code = lang.upper()

    def make_link(target_lang):
        is_active = (target_lang == lang)
        a_class = "flex items-center gap-3 px-4 py-2 hover:bg-primary transition-colors text-sm font-bold text-accent-orange" if is_active else "flex items-center gap-3 px-4 py-2 hover:bg-primary transition-colors text-sm text-secondary hover:text-primary"
        href = f"../../{filename}" if target_lang == "en" else (filename if target_lang == lang else f"../{target_lang}/{filename}")
        return f'<li><a href="{href}" class="{a_class}"><img src="https://flagcdn.com/w40/{flags[target_lang]}.png" class="w-5 h-3.5 object-cover rounded-sm"> {names[target_lang]}</a></li>'

    links_html = "\n                            ".join([make_link(l) for l in ["en", "no", "et", "pl", "ro", "ru"]])

    new_switcher = f'''<!-- Global Language Switcher -->
                <div class="relative group cursor-pointer border-r md:border-r-0 md:border-l border-theme pr-4 md:pr-0 md:pl-4">
                    <div class="flex items-center gap-2 text-primary hover:text-accent-orange transition-colors font-head font-bold uppercase text-sm tracking-wider">
                        <img src="https://flagcdn.com/w40/{active_flag}.png" alt="{names[lang]}" class="w-6 h-4 md:w-8 md:h-5.5 object-cover shadow-sm rounded-sm">
                        <span class="hidden md:inline">{active_code}</span>
                        <svg class="w-4 h-4 transition-transform group-hover:rotate-180 hidden md:block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
                    </div>
                    <!-- Dropdown -->
                    <div class="absolute right-0 top-full mt-4 w-48 bg-secondary border border-border-card rounded-sm shadow-2xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-300 transform origin-top-right">
                        <ul class="py-2 flex flex-col">
                            {links_html}
                        </ul>
                    </div>
                </div>'''
    return switcher_pattern.sub(new_switcher, content)

def structural_fixes(content, code):
    content = content.replace('lang="en"', f'lang="{code}"')
    content = content.replace('src="./hero.jpg"', 'src="../../hero.jpg"')
    content = content.replace('src="./shipyard_welding.png"', 'src="../../shipyard_welding.png"')
    content = content.replace('src="./logos/', 'src="../../logos/')
    content = content.replace('href="index.html"', 'href="../../index.html"')
    content = content.replace('href="../../index.html" class="flex items-center', 'href="index.html" class="flex items-center')
    content = content.replace('href="../../index.html" class="font-head', 'href="../../index.html" class="font-head')
    content = content.replace('href="clients.html"', 'href="clients.html"')
    content = content.replace('href="welders.html"', 'href="welders.html"')
    return content

# Special phrases that translation machines get wrong in industry context 
SPECIAL_TERMS = {
    "111 - MMA": {"no": "111 - MMA", "et": "111 - MMA", "pl": "111 - MMA", "ro": "111 - MMA", "ru": "111 - РДС"},
    "131 - MIG": {"no": "131 - MIG", "et": "131 - MIG", "pl": "131 - MIG", "ro": "131 - MIG", "ru": "131 - МИГ"},
    "135 - MAG solid wire": {"no": "135 - MAG massivtråd", "et": "135 - MAG täidistraat", "pl": "135 - MAG drut lity", "ro": "135 - MAG sârmă plină", "ru": "135 - МАГ сплошная"},
    "136 - MAG flux-cored wire": {"no": "136 - MAG rørtråd", "et": "136 - MAG täidistraat", "pl": "136 - MAG drut proszkowy", "ro": "136 - MAG sârmă flux", "ru": "136 - МАГ порошковая"},
    "141 - TIG": {"no": "141 - TIG", "et": "141 - TIG", "pl": "141 - TIG", "ro": "141 - TIG", "ru": "141 - ТИГ"},
    "WPS": {"no": "WPS", "et": "WPS", "pl": "WPS", "ro": "WPS", "ru": "WPS"},
    "NS-EN ISO 9606": {"no": "NS-EN ISO 9606", "et": "NS-EN ISO 9606", "pl": "NS-EN ISO 9606", "ro": "NS-EN ISO 9606", "ru": "NS-EN ISO 9606"}
}

def translate_html(filepath, target_lang):
    print(f"Translating {filepath} to {target_lang}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')
    translator = GoogleTranslator(source='en', target=target_lang)

    # Find all text nodes
    text_nodes = soup.find_all(string=True)
    
    translatable_nodes = []
    for node in text_nodes:
        # Ignore scripts, styles, and empty/whitespace nodes
        if node.parent.name in ['script', 'style', 'head', 'title', 'meta', 'link']:
            continue
        # Also ignore the NORDICWELD header to not break branding
        if "NORDIC" in node.parent.text or "WELD" in node.parent.text:
            if "NORDIC" in node or "WELD" in node:
                continue

        text = node.strip()
        # Translate anything with actual alphanumeric content
        if text and re.search(r'[a-zA-Z]', text):
            translatable_nodes.append(node)

    # Collect texts to translate
    texts_to_translate = [node.strip() for node in translatable_nodes]

    # Batch translation via deep-translator using ThreadPoolExecutor
    translations = []
    
    from concurrent.futures import ThreadPoolExecutor
    
    def fetch_translation(text):
        try:
            return translator.translate(text)
        except Exception as e:
            print(f"Error on '{text}': {e}")
            return text
            
    with ThreadPoolExecutor(max_workers=20) as executor:
        translations = list(executor.map(fetch_translation, texts_to_translate))

    # Apply special terms cleanup after translation on the results to fix algorithmic butchering
    for i in range(len(translations)):
        for k, v in SPECIAL_TERMS.items():
            if k in texts_to_translate[i]:
                 translations[i] = translations[i].replace(k, v[target_lang])

    # Replace texts in soup
    for i, node in enumerate(translatable_nodes):
        if i < len(translations):
            new_text = translations[i]
            if new_text:
                original_text = str(node)
                replaced = original_text.replace(node.strip(), new_text)
                node.replace_with(replaced)

    translated_html = str(soup)
    
    # Fix structure and switcher map
    translated_html = structural_fixes(translated_html, target_lang)
    filename = os.path.basename(filepath)
    translated_html = fix_switcher(translated_html, target_lang, filename)

    lang_dir = os.path.join(base_dir, "lang", target_lang)
    os.makedirs(lang_dir, exist_ok=True)
    out_path = os.path.join(lang_dir, filename)

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(translated_html)

def main():
    for filename in html_files:
        filepath = os.path.join(base_dir, filename)
        for lang in langs:
            translate_html(filepath, lang)

if __name__ == "__main__":
    main()
    print("Full Translation Complete!")
