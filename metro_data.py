"""
metro_data.py
-------------
Cairo Metro data: lines, stations (approximate lat/lon), ticket rules and
a list of areas (used for the "nearest station" feature).

Coordinates are APPROXIMATE (good enough for a map and for "nearest station").
"""

# ----------------------------------------------------------------------------
# Settings (change them here and everything updates)
# ----------------------------------------------------------------------------
MIN_PER_STATION = 2      # minutes between two consecutive stations
TRANSFER_MIN = 5         # minutes to walk / wait when changing lines
WALK_SPEED_KMH = 5       # used to estimate walking time to the nearest station

# Ticket price depends on the number of stations travelled (fares since 27/3/2026)
# (max_stations, price_in_EGP)
TICKET_TIERS = [(9, 10), (16, 12), (23, 15), (39, 20)]

LINE_COLORS = {"Line 1": "#1f5fbf", "Line 2": "#d62828", "Line 3": "#2a9d3f"}
LINE_NAMES = {
    "Line 1": "Line 1 (Helwan - New El-Marg)",
    "Line 2": "Line 2 (Shubra El-Kheima - El-Mounib)",
    "Line 3": "Line 3 (Adly Mansour - Kit Kat / Rod El Farag Corridor / Cairo Univ.)",
}

# ----------------------------------------------------------------------------
# Stations: name -> (latitude, longitude)
# ----------------------------------------------------------------------------
STATIONS = {
    # ---- Line 1 ----
    "Helwan": (29.8489, 31.3340), "Ain Helwan": (29.8625, 31.3260),
    "Helwan University": (29.8678, 31.3200), "Wadi Hof": (29.8780, 31.3180),
    "Hadayek Helwan": (29.8880, 31.3130), "El-Maasara": (29.8977, 31.2990),
    "Tora El-Asmant": (29.9060, 31.2870), "Kozzika": (29.9150, 31.2780),
    "Tora El-Balad": (29.9260, 31.2690), "Sakanat El-Maadi": (29.9390, 31.2620),
    "Maadi": (29.9600, 31.2580), "Hadayek El-Maadi": (29.9700, 31.2500),
    "Dar El-Salam": (29.9820, 31.2420), "El-Zahraa": (29.9940, 31.2320),
    "Mar Girgis": (30.0060, 31.2300), "El-Malek El-Saleh": (30.0170, 31.2310),
    "Al-Sayeda Zeinab": (30.0290, 31.2350), "Saad Zaghloul": (30.0370, 31.2380),
    "Sadat": (30.0440, 31.2340), "Nasser": (30.0530, 31.2390),
    "Orabi": (30.0560, 31.2420), "Al-Shohadaa": (30.0610, 31.2460),
    "Ghamra": (30.0690, 31.2640), "El-Demerdash": (30.0770, 31.2780),
    "Manshiet El-Sadr": (30.0820, 31.2850), "Kobri El-Qobba": (30.0870, 31.2910),
    "Hammamat El-Qobba": (30.0900, 31.2970), "Saray El-Qobba": (30.0970, 31.3040),
    "Hadayeq El-Zaitoun": (30.1050, 31.3100), "Helmeyet El-Zaitoun": (30.1130, 31.3140),
    "El-Matareyya": (30.1210, 31.3140), "Ain Shams": (30.1310, 31.3190),
    "Ezbet El-Nakhl": (30.1390, 31.3240), "El-Marg": (30.1520, 31.3350),
    "New El-Marg": (30.1640, 31.3390),
    # ---- Line 2 ----
    "Shubra El-Kheima": (30.1220, 31.2450), "Kolleyyet El-Zeraa": (30.1130, 31.2480),
    "Mezallat": (30.1040, 31.2460), "Khalafawy": (30.0970, 31.2470),
    "St. Teresa": (30.0880, 31.2450), "Rod El-Farag": (30.0800, 31.2450),
    "Massara": (30.0700, 31.2450), "Attaba": (30.0530, 31.2470),
    "Mohamed Naguib": (30.0455, 31.2430), "Opera": (30.0420, 31.2250),
    "Dokki": (30.0380, 31.2120), "El Bohoth": (30.0360, 31.2050),
    "Cairo University": (30.0260, 31.2010), "Faisal": (30.0170, 31.2040),
    "Giza": (30.0100, 31.2070), "Omm El-Misryeen": (30.0060, 31.2080),
    "Sakiat Mekki": (30.0010, 31.2090), "El-Mounib": (29.9810, 31.2120),
    # ---- Line 3 ----
    "Adly Mansour": (30.1470, 31.4220), "El Haykestep": (30.1410, 31.4040),
    "Omar Ibn El-Khattab": (30.1340, 31.3950), "Qobaa": (30.1280, 31.3860),
    "Hesham Barakat": (30.1210, 31.3770), "El-Nozha": (30.1130, 31.3680),
    "Nadi El-Shams": (30.1090, 31.3570), "Alf Maskan": (30.1050, 31.3450),
    "Heliopolis Square": (30.0920, 31.3350), "Haroun": (30.0870, 31.3280),
    "Al-Ahram": (30.0830, 31.3220), "Koleyet El-Banat": (30.0780, 31.3180),
    "Stadium": (30.0720, 31.3130), "Fair Zone": (30.0730, 31.3000),
    "Abbassia": (30.0720, 31.2830), "Abdou Pasha": (30.0640, 31.2750),
    "El Geish": (30.0650, 31.2650), "Bab El Shaaria": (30.0560, 31.2560),
    "Maspero": (30.0550, 31.2310), "Safaa Hegazy": (30.0620, 31.2270),
    "Kit Kat": (30.0660, 31.2160),
    # Line 3 - west branch A (towards Rod El Farag Corridor)
    "Sudan": (30.0720, 31.2090), "Imbaba": (30.0770, 31.2060),
    "El-Bohy": (30.0800, 31.1990), "El-Qawmia": (30.0850, 31.1930),
    "Ring Road": (30.0910, 31.1890), "Rod El Farag Corridor": (30.1080, 31.1800),
    # Line 3 - west branch B (towards Cairo University)
    "Tawfikia": (30.0620, 31.2130), "Wadi El Nil": (30.0580, 31.2040),
    "Gamaet El Dowal": (30.0520, 31.1990), "Bulaq El Dakrour": (30.0390, 31.1920),
}

