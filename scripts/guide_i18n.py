"""Localized reference text for the static destination guides and hospital lists.

Dates, limits, and the list of permitted purposes come from the visa snapshot.
Keep web copy separate from the official records and the MCP response.
"""

LANGS = ("zh", "en", "es", "ru", "ar")

# Chinese and English names already live in GUIDE_COUNTRIES.
_COUNTRY_NAMES = {
    "uae": ("Emiratos Árabes Unidos", "ОАЭ", "الإمارات العربية المتحدة"),
    "saudi-arabia": ("Arabia Saudí", "Саудовская Аравия", "المملكة العربية السعودية"),
    "russia": ("Rusia", "Россия", "روسيا"),
    "kazakhstan": ("Kazajistán", "Казахстан", "كازاخستان"),
    "france": ("Francia", "Франция", "فرنسا"),
    "spain": ("España", "Испания", "إسبانيا"),
    "thailand": ("Tailandia", "Таиланд", "تايلاند"),
    "singapore": ("Singapur", "Сингапур", "سنغافورة"),
    "malaysia": ("Malasia", "Малайзия", "ماليزيا"),
    "indonesia": ("Indonesia", "Индонезия", "إندونيسيا"),
    "vietnam": ("Vietnam", "Вьетнам", "فيتنام"),
    "qatar": ("Catar", "Катар", "قطر"),
    "uzbekistan": ("Uzbekistán", "Узбекистан", "أوزبكستان"),
    "belarus": ("Bielorrusia", "Беларусь", "بيلاروسيا"),
    "australia": ("Australia", "Австралия", "أستراليا"),
    "united-states": ("Estados Unidos", "США", "الولايات المتحدة"),
}

# Order of translations follows LANGS.
_CITIES = (
    ("上海", "Shanghai", "Shanghái", "Шанхай", "شنغهاي"),
    ("北京", "Beijing", "Pekín", "Пекин", "بكين"),
    ("南京", "Nanjing", "Nankín", "Нанкин", "نانجينغ"),
    ("合肥", "Hefei", "Hefei", "Хэфэй", "خفي"),
    ("哈尔滨", "Harbin", "Harbin", "Харбин", "هاربين"),
    ("天津", "Tianjin", "Tianjin", "Тяньцзинь", "تيانجين"),
    ("广州", "Guangzhou", "Cantón", "Гуанчжоу", "غوانغتشو"),
    ("成都", "Chengdu", "Chengdu", "Чэнду", "تشنغدو"),
    ("拉萨", "Lhasa", "Lhasa", "Лхаса", "لاسا"),
    ("杭州", "Hangzhou", "Hangzhou", "Ханчжоу", "هانغتشو"),
    ("武汉", "Wuhan", "Wuhan", "Ухань", "ووهان"),
    ("沈阳", "Shenyang", "Shenyang", "Шэньян", "شنيانغ"),
    ("济南", "Jinan", "Jinan", "Цзинань", "جينان"),
    ("深圳", "Shenzhen", "Shenzhen", "Шэньчжэнь", "شنتشن"),
    ("石家庄", "Shijiazhuang", "Shijiazhuang", "Шицзячжуан", "شيجياتشوانغ"),
    ("苏州", "Suzhou", "Suzhou", "Сучжоу", "سوتشو"),
    ("西安", "Xi’an", "Xi’an", "Сиань", "شيآن"),
    ("郑州", "Zhengzhou", "Zhengzhou", "Чжэнчжоу", "تشنغتشو"),
    ("重庆", "Chongqing", "Chongqing", "Чунцин", "تشونغتشينغ"),
    ("长春", "Changchun", "Changchun", "Чанчунь", "تشانغتشون"),
    ("长沙", "Changsha", "Changsha", "Чанша", "تشانغشا"),
    ("青岛", "Qingdao", "Qingdao", "Циндао", "تشينغداو"),
)

