"""Localized labels for the interactive MCP demo. Raw responses remain unchanged."""

# key | Chinese | English | Spanish | Russian | Arabic
_LABELS = """
country|护照签发国（英文名称）|Passport country (English name)|País del pasaporte (en inglés)|Страна паспорта (по-английски)|دولة إصدار الجواز بالإنجليزية
days|停留天数|Stay in days|Días de estancia|Срок пребывания в днях|مدة الإقامة بالأيام
entry|入境日期|Entry date|Fecha de entrada|Дата въезда|تاريخ الدخول
name|医院名称（中文或英文）|Hospital name (Chinese or English)|Hospital (nombre en chino o inglés)|Больница (на китайском или английском)|اسم المستشفى بالصينية أو الإنجليزية
specialty|专科|Specialty|Especialidad|Специальность|التخصص
all|全部专科|All specialties|Todas las especialidades|Все специальности|جميع التخصصات
quotes|虚构报价（可编辑 JSON）|Fictional quotes (editable JSON)|Presupuestos ficticios (JSON editable)|Примеры смет (JSON для редактирования)|عروض افتراضية بصيغة JSON قابلة للتعديل
ortho|骨科报价比较|Orthopedic quotes|Presupuestos de traumatología|Сметы на ортопедию|عروض جراحة العظام
currencies|不同币种|Different currencies|Monedas distintas|Разные валюты|عملات مختلفة
pending|正在请求 MCP…|Contacting MCP…|Consultando MCP…|Запрос к MCP…|جارٍ الاتصال بخادم MCP…
network|连接失败，请稍后重试。|Connection failed. Please retry.|Error de conexión. Vuelve a intentarlo.|Ошибка соединения. Повторите попытку.|تعذّر الاتصال. حاول مجددًا.
invalid|请检查 JSON 格式。|Check the JSON syntax.|Revisa la sintaxis JSON.|Проверьте синтаксис JSON.|تحقق من صيغة JSON.
failed|请求失败，请核对输入和原始响应。|Request failed. Check the inputs and raw response.|Falló la solicitud. Revisa los datos y la respuesta original.|Ошибка запроса. Проверьте ввод и исходный ответ.|تعذّر تنفيذ الطلب. راجع المدخلات والاستجابة الأصلية.
unknown|请查看原始响应|See raw response|Consulta la respuesta original|См. исходный ответ|راجع الاستجابة الأصلية
possible|可能适用|May apply|Puede aplicarse|Возможно применимо|قد ينطبق
no|不符合|Does not fit|No se aplica|Не подходит|لا ينطبق
check|核对条件|Check conditions|Verifica las condiciones|Уточните условия|تحقق من الشروط
limit|停留天数上限|Maximum stay in days|Estancia máxima en días|Максимум дней|الحد الأقصى بالأيام
under30|每次入境少于 30 天|Under 30 days per entry|Menos de 30 días por entrada|Менее 30 дней за въезд|أقل من 30 يومًا لكل دخول
until|有效至|Valid until|Válido hasta|Действует до|سارٍ حتى
from|生效日|Effective from|Vigente desde|Действует с|سارٍ من
visa|申请签证|Apply for a visa|Solicitar visado|Подать заявление на визу|تقديم طلب تأشيرة
hainan|海南 30 天免签|Hainan 30-day visa exemption|Exención de 30 días en Hainan|Хайнань без визы на 30 дней|إعفاء هاينان لمدة 30 يومًا
embassy|请向中国使领馆确认签证类别和医院材料要求。|Ask a Chinese embassy or consulate which visa and hospital documents you need.|Confirma el tipo de visado y los documentos del hospital con la embajada o el consulado de China.|Уточните тип визы и документы из больницы в посольстве или консульстве КНР.|استفسر من السفارة أو القنصلية الصينية عن فئة التأشيرة ووثائق المستشفى المطلوبة.
medical|符合部分国籍及停留条件，但公开免签事由未列明就医。请向中国使领馆确认或申请签证。|Nationality and length of stay may qualify, but medical treatment is not listed. Confirm with a Chinese embassy or consulate or apply for a visa.|La nacionalidad y la duración podrían cumplir los requisitos, pero el tratamiento médico no figura como motivo. Consulta al consulado chino o solicita un visado.|Гражданство и срок могут подходить, но лечение не указано среди целей. Уточните в консульстве КНР или оформите визу.|قد تنطبق شروط الجنسية والمدة لكن العلاج غير مذكور ضمن الأغراض. راجع القنصلية الصينية أو اطلب تأشيرة.
risks|就医出行提示|Medical travel considerations|Precauciones del viaje médico|Особенности поездки на лечение|تنبيهات السفر للعلاج
long|预留延期出院或并发症处理时间，必要时申请签证。|Allow for delayed discharge or complications. A visa may give you more time.|Prevé retrasos en el alta o complicaciones. Un visado podría darte más margen.|Оставьте время на осложнения или задержку выписки. Виза может дать больше времени.|اترك وقتًا للمضاعفات أو تأخر الخروج. قد تمنحك التأشيرة وقتًا إضافيًا.
expiry|预计离境日晚于政策截止日，请出发前复核。|Your planned departure falls after the published end date. Recheck before travel.|La salida prevista supera la fecha de vigencia. Verifica antes de viajar.|Выезд позже опубликованного срока действия. Уточните условия перед поездкой.|المغادرة المتوقعة بعد انتهاء المدة المنشورة. تحقق قبل السفر.
reciprocity|请向中国使领馆核实厄瓜多尔的互免条件。|Confirm reciprocity for Ecuador with a Chinese consulate.|Confirma la reciprocidad para Ecuador con el consulado chino.|Уточните взаимность для Эквадора в консульстве КНР.|تحقق من شروط المعاملة بالمثل للإكوادور مع القنصلية الصينية.
permit|请向签发机关核实适用的居民通行证要求。|Ask the issuing authority about the applicable resident travel permit.|Consulta los requisitos del permiso de viaje para residentes con la autoridad emisora.|Уточните требования к проездному документу жителя у выдавшего его органа.|استفسر من جهة الإصدار عن تصريح سفر المقيمين المعني.
prc|持中国护照入境中国无需签证。外籍人士按国籍核查。|PRC passport holders do not need a visa to enter China. Other nationals should check their own rules.|Los titulares de pasaporte chino no necesitan visado para entrar en China. Comprueba los requisitos según tu nacionalidad.|Владельцам паспорта КНР виза для въезда в Китай не нужна. Для других паспортов проверьте правила по гражданству.|حاملو الجواز الصيني لا يحتاجون إلى تأشيرة لدخول الصين. تحقق من القواعد حسب جنسيتك.
asof|数据截至|Data as of|Datos al|Данные на|البيانات حتى
quote_Quote A|报价 A|Quote A|Presupuesto A|Смета А|العرض أ
quote_Quote B|报价 B|Quote B|Presupuesto B|Смета Б|العرض ب
quote_Hospital A|医院 A|Hospital A|Hospital A|Больница А|المستشفى أ
quote_Hospital B|医院 B|Hospital B|Hospital B|Больница Б|المستشفى ب
quote_Procedure|手术|Procedure|Procedimiento|Операция|الإجراء
quote_Rehabilitation|康复|Rehabilitation|Rehabilitación|Реабилитация|التأهيل
quote_Follow-up|复查|Follow-up|Seguimiento|Контрольный осмотр|المتابعة
quote_Knee Arthroplasty|膝关节置换|Knee arthroplasty|Artroplastia de rodilla|Эндопротезирование колена|استبدال مفصل الركبة
quote_Implant|植入物|Implant|Implante|Имплантат|الغرسة
quote_Physiotherapy|物理治疗|Physiotherapy|Fisioterapia|Физиотерапия|العلاج الطبيعي
quote_ICU Contingency|重症监护预案|ICU contingency|Posible ingreso en UCI|Возможная реанимация|احتمال الحاجة للعناية المركزة
priced|已报价|Priced|Con precio|Цена указана|مسعّر
included|已包含|Included|Incluido|Включено|مشمول
excluded|不包含|Excluded|Excluido|Исключено|مستثنى
unpriced|待报价|Price pending|Sin precio|Без цены|بانتظار السعر
missing|未列明|Not listed|No indicado|Не указано|غير مذكور
item|项目|Item|Concepto|Статья|البند
ask|待核对|Confirm with|Confirmar con|Уточнить у|تأكد مع
mixed|币种不一致，请勿直接比较总价。|Currencies differ. Do not compare totals directly.|Las monedas difieren. No compares los totales directamente.|Валюты различаются. Не сравнивайте суммы напрямую.|العملات مختلفة. لا تقارن الإجماليات مباشرة.
totals|按已报价项目合计|Totals for priced items|Totales de conceptos con precio|Суммы позиций с указанной ценой|مجموع البنود المسعّرة
costnote|仅列项目，请向医院索取书面分项报价。|Items only. Ask the hospital for an itemized written quote.|Solo conceptos. Solicita al hospital un presupuesto detallado por escrito.|Только перечень. Запросите письменную смету по статьям.|بنود فقط. اطلب من المستشفى عرضًا مفصلًا مكتوبًا.
medical_items|医疗项目|Medical items|Conceptos médicos|Медицинские расходы|بنود الرعاية الطبية
travel_items|交通与住宿等|Travel and logistics|Viaje y logística|Поездка и проживание|السفر والإقامة
service_items|支持服务|Support services|Servicios de apoyo|Сопровождение|خدمات الدعم
hidden|常见漏项|Often overlooked|Gastos que se suelen omitir|Часто упускаемые расходы|تكاليف قد تُغفل
hospitals|医院数|Hospitals|Hospitales|Больницы|المستشفيات
snapshot|NEXA 公开知识库快照|NEXA public snapshot|Datos públicos de NEXA|Открытые данные NEXA|نسخة بيانات NEXA العامة
none|本次查询未找到匹配医院。|No matching hospitals in this search.|No hay hospitales que coincidan con esta búsqueda.|Больниц по этому запросу не найдено.|لا توجد مستشفيات مطابقة في هذا البحث.
care|联系 NEXA Care|Contact NEXA Care|Contactar con NEXA Care|Связаться с NEXA Care|تواصل مع NEXA Care
found|公开知识库有记录|Listed in the public snapshot|Figura en el registro público|Есть в открытой базе|مدرج في البيانات العامة
notfound|公开知识库无记录|Not found in the public snapshot|No figura en el registro público|Нет в открытой базе|غير مدرج في البيانات العامة
verify|知识库记录不代表执业资质。请通过 verification_guide 查官方渠道。|A directory entry does not verify licensure. Use verification_guide for official registers.|El directorio no acredita la licencia. Usa verification_guide para consultar registros oficiales.|Запись не подтверждает лицензию. Для проверки в официальных реестрах используйте verification_guide.|الإدراج لا يثبت الترخيص. استخدم verification_guide للوصول إلى السجلات الرسمية.
verified|核实日|Checked|Fecha de revisión|Проверено|تاريخ التحقق
public|公立|Public|Público|Государственная|حكومي
private|民营|Private|Privado|Частная|خاص
foreign|外资|Foreign-owned|De capital extranjero|С иностранным капиталом|بملكية أجنبية
"""