# ----------------------------------------------------------------------------
# Lines: ordered list of stations. (Line 3 is a "Y" shape, so it has 2 parts.)
# Each element in LINES[line] is a list of stations that are consecutive.
# ----------------------------------------------------------------------------
LINES = {
    "Line 1": [[
        "Helwan", "Ain Helwan", "Helwan University", "Wadi Hof", "Hadayek Helwan",
        "El-Maasara", "Tora El-Asmant", "Kozzika", "Tora El-Balad", "Sakanat El-Maadi",
        "Maadi", "Hadayek El-Maadi", "Dar El-Salam", "El-Zahraa", "Mar Girgis",
        "El-Malek El-Saleh", "Al-Sayeda Zeinab", "Saad Zaghloul", "Sadat", "Nasser",
        "Orabi", "Al-Shohadaa", "Ghamra", "El-Demerdash", "Manshiet El-Sadr",
        "Kobri El-Qobba", "Hammamat El-Qobba", "Saray El-Qobba", "Hadayeq El-Zaitoun",
        "Helmeyet El-Zaitoun", "El-Matareyya", "Ain Shams", "Ezbet El-Nakhl",
        "El-Marg", "New El-Marg"]],
    "Line 2": [[
        "Shubra El-Kheima", "Kolleyyet El-Zeraa", "Mezallat", "Khalafawy", "St. Teresa",
        "Rod El-Farag", "Massara", "Al-Shohadaa", "Attaba", "Mohamed Naguib", "Sadat",
        "Opera", "Dokki", "El Bohoth", "Cairo University", "Faisal", "Giza",
        "Omm El-Misryeen", "Sakiat Mekki", "El-Mounib"]],
    "Line 3": [
        ["Adly Mansour", "El Haykestep", "Omar Ibn El-Khattab", "Qobaa", "Hesham Barakat",
         "El-Nozha", "Nadi El-Shams", "Alf Maskan", "Heliopolis Square", "Haroun",
         "Al-Ahram", "Koleyet El-Banat", "Stadium", "Fair Zone", "Abbassia",
         "Abdou Pasha", "El Geish", "Bab El Shaaria", "Attaba", "Nasser", "Maspero",
         "Safaa Hegazy", "Kit Kat"],
        ["Kit Kat", "Sudan", "Imbaba", "El-Bohy", "El-Qawmia", "Ring Road",
         "Rod El Farag Corridor"],
        ["Kit Kat", "Tawfikia", "Wadi El Nil", "Gamaet El Dowal", "Bulaq El Dakrour",
         "Cairo University"],
    ],
}