_SUMMARIES = {
    "uae": (
        "阿联酋公民赴华就医可在这里查看官方入境规定、八大专科参考医院和行前清单。",
        "A guide for Emirati citizens seeking care in China, covering official entry rules, hospitals in eight specialties and a pre-travel checklist.",
        "Guía para ciudadanos emiratíes que viajan a China por motivos médicos, con normas oficiales de entrada, hospitales de ocho especialidades y una lista de preparativos.",
        "Памятка гражданам ОАЭ о лечении в Китае. Здесь собраны официальные правила въезда, больницы по восьми профилям и список дел перед поездкой.",
        "دليل لمواطني الإمارات المسافرين إلى الصين للعلاج يشمل قواعد الدخول الرسمية والمستشفيات في ثمانية تخصصات وقائمة الاستعداد للسفر.",
    ),
    "saudi-arabia": (
        "沙特阿拉伯公民可查阅赴华就医入境规则、八大专科参考医院和 MCP 实时查询工具。",
        "Saudi citizens planning treatment in China can check entry rules, explore hospitals in eight specialties and use live MCP tools.",
        "Los ciudadanos saudíes pueden consultar las normas de entrada en China, los hospitales de ocho especialidades y las herramientas MCP en tiempo real.",
        "Граждане Саудовской Аравии могут проверить правила въезда в Китай, найти больницы по восьми профилям и воспользоваться инструментами MCP.",
        "دليل لمواطني المملكة العربية السعودية الراغبين في العلاج في الصين يضم قواعد الدخول والمستشفيات المرجعية في ثمانية تخصصات وأدوات MCP المباشرة.",
    ),
    "russia": (
        "俄罗斯公民赴华就医可在这里核实签证要求，查看八大专科参考医院并使用 MCP 实时工具。",
        "A medical travel guide for Russian citizens covering Chinese visa requirements, hospitals in eight specialties and live MCP tools.",
        "Guía para ciudadanos rusos que buscan atención médica en China, con requisitos de visado, hospitales de ocho especialidades y consultas en tiempo real mediante MCP.",
        "Руководство для граждан России, планирующих лечение в Китае. Проверьте визовые требования, изучите список клиник по восьми профилям и воспользуйтесь инструментами MCP.",
        "دليل للمواطنين الروس الراغبين في العلاج في الصين يغطي متطلبات التأشيرة والمستشفيات في ثمانية تخصصات وأدوات MCP المباشرة.",
    ),
    "kazakhstan": (
        "哈萨克斯坦公民赴华就医前，可核对免签政策的适用范围、参考医院和行前清单。",
        "Citizens of Kazakhstan can check the limits of visa-free entry for treatment in China, review hospitals and prepare for travel.",
        "Los ciudadanos de Kazajistán pueden consultar los límites de la exención de visado para tratamiento en China, los hospitales y la lista de preparativos.",
        "Памятка для граждан Казахстана о поездке на лечение в Китай. Уточните ограничения безвизового режима, ознакомьтесь с перечнем больниц и подготовьтесь к поездке.",
        "دليل لمواطني كازاخستان حول حدود الإعفاء من التأشيرة لأغراض العلاج في الصين والمستشفيات المرجعية وقائمة الاستعداد للسفر.",
    ),
    "france": (
        "法国公民计划赴华咨询或治疗时，可查看入境规则、八大专科参考医院和 MCP 核验工具。",
        "French citizens planning a consultation or treatment in China can review entry rules, hospitals in eight specialties and verification tools via MCP.",
        "Los ciudadanos franceses que planean una consulta o un tratamiento en China pueden revisar las normas de entrada, los hospitales de ocho especialidades y las verificaciones por MCP.",
        "Гражданам Франции перед консультацией или лечением в Китае доступны правила въезда, перечень клиник по восьми профилям и проверка сведений через MCP.",
        "يمكن للمواطنين الفرنسيين قبل الاستشارة أو العلاج في الصين مراجعة شروط الدخول والمستشفيات في ثمانية تخصصات والتحقق من المعلومات عبر MCP.",
    ),
    "spain": (
        "西班牙公民赴华就医指南，涵盖入境规定、八大专科参考医院和 MCP 实时工具。",
        "A guide for Spanish citizens travelling to China for care, with entry rules, hospital references in eight specialties and live MCP tools.",
        "Guía para ciudadanos españoles que viajan a China por motivos médicos, con normas de entrada, hospitales de referencia en ocho especialidades y herramientas MCP en tiempo real.",
        "Гражданам Испании, планирующим лечение в Китае, доступны правила въезда, перечень клиник по восьми профилям и инструменты MCP.",
        "دليل للمواطنين الإسبان المسافرين للعلاج في الصين يضم شروط الدخول والمستشفيات المرجعية في ثمانية تخصصات وأدوات MCP المباشرة.",
    ),
    "thailand": (
        "泰国公民和东南亚跨境医疗顾问可核对赴华就医的互免签证条件，查看八大专科参考医院并使用 MCP 实时工具。",
        "Thai citizens and Southeast Asian care coordinators can check the limits of mutual visa exemption for travel to China, review hospitals in eight specialties and use live MCP tools.",
        "Los ciudadanos tailandeses y los coordinadores médicos del sudeste asiático pueden verificar los límites de la exención mutua con China, consultar hospitales de ocho especialidades y usar MCP en tiempo real.",
        "Граждане Таиланда и координаторы из Юго-Восточной Азии могут уточнить ограничения взаимного безвизового режима с Китаем, изучить больницы по восьми профилям и проверить сведения через MCP.",
        "يمكن للمواطنين التايلانديين ومنسقي الرعاية في جنوب شرق آسيا مراجعة حدود الإعفاء المتبادل مع الصين والمستشفيات في ثمانية تخصصات واستخدام أدوات MCP المباشرة.",
    ),
    "singapore": (
        "新加坡公民和东盟医疗协调机构可查阅中新互免签证适用条件、八大专科参考医院和 MCP 实时核验工具。",
        "Singaporean citizens and ASEAN care coordinators can check the scope of the mutual visa exemption with China, hospitals in eight specialties and live MCP verification tools.",
        "Los ciudadanos de Singapur y los coordinadores de la ASEAN pueden revisar el alcance de la exención mutua con China, los hospitales de ocho especialidades y las verificaciones en tiempo real por MCP.",
        "Граждане Сингапура и координаторы из стран АСЕАН могут уточнить условия взаимного безвизового режима с Китаем, найти больницы по восьми профилям и проверить данные через MCP.",
        "يمكن لمواطني سنغافورة ومنسقي الرعاية في دول آسيان التحقق من نطاق الإعفاء المتبادل مع الصين ومراجعة المستشفيات في ثمانية تخصصات واستخدام أدوات MCP المباشرة.",
    ),
    "malaysia": (
        "马来西亚公民和中英文医疗顾问可核对中马互免政策，查看八大专科医院名单并比较书面报价。",
        "Malaysian citizens and coordinators working in Chinese or English can review mutual visa exemption rules, find hospitals in eight specialties and compare written quotes.",
        "Los ciudadanos de Malasia y los coordinadores que trabajan en chino o inglés pueden consultar la exención mutua de visado, buscar hospitales de ocho especialidades y comparar presupuestos escritos.",
        "Гражданам Малайзии и координаторам, работающим на китайском или английском, доступны условия взаимного безвизового режима, списки больниц по восьми профилям и сравнение письменных смет.",
        "يمكن للمواطنين الماليزيين والمنسقين الناطقين بالصينية أو الإنجليزية مراجعة قواعد الإعفاء المتبادل والبحث عن مستشفيات في ثمانية تخصصات ومقارنة عروض الأسعار المكتوبة.",
    ),
    "indonesia": (
        "印度尼西亚公民和医疗顾问可查看赴华签证途径、240 小时过境免签核查要点、八大专科参考医院和 MCP 实时工具。",
        "Indonesian citizens and care coordinators can explore visa options for China, check 240-hour transit eligibility and find hospitals in eight specialties using live MCP tools.",
        "Los ciudadanos indonesios y sus coordinadores pueden consultar las opciones de visado para China, comprobar los requisitos del tránsito de 240 horas y explorar hospitales de ocho especialidades con MCP.",
        "Гражданам Индонезии и координаторам поездок доступны варианты виз, проверка условий 240-часового транзита, списки больниц по восьми профилям и инструменты MCP.",
        "يمكن للمواطنين الإندونيسيين ومنسقي الرعاية مراجعة خيارات التأشيرة وشروط العبور لمدة 240 ساعة والمستشفيات في ثمانية تخصصات واستخدام أدوات MCP المباشرة.",
    ),
    "vietnam": (
        "越南患者和跨境医疗顾问可在这里准备赴华就医签证材料、查看八大专科参考医院并核对费用清单和支付方式。",
        "Patients from Vietnam and care coordinators can prepare visa documents for treatment in China, review hospitals in eight specialties and check costs and payment arrangements.",
        "Los pacientes de Vietnam y sus coordinadores pueden preparar el visado para recibir atención médica en China, consultar hospitales de ocho especialidades y revisar costes y métodos de pago.",
        "Пациенты из Вьетнама и их координаторы могут подготовить визовые документы для лечения в Китае, выбрать из перечня больниц по восьми профилям и проверить расходы и способы оплаты.",
        "يمكن للمرضى من فيتنام ومنسقي الرعاية إعداد مستندات التأشيرة للعلاج في الصين ومراجعة المستشفيات في ثمانية تخصصات والتكاليف وطرق الدفع.",
    ),
    "qatar": (
        "卡塔尔公民赴华就医指南，涵盖互免签证协定、八大专科参考医院和 MCP 实时核验工具。",
        "A guide for Qatari citizens seeking treatment in China, covering the mutual visa exemption agreement, hospitals in eight specialties and live MCP tools.",
        "Guía para ciudadanos de Catar que buscan tratamiento en China, con información sobre la exención mutua de visado, hospitales de ocho especialidades y herramientas MCP en tiempo real.",
        "Памятка для граждан Катара о лечении в Китае. Проверьте соглашение о взаимном безвизовом режиме, списки больниц по восьми профилям и инструменты MCP.",
        "دليل لمواطني قطر المسافرين للعلاج في الصين يشمل اتفاقية الإعفاء المتبادل من التأشيرة والمستشفيات في ثمانية تخصصات وأدوات MCP المباشرة.",
    ),
    "uzbekistan": (
        "乌兹别克斯坦公民赴华就医可核实免签入境条件，查阅八大专科参考医院并通过 MCP 查找资质核验渠道。",
        "Citizens of Uzbekistan can check visa-free entry conditions for China, review hospitals in eight specialties and find official credential checks via MCP.",
        "Los ciudadanos de Uzbekistán pueden consultar las condiciones de entrada sin visado en China, explorar hospitales de ocho especialidades y localizar canales oficiales de verificación mediante MCP.",
        "Граждане Узбекистана могут проверить условия безвизового въезда в Китай, изучить клиники по восьми профилям и найти официальные каналы проверки документов через MCP.",
        "يمكن لمواطني أوزبكستان مراجعة شروط دخول الصين دون تأشيرة والمستشفيات في ثمانية تخصصات والوصول إلى قنوات التحقق الرسمية من الوثائق عبر MCP.",
    ),
    "belarus": (
        "白俄罗斯公民可在赴华就医前核对互免签证协定的限制并查看参考医院。",
        "Belarusian citizens can review the mutual visa exemption, its limits for medical travel to China and the list of hospitals.",
        "Los ciudadanos de Bielorrusia pueden revisar el acuerdo de exención mutua de visado, sus límites para viajes médicos a China y los hospitales de referencia.",
        "Гражданам Беларуси перед поездкой на лечение в Китай стоит уточнить ограничения взаимного безвизового режима и ознакомиться с перечнем больниц.",
        "يمكن لمواطني بيلاروسيا مراجعة اتفاقية الإعفاء المتبادل من التأشيرة وحدود تطبيقها على السفر للعلاج في الصين وقائمة المستشفيات المرجعية.",
    ),
    "australia": (
        "澳大利亚公民计划赴华就医或体检时，可核对单方面免签期限和就医目的限制，查看八大专科参考医院。",
        "Australians planning care or a check-up in China can check the duration and medical-purpose limits of unilateral visa-free entry and explore hospitals in eight specialties.",
        "Quienes viajen desde Australia para una consulta o revisión médica pueden verificar la duración de la exención unilateral, sus límites para fines médicos y los hospitales de ocho especialidades en China.",
        "Граждане Австралии, планирующие лечение или обследование в Китае, могут уточнить срок и ограничения одностороннего безвизового режима и найти больницы по восьми профилям.",
        "يمكن للمواطنين الأستراليين الراغبين في العلاج أو الفحص في الصين التحقق من مدة الإعفاء الأحادي وحدود تطبيقه على العلاج ومراجعة المستشفيات في ثمانية تخصصات.",
    ),
    "united-states": (
        "美国公民和跨境医疗协调员可核实赴华签证途径，查看八大专科参考医院并使用 MCP 实时查询工具。",
        "US citizens and cross-border care coordinators can check visa options for China, review hospital directories in eight specialties and use live MCP tools.",
        "Los ciudadanos estadounidenses y los coordinadores de atención internacional pueden consultar las opciones de visado para China, los directorios de ocho especialidades y las herramientas MCP en tiempo real.",
        "Граждане США и координаторы лечения за рубежом могут уточнить визовые условия для поездки в Китай, изучить справочники по восьми профилям и проверить данные через MCP.",
        "يمكن للمواطنين الأمريكيين ومنسقي الرعاية الدولية التحقق من خيارات التأشيرة للصين ومراجعة أدلة المستشفيات في ثمانية تخصصات واستخدام أدوات MCP المباشرة.",
    ),
}

