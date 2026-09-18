import os
import re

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
    content = content.replace('href="../../index.html" class="flex items-center', 'href="index.html" class="flex items-center') # Revert switcher inside
    content = content.replace('href="clients.html"', 'href="clients.html"')
    content = content.replace('href="welders.html"', 'href="welders.html"')
    return content

translations = {
    # NAV
    "Home": {"no": "Hjem", "et": "Avaleht", "pl": "Strona Główna", "ro": "Acasă", "ru": "Главная"},
    "For\n                            Clients": {"no": "For\n                            Bedrifter", "et": "Ettevõtetele", "pl": "Dla\n                            Klientów", "ro": "Pentru\n                            Angajatori", "ru": "Для\n                            Кл."},
    "For\n                            Welders": {"no": "For\n                            Sveisere", "et": "Keevitajatele", "pl": "Dla\n                            Spawaczy", "ro": "Pentru\n                            Sudori", "ru": "Для\n                            Св."},
    "Light": {"no": "Lys", "et": "Hele", "pl": "Jasny", "ro": "Luminos", "ru": "Свет."},

    # Common form & buttons
    "Company\n                                    Name *": {"no": "Firmanavn *", "et": "Ettevõtte Nimi *", "pl": "Nazwa Firmy *", "ro": "Numele Companiei *", "ru": "Имя Компании *"},
    "Contact\n                                    Person *": {"no": "Kontaktperson *", "et": "Kontaktisik *", "pl": "Osoba Kontaktowa *", "ro": "Persoană de Contact *", "ru": "Контактное лицо *"},
    "Email\n                                    Address *": {"no": "E-post *", "et": "Meiliaadress *", "pl": "Adres Email *", "ro": "Adresa de Email *", "ru": "Электронная почта *"},
    "Phone\n                                    Number *": {"no": "Telefonnummer *", "et": "Telefoninumber *", "pl": "Numer Telefonu *", "ro": "Număr de Telefon *", "ru": "Номер телефона *"},
    "WELDING\n                                PROCESS": {"no": "SVEISEPROSESS", "et": "KEEVITUSPROTSESS", "pl": "PROCES SPAWANIA", "ro": "PROCES DE SUDURĂ", "ru": "ПРОЦЕСС СВАРКИ"},
    "MATERIAL": {"no": "MATERIALE", "et": "MATERJAL", "pl": "MATERIAŁ", "ro": "MATERIAL", "ru": "МАТЕРИАЛ"},
    "POSITION & PIPEDATA (IMPORTANT)": {"no": "STILLING OG RØR (VIKTIG)", "et": "POSITSIOON JA TORU (OLULINE)", "pl": "POZYCJA I RURY (WAŻNE)", "ro": "POZIȚIE ȘI CONDUCTE", "ru": "ПОЛОЖЕНИЕ И ТРУБЫ"},
    "POSITION &\n                                PIPE DATA": {"no": "STILLING OG RØR", "et": "POSITSIOON JA TORU", "pl": "POZYCJE I RURY", "ro": "POZIȚII ȘI ȚEVI", "ru": "ПОЛОЖЕНИЕ И ТРУБЫ"},
    "CERTIFICATION": {"no": "SERTIFISERING", "et": "SERTIFIKAADID", "pl": "CERTYFIKATY", "ro": "CERTIFICĂRI", "ru": "СЕРТИФИКАТЫ"},
    "Carbon\n                                    steel": {"no": "Karbonstål", "et": "Süsinikteras", "pl": "Stal węglowa", "ro": "Oțel carbon", "ru": "Углерод. сталь"},
    "Stainless\n                                    steel": {"no": "Rustfritt stål", "et": "Roostevaba teras", "pl": "Stal nierdzewna", "ro": "Oțel inoxidabil", "ru": "Нержав. сталь"},
    "Carbon steel": {"no": "Karbonstål", "et": "Süsinikteras", "pl": "Stal węglowa", "ro": "Oțel carbon", "ru": "Углеродистая сталь"},
    "Stainless steel": {"no": "Rustfritt stål", "et": "Roostevaba teras", "pl": "Stal nierdzewna", "ro": "Oțel inoxidabil", "ru": "Нержавеющая сталь"},
    "Metal powder": {"no": "Metallpulver", "et": "Metallipulber", "pl": "Proszek metalowy", "ro": "Sârmă cu pulbere", "ru": "Металлическая порошковая проволока"},

    # Clients
    "Precision personnel.<br>Zero compliance risk.": {"no": "Presisjonspersonell.<br>Null compliance risiko.", "et": "Täppispersonal.<br>Null risk.", "pl": "Precyzyjny personel.<br>Zero ryzyka.", "ro": "Personal precis.<br>Risc zero.", "ru": "Точный подбор кадров.<br>Нулевой риск."},
    "As a project manager, you know that welding requires absolute precision, and the wrong personnel on\n                    site can be a costly mistake. While general staffing agencies offer all types of labor, we have\n                    chosen to do exactly one thing—and do it perfectly.": {"no": "Som prosjektleder vet du at sveising krever presisjon. Vi velger å gjøre én ting – og gjøre det perfekt.", "et": "Keevitus nõuab täpsust ja me pakume ainult professionaale.", "pl": "Jako kierownik projektu wiesz, że spawanie wymaga precyzji.", "ro": "Înțelegem că sudura necesită precizie absolută.", "ru": "Как руководитель проекта, вы знаете, что сварка требует абсолютной точности."}
}

for lang in langs:
    lang_dir = os.path.join(base_dir, "lang", lang)
    os.makedirs(lang_dir, exist_ok=True)
    
    for filename in html_files:
        filepath = os.path.join(base_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        content = structural_fixes(content, lang)
        content = fix_switcher(content, lang, filename)
        
        for en_text, trans_dict in translations.items():
            if en_text in content:
                content = content.replace(en_text, trans_dict[lang])
                
        # Fix paths logic for index link in header (hacky but works since structurally stable)
        content = content.replace('href="../../index.html" class="font-head', 'href="../../index.html" class="font-head')

        out_path = os.path.join(lang_dir, filename)
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(content)

print("HTML compilation complete!")