# ----------------------------------------------------------------------------
# Areas (for "I live in ... and I want to go to ...")  name -> (lat, lon)
# ----------------------------------------------------------------------------
AREAS = {
    "Nasr City (Abbas El-Akkad)": (30.0600, 31.3300),
    "Nasr City (Zahraa / 10th district)": (30.0450, 31.3700),
    "Heliopolis (Korba)": (30.0870, 31.3250),
    "Heliopolis (Merghany)": (30.0900, 31.3300),
    "Maadi (Degla)": (29.9600, 31.2560),
    "Maadi (Zahraa El-Maadi)": (29.9820, 31.2780),
    "Helwan": (29.8420, 31.3340),
    "15 Mayo City": (29.8620, 31.3720),
    "Downtown (Tahrir)": (30.0444, 31.2357),
    "Garden City": (30.0360, 31.2300),
    "Zamalek": (30.0610, 31.2190),
    "Mohandessin": (30.0560, 31.2000),
    "Agouza": (30.0580, 31.2100),
    "Dokki": (30.0380, 31.2110),
    "Giza (Square)": (30.0130, 31.2090),
    "Faisal": (30.0100, 31.1900),
    "Haram (Pyramids)": (29.9870, 31.1480),
    "6th of October City": (29.9300, 30.9200),
    "Imbaba": (30.0790, 31.2030),
    "Boulaq": (30.0600, 31.2300),
    "Shubra": (30.0900, 31.2400),
    "Shubra El-Kheima": (30.1230, 31.2430),
    "Rod El-Farag": (30.0830, 31.2500),
    "Abbassia": (30.0730, 31.2850),
    "Ain Shams": (30.1300, 31.3200),
    "El-Matareyya": (30.1210, 31.3150),
    "El-Marg": (30.1500, 31.3380),
    "El-Nozha": (30.1150, 31.3600),
    "Sayeda Zeinab": (30.0290, 31.2350),
    "Manial": (30.0230, 31.2260),
    "Old Cairo (Mar Girgis)": (30.0050, 31.2300),
    "Moqattam": (30.0130, 31.3000),
    "Al-Azhar / Hussein": (30.0460, 31.2620),
    "Ramses / Al-Shohadaa": (30.0620, 31.2470),
    "Cairo University / Giza": (30.0260, 31.2000),
    "New Cairo (5th Settlement)": (30.0250, 31.4700),
    "Shorouk City": (30.1200, 31.6100),
    "Obour City": (30.2300, 31.4800),
}


# ----------------------------------------------------------------------------
# Getting to / from the station (transport estimates)
# ----------------------------------------------------------------------------
ROAD_FACTOR = 1.3        # real road distance ~ straight-line distance x 1.3
CAR_SPEED_KMH = 20       # average car / microbus speed in Cairo traffic
TAXI_FLAG = 15           # white taxi (Cairo, since March 2026): EGP to open the meter (includes 1st km)
TAXI_PER_KM = 4          # white taxi: EGP per extra km