_SOURCES = {
    "mfa-mutual-list": (
        "中国领事服务网 · 互免签证协定一览表",
        "China Consular Service · List of mutual visa exemption agreements",
        "Servicio Consular de China · Lista de acuerdos de exención mutua de visado",
        "Консульская служба КНР · Список соглашений о взаимном безвизовом режиме",
        "الخدمات القنصلية الصينية · قائمة اتفاقيات الإعفاء المتبادل من التأشيرة",
    ),
    "mfa-2026-12-01": (
        "中国外交部 · 对 49 国单方面免签政策延长至 2028 年 12 月 31 日",
        "Chinese Ministry of Foreign Affairs · Unilateral visa exemption for 49 countries extended to 31 December 2028",
        "Ministerio de Asuntos Exteriores de China · Prórroga de la exención unilateral para 49 países hasta el 31 de diciembre de 2028",
        "МИД КНР · Продление одностороннего безвизового режима для 49 стран до 31 декабря 2028 года",
        "وزارة الخارجية الصينية · تمديد الإعفاء الأحادي من التأشيرة لمواطني 49 دولة حتى 31 ديسمبر 2028",
    ),
    "nia-2026-4": (
        "国家移民管理局 2026 年第 4 号公告 · 240 小时过境免签与海南 30 天免签入境",
        "National Immigration Administration · Announcement 4 of 2026 on 240-hour visa-free transit and 30-day visa-free entry to Hainan",
        "Administración Nacional de Inmigración · Anuncio 4 de 2026 sobre el tránsito de 240 horas y la entrada en Hainan por 30 días sin visado",
        "Государственное управление по делам миграции КНР · Объявление № 4 за 2026 год о безвизовом транзите на 240 часов и въезде на Хайнань на 30 дней",
        "الإدارة الوطنية للهجرة · الإعلان رقم 4 لعام 2026 بشأن العبور دون تأشيرة لمدة 240 ساعة ودخول هاينان دون تأشيرة لمدة 30 يومًا",
    ),
}