# Each checklist entry in the MCP response has an exact bilingual label.
# Match by text, never by array order or by splitting on spaces in the browser.
_COSTS = """
机票|Flights|Vuelos|Перелёты|الرحلات الجوية
住宿|Accommodation|Alojamiento|Проживание|السكن
市内交通|Local transport|Transporte local|Местный транспорт|النقل المحلي
签证费|Visa fee|Tasa del visado|Визовый сбор|رسوم التأشيرة
口译|Medical interpreter|Intérprete médico|Медицинский переводчик|الترجمة الشفوية الطبية
陪诊|Escort|Acompañamiento|Сопровождение|المرافقة
餐饮|Meals|Comidas|Питание|الوجبات
保险|Travel/medical insurance|Seguro médico o de viaje|Страхование на время поездки|تأمين السفر أو العلاج
通讯|Phone/eSIM|Teléfono o eSIM|Телефон или eSIM|الهاتف أو eSIM
协调服务费|Coordination fee|Coordinación|Координация|رسوم التنسيق
病历翻译|Record translation|Traducción del historial|Перевод медкарты|ترجمة السجل الطبي
报告翻译|Report translation|Traducción de informes|Перевод заключений|ترجمة التقارير
门诊诊查费|Consultation|Consulta|Консультация|الاستشارة
病理会诊|Pathology review|Revisión anatomopatológica|Пересмотр гистологии|مراجعة الأنسجة
影像检查|Imaging (CT/MRI/PET-CT)|Imagen (TC/RM/PET-TC)|КТ, МРТ или ПЭТ-КТ|التصوير المقطعي أو الرنين أو PET-CT
化验|Lab tests|Análisis|Анализы|التحاليل
手术费|Surgery|Cirugía|Операция|الجراحة
麻醉|Anaesthesia|Anestesia|Анестезия|التخدير
住院床位与护理|Ward & nursing|Estancia y enfermería|Палата и уход|الإقامة والتمريض
药品|Medicines (incl. targeted/immunotherapy)|Medicamentos y terapias dirigidas o inmunitarias|Лекарства, включая таргетную и иммунотерапию|الأدوية بما فيها العلاج الموجّه والمناعي
放疗计划与疗程|Radiotherapy planning & sessions|Plan y sesiones de radioterapia|План и сеансы лучевой терапии|تخطيط وجلسات العلاج الإشعاعي
化疗疗程|Chemotherapy cycles|Ciclos de quimioterapia|Курсы химиотерапии|دورات العلاج الكيميائي
基因检测|Genetic testing|Pruebas genéticas|Генетические тесты|الفحوص الجينية
出院后复查|Post-discharge review|Revisión tras el alta|Осмотр после выписки|المراجعة بعد الخروج
并发症处理|Complication management|Tratamiento de complicaciones|Лечение осложнений|علاج المضاعفات
心电图与超声|ECG & echo|ECG y ecocardiograma|ЭКГ и ЭхоКГ|تخطيط القلب وتصويره بالموجات
冠脉 CT 或造影|Coronary CTA/angiography|Angiografía coronaria o angio-TC|КТ-ангиография или коронарография|تصوير الشرايين التاجية
介入耗材（支架等）|Interventional devices (stents etc.)|Dispositivos de intervención y stents|Стенты и другие устройства|الدعامات ومستلزمات التدخل
监护病房|ICU/CCU|Cuidados intensivos o coronarios|Реанимация или кардиореанимация|العناية المركزة أو القلبية
药品|Medicines|Medicamentos|Лекарства|الأدوية
康复|Rehabilitation|Rehabilitación|Реабилитация|التأهيل
初诊与检查|Initial consult & work-up|Consulta y estudios iniciales|Первичный приём и обследование|الاستشارة والفحوص الأولية
促排药费|Stimulation medicines|Fármacos de estimulación|Препараты для стимуляции|أدوية التنشيط
监测（B 超、激素）|Monitoring (ultrasound, hormones)|Control ecográfico y hormonal|УЗИ и контроль гормонов|متابعة الموجات فوق الصوتية والهرمونات
取卵|Egg retrieval|Extracción de óvulos|Пункция фолликулов|سحب البويضات
胚胎培养|Embryo culture|Cultivo de embriones|Культивирование эмбрионов|زراعة الأجنة
胚胎移植|Embryo transfer|Transferencia de embriones|Перенос эмбрионов|نقل الأجنة
胚胎冷冻与保存（年费）|Embryo freezing & storage (annual)|Congelación y conservación anual|Заморозка и хранение за год|تجميد الأجنة وحفظها السنوي
遗传学检测（如医生建议）|Genetic testing (if advised)|Pruebas genéticas si se indican|Генетический тест по назначению|الفحص الجيني عند التوصية به
取消周期退费规则|Cancelled-cycle refund terms|Reembolso por cancelación del ciclo|Возврат за отменённый цикл|رد المبلغ عند إلغاء الدورة
体检套餐|Check-up package|Paquete de chequeo|Комплексный осмотр|باقة الفحص الصحي
加项检查|Add-on tests|Pruebas adicionales|Дополнительные анализы|فحوص إضافية
影像（CT/MRI）|Imaging|Técnicas de imagen|Визуализация|التصوير
胃肠镜与麻醉|Endoscopy & sedation|Endoscopia y sedación|Эндоскопия и седация|التنظير والتهدئة
报告解读门诊|Report review consultation|Consulta sobre el informe|Консультация по результатам|استشارة لشرح التقرير
异常项复查|Follow-up of abnormal findings|Control de hallazgos anormales|Контроль отклонений|متابعة النتائج غير الطبيعية
生物标志物检测|Biomarker panels|Paneles de biomarcadores|Анализы на биомаркеры|فحوص المؤشرات الحيوية
中医与整合医学门诊诊查费|TCM & integrative consultation|Consulta de medicina china e integrativa|Консультация по китайской и интегративной медицине|استشارة الطب الصيني والتكاملي
体质与生活方式评估|Constitution & lifestyle assessment|Evaluación de constitución y hábitos|Оценка конституции и образа жизни|تقييم البنية ونمط الحياة
中药饮片或颗粒|Herbal medicines|Preparados herbales|Растительные препараты|المستحضرات العشبية
针灸推拿与外治疗程|Acupuncture, tuina & external therapies|Acupuntura, tuina y terapias externas|Иглоукалывание, туйна и наружные процедуры|الوخز والتدليك والعلاجات الخارجية
营养与运动干预方案|Nutrition & exercise protocol|Plan alimentario y de ejercicio|План питания и нагрузки|خطة التغذية والنشاط
康养住宿|Wellness stay|Estancia de bienestar|Оздоровительное пребывание|إقامة للعافية
随访调理方案|Follow-up adjustment plan|Ajustes en el seguimiento|План коррекции при наблюдении|خطة تعديل المتابعة
血液科门诊与多学科会诊|Hematology & MDT consultation|Hematología y consulta multidisciplinar|Гематолог и консилиум|استشارة الدم والفريق متعدد التخصصات
骨髓穿刺/活检与 MICM 综合分型|Bone marrow biopsy & MICM work-up|Biopsia de médula ósea y clasificación MICM|Биопсия костного мозга и типирование MICM|خزعة نخاع العظم وتصنيف MICM
基因/分子检测与流式细胞术|Molecular genetics & flow cytometry|Genética molecular y citometría de flujo|Молекулярная генетика и проточная цитометрия|الفحوص الجزيئية وقياس التدفق الخلوي
化疗/靶向/免疫治疗疗程|Chemotherapy, targeted or immunotherapy cycles|Ciclos de quimioterapia, terapia dirigida o inmunoterapia|Курсы химиотерапии, таргетной или иммунотерапии|دورات العلاج الكيميائي أو الموجه أو المناعي
细胞治疗（如 CAR-T）评估与制备（若医生建议）|Cell therapy / CAR-T work-up & manufacturing (if advised)|Evaluación y preparación celular o CAR-T si se indica|Подготовка и производство клеточной терапии или CAR-T по назначению|تقييم وتحضير العلاج الخلوي أو CAR-T عند التوصية
造血干细胞移植与无菌层流病房（若医生建议）|HSCT & laminar-flow ward (if advised)|Trasplante hematopoyético y sala de flujo laminar si procede|ТГСК и палата с ламинарным потоком по назначению|زرع الخلايا الجذعية المكوّنة للدم وغرفة التدفق الصفائحي عند التوصية
HLA 配型与供者筛查（如适用）|HLA typing & donor screening (if applicable)|Tipificación HLA y estudio del donante si procede|HLA-типирование и обследование донора при необходимости|مطابقة HLA وفحص المتبرع عند اللزوم
血制品与抗感染支持治疗|Blood products & anti-infective support|Hemoderivados y tratamiento antiinfeccioso|Препараты крови и противоинфекционная терапия|مشتقات الدم وعلاج العدوى
住院床位与重症监护预案|Ward & ICU contingency|Hospitalización y posible UCI|Палата и возможная реанимация|الإقامة واحتمال الحاجة للعناية المركزة
并发症/排异反应处理|Complication / GVHD / CRS management|Tratamiento de complicaciones, EICH y SLC|Лечение осложнений, РТПХ и СВЦ|علاج المضاعفات ومرض الطعم حيال المضيف ومتلازمة إطلاق السيتوكينات
出院后随访与 MRD 监测|Post-discharge follow-up & MRD monitoring|Seguimiento tras el alta y control de enfermedad residual|Наблюдение после выписки и мониторинг МОБ|المتابعة بعد الخروج ومراقبة المرض المتبقي
术前检查|Pre-op tests|Pruebas preoperatorias|Предоперационное обследование|فحوص ما قبل الجراحة
影像（X 光、MRI）|Imaging|Radiografía y resonancia|Рентген и МРТ|الأشعة والرنين
假体或植入物|Implant/prosthesis|Implante o prótesis|Имплантат или протез|غرسة أو طرف اصطناعي
康复治疗|Rehabilitation sessions|Sesiones de rehabilitación|Сеансы реабилитации|جلسات التأهيل
助行器具|Walking aids|Ayudas para caminar|Средства для ходьбы|وسائل مساعدة على المشي
拆线|Suture removal|Retirada de puntos|Снятие швов|إزالة الغرز
面诊|Consultation|Consulta presencial|Очная консультация|استشارة حضورية
手术或治疗费|Procedure fee|Coste del procedimiento|Стоимость процедуры|رسوم الإجراء
产品或耗材（注明品牌与注册证）|Products/consumables (brand & registration)|Productos y material (marca y registro)|Материалы (бренд и регистрация)|المنتجات واللوازم مع العلامة والتسجيل
术后用品|Post-op garments/supplies|Material posoperatorio|Послеоперационные принадлежности|لوازم ما بعد الجراحة
复查|Follow-up visits|Revisiones|Повторные приёмы|زيارات المتابعة
修复政策|Revision policy|Condiciones de corrección|Условия коррекции|شروط التصحيح
口腔检查与 CBCT|Exam & CBCT|Examen y CBCT|Осмотр и КЛКТ|فحص الأسنان والتصوير المقطعي المخروطي
种植体|Implant fixture|Implante dental|Зубной имплантат|غرسة الأسنان
基台与牙冠|Abutment & crown|Pilar y corona|Абатмент и коронка|الدعامة والتاج
植骨（如需要）|Bone graft (if needed)|Injerto óseo si se precisa|Костная пластика при необходимости|ترقيع العظم عند الحاجة
取模或口扫|Impressions/scan|Impresiones o escáner|Слепки или сканирование|الطبعات أو المسح
第二次行程|Second trip|Segundo viaje|Вторая поездка|الرحلة الثانية
保修政策|Warranty|Garantía|Условия гарантии|الضمان
"""


def playground_labels():
    labels = {code: {} for code in ("zh", "en", "es", "ru", "ar")}
    for block, is_cost in ((_LABELS, False), (_COSTS, True)):
        for row in block.strip().splitlines():
            columns = row.split("|")
            key = "item_" + " ".join(columns[:2]) if is_cost else columns.pop(0)
            if len(columns) != len(labels) or "play_" + key in labels["en"]:
                raise ValueError(f"Invalid playground translation row: {row}")
            for language, value in zip(labels, columns):
                labels[language]["play_" + key] = value
    return labels