# ----------------------------------------------------------------------------
# Arabic names
# ----------------------------------------------------------------------------
STATIONS_AR = {
    "Helwan": "حلوان", "Ain Helwan": "عين حلوان", "Helwan University": "جامعة حلوان",
    "Wadi Hof": "وادي حوف", "Hadayek Helwan": "حدائق حلوان", "El-Maasara": "المعصرة",
    "Tora El-Asmant": "طرة الأسمنت", "Kozzika": "كوتسيكا", "Tora El-Balad": "طرة البلد",
    "Sakanat El-Maadi": "ثكنات المعادي", "Maadi": "المعادي", "Hadayek El-Maadi": "حدائق المعادي",
    "Dar El-Salam": "دار السلام", "El-Zahraa": "الزهراء", "Mar Girgis": "مار جرجس",
    "El-Malek El-Saleh": "الملك الصالح", "Al-Sayeda Zeinab": "السيدة زينب",
    "Saad Zaghloul": "سعد زغلول", "Sadat": "السادات", "Nasser": "ناصر", "Orabi": "عرابي",
    "Al-Shohadaa": "الشهداء", "Ghamra": "غمرة", "El-Demerdash": "الدمرداش",
    "Manshiet El-Sadr": "منشية الصدر", "Kobri El-Qobba": "كوبري القبة",
    "Hammamat El-Qobba": "حمامات القبة", "Saray El-Qobba": "سراي القبة",
    "Hadayeq El-Zaitoun": "حدائق الزيتون", "Helmeyet El-Zaitoun": "حلمية الزيتون",
    "El-Matareyya": "المطرية", "Ain Shams": "عين شمس", "Ezbet El-Nakhl": "عزبة النخل",
    "El-Marg": "المرج", "New El-Marg": "المرج الجديدة",
    "Shubra El-Kheima": "شبرا الخيمة", "Kolleyyet El-Zeraa": "كلية الزراعة",
    "Mezallat": "المظلات", "Khalafawy": "الخلفاوي", "St. Teresa": "سانت تريزا",
    "Rod El-Farag": "روض الفرج", "Massara": "مسرة", "Attaba": "العتبة",
    "Mohamed Naguib": "محمد نجيب", "Opera": "الأوبرا", "Dokki": "الدقي", "El Bohoth": "البحوث",
    "Cairo University": "جامعة القاهرة", "Faisal": "فيصل", "Giza": "الجيزة",
    "Omm El-Misryeen": "أم المصريين", "Sakiat Mekki": "ساقية مكي", "El-Mounib": "المنيب",
    "Adly Mansour": "عدلي منصور", "El Haykestep": "الهايكستب",
    "Omar Ibn El-Khattab": "عمر بن الخطاب", "Qobaa": "قباء", "Hesham Barakat": "هشام بركات",
    "El-Nozha": "النزهة", "Nadi El-Shams": "نادي الشمس", "Alf Maskan": "ألف مسكن",
    "Heliopolis Square": "ميدان هليوبوليس", "Haroun": "هارون", "Al-Ahram": "الأهرام",
    "Koleyet El-Banat": "كلية البنات", "Stadium": "الاستاد", "Fair Zone": "أرض المعارض",
    "Abbassia": "العباسية", "Abdou Pasha": "عبده باشا", "El Geish": "الجيش",
    "Bab El Shaaria": "باب الشعرية", "Maspero": "ماسبيرو", "Safaa Hegazy": "صفاء حجازي",
    "Kit Kat": "الكيت كات", "Sudan": "السودان", "Imbaba": "إمبابة", "El-Bohy": "البوهي",
    "El-Qawmia": "القومية العربية", "Ring Road": "الطريق الدائري",
    "Rod El Farag Corridor": "محور روض الفرج", "Tawfikia": "التوفيقية",
    "Wadi El Nil": "وادي النيل", "Gamaet El Dowal": "جامعة الدول العربية",
    "Bulaq El Dakrour": "بولاق الدكرور",
}

AREAS_AR = {
    "Nasr City (Abbas El-Akkad)": "مدينة نصر (عباس العقاد)",
    "Nasr City (Zahraa / 10th district)": "مدينة نصر (الحي العاشر)",
    "Heliopolis (Korba)": "مصر الجديدة (الكوربة)", "Heliopolis (Merghany)": "مصر الجديدة (ميرغني)",
    "Maadi (Degla)": "المعادي (دجلة)", "Maadi (Zahraa El-Maadi)": "المعادي (زهراء المعادي)",
    "Helwan": "حلوان", "15 Mayo City": "مدينة 15 مايو", "Downtown (Tahrir)": "وسط البلد (التحرير)",
    "Garden City": "جاردن سيتي", "Zamalek": "الزمالك", "Mohandessin": "المهندسين",
    "Agouza": "العجوزة", "Dokki": "الدقي", "Giza (Square)": "الجيزة (الميدان)",
    "Faisal": "فيصل", "Haram (Pyramids)": "الهرم (الأهرامات)",
    "6th of October City": "مدينة 6 أكتوبر", "Imbaba": "إمبابة", "Boulaq": "بولاق",
    "Shubra": "شبرا", "Shubra El-Kheima": "شبرا الخيمة", "Rod El-Farag": "روض الفرج",
    "Abbassia": "العباسية", "Ain Shams": "عين شمس", "El-Matareyya": "المطرية",
    "El-Marg": "المرج", "El-Nozha": "النزهة", "Sayeda Zeinab": "السيدة زينب",
    "Manial": "المنيل", "Old Cairo (Mar Girgis)": "مصر القديمة (مار جرجس)",
    "Moqattam": "المقطم", "Al-Azhar / Hussein": "الأزهر / الحسين",
    "Ramses / Al-Shohadaa": "رمسيس / الشهداء", "Cairo University / Giza": "جامعة القاهرة / الجيزة",
    "New Cairo (5th Settlement)": "القاهرة الجديدة (التجمع الخامس)",
    "Shorouk City": "مدينة الشروق", "Obour City": "مدينة العبور",
}