_TIPS = (
    "向中国使领馆确认是否需签证和医院邀请函。备齐 DICOM 影像、病理报告和用药通用名清单，准备中英文摘要。向医院核实支付方式、保险直付和明细票据。可通过 MCP 复核政策、报价漏项和官方资质核验渠道。",
    "Ask the Chinese consulate whether you need a visa and a hospital invitation. Prepare DICOM images, pathology reports and a medication list using generic names, with a summary in English or Chinese. Ask the hospital about payment options, direct insurance billing and itemised receipts. Use MCP to review entry rules, quote omissions and official credential checks.",
    "Confirme con el consulado chino si necesita visado e invitación del hospital. Prepare imágenes DICOM, informes de anatomía patológica y una lista de medicamentos por nombre genérico, con un resumen en inglés o chino. Consulte al hospital sobre pagos, facturación directa al seguro y recibos detallados. Con MCP puede revisar las normas de entrada, las omisiones del presupuesto y las vías oficiales de acreditación.",
    "Уточните в консульстве КНР, нужны ли виза и приглашение больницы. Подготовьте снимки DICOM, гистологические заключения и список препаратов по действующим веществам с резюме на английском или китайском. Уточните в больнице способы оплаты, прямой расчёт со страховщиком и выдачу подробных счетов. Через MCP проверьте правила въезда, пропуски в смете и официальные каналы проверки лицензий.",
    "اسأل القنصلية الصينية عن الحاجة إلى تأشيرة وخطاب دعوة من المستشفى. جهّز صور DICOM وتقارير الأنسجة وقائمة الأدوية بأسمائها العلمية مع ملخص بالإنجليزية أو الصينية. تحقّق من طرق الدفع والفوترة المباشرة لشركة التأمين والإيصالات المفصّلة لدى المستشفى. راجع قواعد الدخول والبنود الناقصة في عرض الأسعار وقنوات التحقق الرسمية من التراخيص عبر MCP.",
)

