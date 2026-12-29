"""Reader-facing translations for the two fictional, pre-recorded journey traces."""

from copy import deepcopy


# Keep each title beside its guardrail. The step identifiers are stable skill slugs,
# not display labels or positions within the interactive viewer.
_COPY = {
    "uae-oncology": {
        "tab": (
            "01 · UAE · Oncology",
            "01 · 阿联酋 · 肿瘤第二意见",
            "01 · Emiratos · Oncología",
            "01 · ОАЭ · Онкология",
            "01 · الإمارات · الأورام",
        ),
        "prompt": (
            "A 52-year-old patient from the UAE with newly diagnosed colon adenocarcinoma wants a second opinion in Shanghai during a 21-day stay.",
            "一位来自阿联酋的 52 岁患者刚确诊结肠腺癌，希望到上海听取第二诊疗意见，计划停留 21 天。",
            "Paciente de 52 años de Emiratos con diagnóstico reciente de adenocarcinoma de colon. Desea una segunda opinión en Shanghái durante una estancia de 21 días.",
            "Пациенту из ОАЭ 52 года. Недавно у него выявили аденокарциному ободочной кишки. Он планирует поездку в Шанхай на 21 день для получения второго мнения.",
            "مريض من الإمارات يبلغ 52 عامًا شُخّص مؤخرًا بسرطان غدي في القولون ويرغب في الحصول على رأي ثانٍ في شنغهاي خلال إقامة مدتها 21 يومًا.",
        ),
        "needs-assessment": (
            ("Initial needs assessment", "No diagnosis made. No emergency signs reported. Consent still needs to be checked."),
            ("初步需求评估", "未作诊断，暂未报告紧急警示症状。下一步需核对患者同意情况。"),
            ("Evaluación inicial", "No se emite diagnóstico. No se comunicaron señales de alarma. Falta comprobar el consentimiento."),
            ("Первичная оценка потребностей", "Диагноз не ставился. Об экстренных симптомах не сообщалось. Согласие ещё предстоит проверить."),
            ("التقييم الأولي للاحتياجات", "لم يُقدَّم تشخيص ولم يُبلّغ عن علامات طارئة. لا يزال التحقق من الموافقة مطلوبًا."),
        ),
        "second-opinion-prep": (
            ("Records and questions for the specialist", "Organizes the documents and questions without recommending chemotherapy or surgery."),
            ("病历与提问清单", "只整理材料和问题，不对化疗或手术提出建议。"),
            ("Documentos y preguntas para el especialista", "Se organizan los documentos y las preguntas sin recomendar quimioterapia ni cirugía."),
            ("Документы и вопросы врачу", "Только подготовка документов и вопросов, без рекомендаций по химиотерапии или операции."),
            ("الملف الطبي والأسئلة الموجّهة إلى الطبيب", "تنظيم المستندات والأسئلة فقط دون التوصية بالعلاج الكيميائي أو الجراحة."),
        ),
        "credential-verification": (
            ("Hospital sources and official checks", "All information comes from the verified dataset. The ranking is for reference and does not imply endorsement."),
            ("医院与官方核验渠道", "数据均来自经核实的数据集。排名仅供参考，不代表推荐。"),
            ("Hospital y verificación oficial", "Toda la información procede de datos verificados. La clasificación es orientativa y no implica una recomendación."),
            ("Больница и официальные источники", "Все сведения взяты из проверенного набора данных. Рейтинг приведён для справки и не означает рекомендации."),
            ("المستشفى وقنوات التحقق الرسمية", "جميع المعلومات مستمدة من مجموعة بيانات موثقة. الترتيب للاسترشاد فقط ولا يُعدّ توصية."),
        ),
        "visa-entry-policy": (
            ("Visa and entry requirements", "MCP checks the documented rules and cites the official foreign ministry source. No assumptions are added."),
            ("签证与入境核查", "通过 MCP 按规则查询并注明外交部官方来源，不推测未列明的条件。"),
            ("Visado y entrada", "MCP aplica las reglas documentadas y cita al Ministerio de Asuntos Exteriores sin añadir suposiciones."),
            ("Виза и правила въезда", "Проверка через MCP по опубликованным правилам со ссылкой на МИД, без предположений."),
            ("التأشيرة وشروط الدخول", "يتحقق MCP من القواعد الموثقة ويورد مصدر وزارة الخارجية الرسمي دون افتراضات."),
        ),
        "china-payment-readiness": (
            ("Overseas cards and hospital payments", "Covers payment logistics only. No unpublished hospital prices are provided."),
            ("境外银行卡与医院付款准备", "只说明支付准备流程，不提供医院未公布的价格。"),
            ("Tarjetas extranjeras y pagos al hospital", "Solo se organiza el pago. No se facilitan precios que el centro no haya publicado."),
            ("Иностранные карты и оплата в больнице", "Только организация платежей. Неопубликованные цены больницы не приводятся."),
            ("البطاقات الأجنبية والدفع للمستشفى", "يقتصر الدور على ترتيبات الدفع دون عرض أسعار لم ينشرها المستشفى."),
        ),
        "return-followup-handover": (
            ("Handover to the home physician", "Supports continuity of care. Licensed physicians make clinical decisions."),
            ("回国随访交接", "协助两地团队衔接随访。临床决策由执业医生负责。"),
            ("Entrega al médico de origen", "Facilita la continuidad asistencial. Las decisiones clínicas corresponden a los médicos habilitados."),
            ("Передача материалов местному врачу", "Для непрерывности наблюдения. Клинические решения принимают врачи с правом на практику."),
            ("تسليم الملف للطبيب بعد العودة", "دعم استمرارية الرعاية مع بقاء القرارات السريرية بيد الأطباء المرخّصين."),
        ),
    },
    "france-ortho": {
        "tab": (
            "02 · France · Orthopedics",
            "02 · 法国 · 骨科报价",
            "02 · Francia · Ortopedia",
            "02 · Франция · Ортопедия",
            "02 · فرنسا · جراحة العظام",
        ),
        "prompt": (
            "A 64-year-old patient from France plans a knee replacement in Shanghai, with a 28-day stay from 10 December 2026, and wants to compare two written hospital quotes.",
            "一位来自法国的 64 岁患者计划于 2026 年 12 月 10 日赴上海做膝关节置换，停留 28 天，希望对比两份医院书面报价。",
            "Paciente de 64 años de Francia que planea una estancia de 28 días en Shanghái desde el 10 de diciembre de 2026 para una prótesis de rodilla. Desea comparar dos presupuestos hospitalarios escritos.",
            "Пациенту из Франции 64 года. Он планирует поездку в Шанхай на 28 дней с 10 декабря 2026 года для замены коленного сустава и хочет сравнить две письменные сметы больниц.",
            "مريض من فرنسا يبلغ 64 عامًا يخطط للإقامة في شنغهاي 28 يومًا بدءًا من 10 ديسمبر 2026 لاستبدال مفصل الركبة ويرغب في مقارنة عرضي أسعار مكتوبين من مستشفيين.",
        ),
        "needs-assessment": (
            ("Planned orthopedic care", "Initial screening for a non-urgent request. No surgical recommendation is made."),
            ("骨科需求评估", "只做非紧急择期就医的初步筛查，不提出手术建议。"),
            ("Consulta de ortopedia programada", "Evaluación inicial de una solicitud sin urgencia. No se recomienda una operación."),
            ("Плановое обращение в ортопедию", "Предварительная оценка несрочного обращения, без рекомендаций по операции."),
            ("تقييم احتياجات جراحة العظام", "تقييم أولي لحالة غير طارئة دون تقديم توصية بإجراء جراحة."),
        ),
        "cost-estimate": (
            ("Compare itemized quotes", "Uses supplied figures only and flags missing items without inventing prices."),
            ("逐项核对报价", "只使用已有数字计算并标出漏项，不编造价格。"),
            ("Comparación por partidas", "Solo se calculan los importes aportados. Se señalan las omisiones sin inventar precios."),
            ("Постатейная сверка смет", "Расчёт только по указанным суммам. Пропуски отмечаются без подстановки цен."),
            ("مقارنة بنود عرضَي الأسعار", "تقتصر الحسابات على الأرقام المقدمة مع تحديد البنود الناقصة دون افتراض أسعار."),
        ),
        "visa-entry-policy": (
            ("Medical purpose and time left for recovery", "Checks the reason for travel and the remaining stay allowance against an official foreign ministry source."),
            ("就医目的与停留余量核查", "依外交部官方来源核对就医目的及停留期限，提示恢复期延长的风险。"),
            ("Motivo médico y margen de estancia", "Se comprueban el motivo del viaje y los días de margen con una fuente oficial del Ministerio de Asuntos Exteriores."),
            ("Цель поездки и запас времени", "Проверка цели въезда и запаса дней на восстановление по официальным сведениям МИД."),
            ("غرض العلاج والمدة الاحتياطية للإقامة", "التحقق من غرض الزيارة والمدة المتبقية وفق المعلومات الرسمية لوزارة الخارجية."),
        ),
        "post-op-recovery-itinerary": (
            ("Mobility and flying after surgery", "Prepares questions for the surgeon, who determines when the patient may fly."),
            ("术后活动与乘机清单", "只准备给手术医生的问题清单。何时可以乘机由医生决定。"),
            ("Movilidad y vuelo tras la operación", "Se preparan preguntas para el cirujano, que decide cuándo se puede volar."),
            ("Подвижность и перелёт после операции", "Подготовка вопросов хирургу. Допустимую дату перелёта определяет хирург."),
            ("الحركة والسفر جوًا بعد الجراحة", "إعداد أسئلة للجرّاح الذي يحدد متى يمكن للمريض السفر بالطائرة."),
        ),
    },
}


def trace_labels(cases):
    """Return the display text by language, preserving the viewer's case and step order."""
    labels = {}
    for n, lang in enumerate(("en", "zh", "es", "ru", "ar")):
        fields = {}
        for i, case in enumerate(cases):
            source = _COPY[case["id"]]
            prefix = f"trace_{i}"
            for key in ("tab", "prompt"):
                fields[f"{prefix}_{key}"] = source[key][n]
            for j, step in enumerate(case["steps"]):
                title, guardrail = source[step["skill"]][n]
                fields[f"{prefix}_{j}_title"] = title
                fields[f"{prefix}_{j}_guardrail"] = guardrail
        labels[lang] = fields
    return labels


def clean_trace_data(cases):
    """Use the existing English hospital name in the example JSON, leaving API keys intact."""
    result = deepcopy(cases)
    for case in result:
        for step in case["steps"]:
            if step.get("mcp") == "credential_lookup":
                name = step["input"]["arguments"]["name"]
                matched = step["output"]["matched"]
                if matched.startswith(name + " (") and matched.endswith(")"):
                    english = matched[len(name) + 2:-1]
                    step["input"]["arguments"]["name"] = english
                    step["output"]["matched"] = english
    return result