_TRANSIT = (
    "资料覆盖 {countries_count} 个国家、{ports_count} 个口岸。符合条件的普通护照持有人还需持有已确定日期和座位、前往第三国或地区的联程客票，并在指定区域内停留。请向国家移民管理局核实最新名单。",
    "The dataset covers {countries_count} countries and {ports_count} entry points. Eligible ordinary passport holders need an onward ticket to a third country or region with a confirmed date and seat. Stay within designated areas and check the latest eligibility list with the National Immigration Administration.",
    "Los datos abarcan {countries_count} países y {ports_count} puntos de entrada. Se exige pasaporte ordinario de un país elegible y billete a un tercer país o región con fecha y asiento confirmados. Respete las zonas autorizadas y consulte la lista vigente de la Administración Nacional de Inmigración.",
    "В наборе данных указаны {countries_count} стран и {ports_count} пунктов пропуска. Нужны обычный паспорт страны из списка и билет в третью страну или регион с подтверждёнными датой и местом. Соблюдайте территориальные ограничения и проверьте актуальный список в миграционной службе КНР.",
    "تشمل البيانات {countries_count} دولة و{ports_count} منفذًا. يلزم جواز سفر عادي من دولة مؤهلة وتذكرة متابعة إلى دولة أو منطقة ثالثة بتاريخ ومقعد مؤكّدين. التزم بالمناطق المحددة وتحقّق من القائمة السارية لدى الإدارة الوطنية للهجرة.",
)

_MUTUAL = (
    "协定自 {in_force_since} 生效。{note}",
    "The agreement took effect on {in_force_since}. {note}",
    "El acuerdo entró en vigor el {in_force_since}. {note}",
    "Соглашение действует с {in_force_since}. {note}",
    "دخلت الاتفاقية حيز التنفيذ في {in_force_since}. {note}",
)

# Bind translations to the exact source note so a revised rule cannot silently
# retain the old duration or lose a change from “less than” to “up to”.
_MUTUAL_NOTES = {
    "Official note: holders may stay less than 30 days per entry; longer stays require residence formalities.": (
        "官方说明为每次停留少于 30 天，停留更长需办理居留手续。",
        "The official note specifies a stay of less than 30 days per entry. Longer stays require residence formalities.",
        "La nota oficial indica una estancia inferior a 30 días por entrada. Las estancias más largas requieren trámites de residencia.",
        "Согласно официальному пояснению, при каждом въезде разрешено пребывание менее 30 дней. Для более длительного пребывания нужно оформить проживание.",
        "وفقًا للملاحظة الرسمية، يجب أن تقل مدة الإقامة عن 30 يومًا في كل دخول. وتتطلب الإقامة الأطول استكمال إجراءات الإقامة.",
    ),
}

_UNILATERAL = (
    "政策有效期至 {valid_until}，最多停留 {max_days} 天。公布的入境事由包括{activities}。",
    "Valid until {valid_until} for stays of up to {max_days} days. Published purposes include {activities}.",
    "Vigente hasta el {valid_until} para estancias de hasta {max_days} días. Los motivos previstos incluyen {activities}.",
    "Действует до {valid_until}. Срок пребывания — до {max_days} дней. В перечне целей поездки указаны {activities}.",
    "يسري الإعفاء حتى {valid_until} لإقامة تصل إلى {max_days} يومًا. وتشمل الأغراض المعلنة {activities}.",
)

_PURPOSES = {
    "business": ("经商", "business", "negocios", "деловые поездки", "الأعمال"),
    "tourism": ("旅游", "tourism", "turismo", "туризм", "السياحة"),
    "family/friend visits": ("探亲访友", "visits to family or friends", "visitas a familiares o amigos", "посещение родственников или друзей", "زيارة الأقارب والأصدقاء"),
    "exchanges": ("交流访问", "exchanges", "intercambios", "поездки по обмену", "التبادل"),
    "transit": ("过境", "transit", "tránsito", "транзит", "العبور"),
}


def guide_labels(visa, countries):
    """Create one flat translation dictionary per language, for the current guides."""
    mutual = {r["country"]: r for r in visa["mutual_exemption_ordinary"]}
    unilateral = {r["country"]: r for r in visa["unilateral_visa_free"]}
    transit = visa["transit_240h"]
    labels = {}
    for i, lang in enumerate(LANGS):
        entries = {
            "guide_tips": _TIPS[i],
            "route_t240_desc": _TRANSIT[i].format(**transit),
            **{"city_" + city[0]: city[i] for city in _CITIES},
        }
        sources = {transit["source"]}
        for guide in countries:
            slug, name = guide["slug"], guide["country"]
            entries["country_" + slug] = (guide["zh"], name, *_COUNTRY_NAMES[slug])[i]
            entries["summary_" + slug] = _SUMMARIES[slug][i]
            if name in mutual:
                route = mutual[name]
                note = _MUTUAL_NOTES[route["max_days_note"]][i]
                entries["route_" + slug] = _MUTUAL[i].format(note=note, **route)
                sources.add(route["source"])
            elif name in unilateral:
                route = unilateral[name]
                separator = {"zh": "、", "ar": "، "}.get(lang, ", ")
                activities = separator.join(_PURPOSES[p][i] for p in route["purposes"])
                entries["route_" + slug] = _UNILATERAL[i].format(activities=activities, **route)
                sources.add(route["source"])
        for sid in sorted(sources):
            entries["source_" + sid] = _SOURCES[sid][i]
        labels[lang] = entries
    return labels
