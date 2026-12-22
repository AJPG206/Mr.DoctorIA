"""
Symptom triage: rules, not a trained model.

Order matters for safety:
1. Alarm signs are looked for first. If there is one, the answer is "go to the
   emergency room" and no diagnosis is given.
2. Otherwise a condition is suggested only when the symptoms form a pattern
   (at least two that support each other).
3. Otherwise the answer says that there is not enough information.

Limits: rules only recognise wording they contain, so an alarm sign described in
an unforeseen way can be missed. That is why every answer that is not an
emergency repeats when to seek urgent care, and why the level is "undetermined",
never "routine", when there is no basis for an orientation.

The result depends only on the arguments: no randomness and no stored state.
No confidence is reported, because nothing here has been measured on patients.

Sources for the alarm signs (they still need review by a clinician):
- https://medlineplus.gov/ency/article/001927.htm
- https://www.nhs.uk/symptoms/fever-in-children/
- https://www.cdc.gov/dengue/es/signs-symptoms/sintomas-del-dengue-y-pruebas-de-deteccion.html
- https://minsalud.gov.co/salud/publica/salud-mental/Paginas/linea-106.aspx
"""

import difflib
import re
import unicodedata
from typing import Any, Dict, Iterable, List, Optional, Set, Union

ENGINE_NAME = "reglas_sintomas_v1"
EMERGENCY_PHONE = "123"
CRISIS_LINE = "106"

EMERGENCY_SEVERITY = 9
URGENT_SEVERITY = 7

CONDITION_CODES = {
    "Migraña": 0,
    "Resfriado Común": 1,
    "Influenza (Gripe)": 2,
    "Bronquitis": 3,
    "Neumonía": 4,
    "Faringitis": 5,
    "Otitis Media": 6,
    "Gastroenteritis": 7,
    "Alergia": 8,
    "Asma": 9,
}

DISCLAIMER = (
    "Esta orientación es automática, no está validada clínicamente y no sustituye "
    "la valoración de un profesional de la salud."
)

# ==================== Text ====================

# Up to four words between two terms. It never crosses a comma or a full stop.
_GAP = r"(?:\w+ ){0,4}?"

# Misspellings of these words must not hide an alarm sign
_KEY_WORDS = (
    "respirar", "respiracion", "desmayo", "desmaye", "convulsion", "convulsiones",
    "inconsciente", "hemorragia", "opresion", "suicidarme", "suicidio", "asfixia",
)

# What may stand right before a symptom to deny it: "no tengo", "sin", "ni"...
# "ya no" is left out on purpose: a pain that has just stopped still counts.
_DENIED = re.compile(
    r"(?:(?<!\bya )\b(?:no|nunca|tampoco)"
    r"(?: (?:me|se me|le))?"
    r"(?: (?:tengo|tiene|siento|siente|hay|presento|presenta|he tenido|ha tenido|noto|he|ha))?"
    r"(?: (?:de|el|la|un|una|ningun|ninguna|nada de))?"
    r"|\bsin(?: (?:el|la|ningun|ninguna))?"
    r"|\bni(?: (?:tengo|siento|me|el|la))?"
    r"|\b(?:niego|niega|without|denies|no)"
    r"|\b(?:do not|don t|does not|doesn t) have(?: (?:any|a))?"
    r") $"
)


def normalize(text: Any) -> str:
    """Lower case, no accents, single spaces; commas and full stops kept apart"""
    text = unicodedata.normalize("NFKD", str(text).lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"(\d)[.,]\d+", r"\1", text)
    text = re.sub(r"[.;!?\n]+", " . ", text)
    text = text.replace(",", " , ").replace("_", " ")
    text = re.sub(r"[^\w.,]+", " ", text)
    return " ".join(_fix_typo(word) for word in text.split())


def _fix_typo(word: str) -> str:
    if len(word) < 6 or word in _KEY_WORDS:
        return word
    close = difflib.get_close_matches(word, _KEY_WORDS, n=1, cutoff=0.87)
    return close[0] if close else word


def _present(pattern: "re.Pattern[str]", text: str) -> bool:
    """True if the pattern appears at least once without being denied"""
    return any(not _DENIED.search(text[:m.start()]) for m in pattern.finditer(text))


def _any(*patterns: str) -> "re.Pattern[str]":
    return re.compile("|".join(rf"\b(?:{p})" for p in patterns))


# ==================== Symptoms ====================

SYMPTOMS = {
    "dolor de cabeza": _any(
        rf"dol\w+ {_GAP}cabeza\b", rf"duele\w* {_GAP}cabeza\b", r"cabeza me duele", r"cefalea",
        r"migran", r"jaqueca", r"headache", r"head pain", r"migraine"),
    "molestia con la luz o el ruido": _any(
        rf"molest\w+ {_GAP}(?:luz|ruido)\b", rf"sensib\w+ {_GAP}(?:luz|ruido|sonido)\b",
        r"fotofobia", r"light sensitivity", r"sensitivity to light", r"photophobia"),
    "dolor pulsátil": _any(r"pulsatil", r"pulsante", r"palpita\w* la cabeza", r"pulsating", r"throbbing"),
    "náuseas o vómito": _any(r"nausea", r"ganas de vomitar", r"vomit", r"arcadas"),
    "congestión nasal": _any(
        r"congestion", r"nariz tapada", r"nariz congestionada", r"moco", r"moquea", r"rinorrea",
        r"secrecion nasal", r"escurrimiento nasal", r"nasal", r"runny nose", r"stuffy nose"),
    "estornudos": _any(r"estornud", r"sneez"),
    "dolor de garganta": _any(
        rf"dol\w+ {_GAP}garganta\b", rf"duele\w* {_GAP}garganta\b", r"garganta me duele",
        r"garganta (?:inflamada|irritada|roja)", r"faringitis", r"sore throat", r"throat pain", r"pharyngitis"),
    "dolor al tragar": _any(
        rf"(?:dolor|dificultad|duele|cuesta) {_GAP}tragar\b", r"difficulty swallowing", r"painful swallowing", r"dysphagia"),
    "fiebre": _any(
        r"fiebre", r"calentura", r"temperatura (?:muy )?alta", r"(?:38|39|40|41|42) (?:grados|c)\b", r"tiene (?:38|39|40|41|42)\b(?! anos)", r"fever", r"high temperature"),
    "dolor en el cuerpo": _any(
        rf"dol\w+ {_GAP}(?:cuerpo|corporal\w*|muscular\w*|musculos|huesos|articulaciones)\b",
        rf"duele\w* {_GAP}(?:cuerpo|musculos|huesos|articulaciones)\b", r"malestar general",
        r"body ache", r"muscle pain", r"muscle ache"),
    "escalofríos": _any(r"escalofrio", r"chills"),
    "cansancio": _any(r"cansa(?:do|da|ncio)", r"fatiga", r"agota(?:do|da|miento)", r"fatigue", r"tired"),
    "tos": _any(r"tos\b", r"toso\b", r"tosiendo", r"tose\b", r"cough"),
    "flema": _any(r"flema", r"esputo", r"expectora", r"phlegm", r"sputum"),
    "silbidos al respirar": _any(
        rf"silb\w+ {_GAP}(?:respirar|pecho)\b", r"sibilancia", r"pitos? en el pecho", r"wheez"),
    "antecedente de asma": _any(r"asma\b", r"asmatic", r"asthma"),
    "dolor de oído": _any(
        rf"dol\w+ {_GAP}oidos?\b", rf"duele\w* {_GAP}oidos?\b", r"oido me duele", r"otalgia", r"ear ?(?:pain|ache)"),
    "secreción o pérdida de audición": _any(
        rf"(?:secrecion|supura\w*|pus|liquido) {_GAP}oidos?\b", r"no (?:oigo|escucho) bien",
        rf"perdida {_GAP}audicion\b", r"hearing loss", r"ear discharge"),
    "diarrea": _any(r"diarrea", r"soltura", r"diarrhea", r"diarrhoea"),
    "dolor abdominal": _any(
        rf"dol\w+ {_GAP}(?:estomago|estomacal|abdom\w+|barriga|vientre|panza)\b",
        rf"duele\w* {_GAP}(?:estomago|abdomen|barriga|vientre|panza)\b",
        r"colicos?\b", r"stomach (?:pain|ache)", r"abdominal pain", r"cramps"),
    "picazón": _any(r"picazon", r"comezon", r"rasquina", r"prurito", r"pica (?:la|todo|mucho)", r"pican los ojos", r"itch"),
    "ronchas o sarpullido": _any(
        r"roncha", r"sarpullido", r"erupcion", r"urticaria", r"brote en la piel", r"manchas rojas", r"rash", r"hives"),
    "ojos llorosos": _any(r"ojos (?:llorosos|rojos)", r"lagrimeo", r"watery eyes"),
    "dolor detrás de los ojos": _any(rf"(?:dolor|duele\w*) {_GAP}(?:detras|atras) de los ojos", r"pain behind the eyes"),
    "mareo": _any(r"mare(?:o|os|ado|ada)\b", r"vertigo", r"dizz"),
    "rigidez de cuello": _any(
        r"(?:cuello|nuca) (?:muy )?(?:rigid|ties|dur)[oa]", r"rigidez (?:de|en) (?:el |la )?(?:cuello|nuca)",
        r"no (?:puedo|puede) (?:mover|doblar) (?:el cuello|la nuca)", r"stiff neck"),
    "sangrado": _any(r"sangr", r"hemorragia", r"bleed"),
    "embarazo": _any(r"embaraz", r"gestante", r"pregnant"),
}

# ==================== Alarm signs ====================

_LIMB = r"(?:brazos?|piernas?|manos?|cara|cuerpo|lado|mitad)\b"

ALARM_SIGNS = (
    ("dificultad_respirar", "Dificultad para respirar", _any(
        rf"(?:no|ni|apenas|casi no) (?:puedo|puede|logro|logra) {_GAP}respira\w*\b(?! (?:bien )?por la nariz)",
        rf"(?:cuesta|dificultad|dificil|trabajo) {_GAP}respira\w*\b(?! (?:bien )?por la nariz)",
        rf"respir\w+ (?:mal\b|agitad|rapid|{_GAP}dificultad|muy rapido)", r"no respira", r"sin poder respirar",
        rf"no (?:me |le )?dej\w+ (?:de )?respirar(?! por la nariz)",
        rf"falta\w* {_GAP}(?:aire|ayre|respiracion)\b", r"sin (?:aire|aliento)\b", r"no (?:me |le )?(?:entra|pasa|llega) (?:el |mucho )?aire",
        r"no (?:puedo|puede|logro|logra) (?:tomar|coger|agarrar) (?:el )?aire",
        r"(?:me|se|estoy|esta) (?:esta |estoy )?ah?og[aou]", r"sofoc", r"asfixi", r"atragant", r"disnea",
        r"(?:can t|cannot|can not|trouble|difficulty) breath", r"breathing difficulty",
        r"short(?:ness)? of breath", r"dyspnea", r"choking")),
    ("dolor_pecho", "Dolor o presión en el pecho", _any(
        rf"(?:dolor\w*|duele\w*|presion|opresion|apriet\w+|punzad\w+|peso|pesadez|ardor) {_GAP}(?:lado \w+ (?:del|de el) )?(?:pecho|torax|toracic[oa]|corazon)\b",
        r"cierra el pecho", r"pecho (?:me |le )?(?:duele|aprieta|oprime|arde|apretado|oprimido)", r"infarto", r"ataque al corazon",
        rf"brazo izquierdo {_GAP}(?:sud\w+|pecho)", r"chest (?:\w+ )?(?:pain|tight|pressure|hurt)", r"heart attack")),
    ("coloracion_azulada", "Labios, piel o dedos azulados o morados", _any(
        rf"(?:labios?|dedos|unas|piel|cara) {_GAP}(?:azul\w*|morad\w+|grises)\b",
        rf"(?:bebe|nin[oa]|hij[oa]) {_GAP}(?:azul|morad[oa])\b", r"cianosis", r"blue lips")),
    ("posible_acv", "Pérdida súbita de fuerza, habla o visión (posible ACV)", _any(
        rf"(?:cara|boca) (?:\w+ )?(?:torcid|caid|chueca|paraliz|dormid)",
        rf"(?:durmio|dormid\w|adormec\w+|entumec\w+|paraliz\w+|torcio) {_GAP}(?:cara|boca|brazo|pierna|lado|mitad)\b",
        r"boca de (?:medio )?lado", rf"no (?:puedo|puede) (?:mover|levantar|alzar) {_GAP}{_LIMB}",
        r"no (?:lo|la|los|las) (?:puedo|puede) (?:mover|levantar|alzar)\b", r"no (?:puedo|puede) hablar",
        r"(?:habla|hablo) (?:raro|enredado|arrastrando)", rf"dificultad {_GAP}hablar\b",
        rf"no (?:siento|siente) {_GAP}{_LIMB}", r"(?:veo|ve) doble",
        rf"(?:debilidad|perd\w+ (?:la )?fuerza|se (?:me|le) fue la fuerza|sin fuerza) {_GAP}{_LIMB}",
        rf"perd\w+ {_GAP}(?:vision|vista)\b", r"(?:deje|dejo) de ver\b", r"no (?:veo|ve) nada",
        rf"paraliz\w+ {_GAP}cuerpo\b", r"no (?:puedo|puede) ver\b", r"derrame\b", r"trombosis", r"facial droop", r"face droop", r"slurred speech", r"can t (?:speak|see)", r"stroke")),
    ("alteracion_conciencia", "Desmayo, convulsión o confusión", _any(
        r"desmay", r"desvanec", rf"perd\w+ {_GAP}(?:conocimiento|conciencia)\b", r"inconsciente",
        r"no (?:responde|contesta|reacciona|despierta|se despierta)", r"tieso y (?:\w+ )?tembl", r"convulsi", r"epilep", r"confundid[oa]", r"confusion", r"desorientad",
        r"delira", r"faint(?:ed|ing)", r"passed out", r"unconscious", r"seizure", r"confused")),
    ("sangrado_grave", "Sangrado grave", _any(
        rf"(?:vomit\w*|tos\w*|escup\w+) {_GAP}sangre\b", rf"sangre {_GAP}(?:vomito|vomitar|toser|boca)\b", rf"vomit\w+ {_GAP}cafe molido",
        r"(?:mucho|mucha|abundante|fuerte) (?:sangrado|sangre)", r"sangrado (?:muy )?(?:fuerte|abundante|intenso)",
        r"no (?:para|deja|puedo parar) de sangrar", rf"(?:perd\w+|pierd\w+) {_GAP}sangre\b", r"cort\w+ las venas", r"sangr\w+ (?:mucho|abundante|que no para)", r"hemorragia",
        rf"(?:heces|popo|deposiciones?) {_GAP}(?:negr[oa]s?|sangre)\b", rf"sangre {_GAP}(?:heces|popo|deposicion\w*)\b",
        rf"(?:vomit|cough)\w* {_GAP}blood\b", r"bleeding (?:heavily|that won t stop)")),
    ("reaccion_alergica_grave", "Hinchazón de la cara o cierre de la garganta (posible alergia grave)", _any(
        rf"hinch\w+ {_GAP}(?:cara|labios?|lengua|ojos|parpados)\b", rf"(?:cara|labios?|lengua) {_GAP}hinch",
        rf"(?:cerra\w+|cerro|cierra) {_GAP}garganta\b",
        r"garganta (?:se )?(?:me |le )?(?:esta )?(?:cierra|cerro|cerrando)", r"hinch\w+ (?:todo|toda)\b", r"anafila",
        r"no (?:puedo|puede) tragar (?:ni )?(?:la )?saliva", r"anaphyla", r"swollen (?:face|lips|tongue)", r"swelling of the (?:face|lips|tongue)")),
    ("cefalea_alarma", "Dolor de cabeza súbito o el peor de la vida", _any(
        rf"peor dolor {_GAP}cabeza\b", r"cabeza (?:, )?(?:es |ha sido )?(?:el |la )?(?:mas fuerte|peor) (?:que he|de mi)", rf"dolor {_GAP}cabeza {_GAP}(?:mas fuerte de mi vida|subito|repentino|explosivo|de repente|de golpe)\b",
        r"(?:de repente|de golpe) (?:\w+ ){0,3}dolor (?:\w+ ){0,3}cabeza\b", r"worst headache", r"sudden (?:severe )?headache", r"thunderclap")),
    ("dolor_abdominal_intenso", "Dolor abdominal muy intenso", _any(
        rf"(?:dolor|duele) {_GAP}(?:estomago|abdom\w+|barriga|vientre|panza) {_GAP}(?:insoportable|intenso|severo|muchisimo|fortisimo|muy fuerte)\b",
        rf"dolor (?:insoportable|intenso|severo|fortisimo|muy fuerte) {_GAP}(?:estomago|abdom\w+|barriga|vientre|panza)\b",
        rf"no (?:aguanto|aguanta|soporto|soporta) {_GAP}(?:estomago|abdom\w+|barriga|vientre|panza)\b", r"(?:abdomen|barriga) dur[oa] como", r"severe (?:stomach|abdominal) pain")),
    ("vomito_persistente", "Vómito que no para", _any(
        r"no (?:paro|para|dejo|deja) de vomitar", r"vomit\w+ todo", r"can t stop vomiting")),
    ("traumatismo_grave", "Golpe en la cabeza o lesión grave", _any(
        rf"golp\w+ {_GAP}(?:cabeza|columna)\b", r"atropell", r"me dispar", r"herida de bala", r"apunal", r"punalada",
        r"quemadura (?:grave|profunda|extensa)", r"accidente (?:de|en) (?:transito|carro|moto)", rf"quem\w+ (?:toda|todo|la cara|{_GAP}cuerpo)\b", r"head injury")),
    ("sensacion_de_muerte", "Sensación de muerte inminente", _any(
        r"(?:siento|creo) que me (?:muero|voy a morir)\b", r"me estoy muriendo\b")),
    ("intoxicacion", "Posible intoxicación, sobredosis o mordedura venenosa", _any(
        r"sobredosis", r"envenen", r"veneno", rf"(?:tom|trag|beb)\w+ {_GAP}(?:cloro|blanqueador|limpido|hipoclorito|soda caustica|insecticida|gasolina|thinner)\b",
        r"tom\w+ \d\d+ (?!mg|ml|gramos|miligramos|gotas|vasos|dias|horas|minutos)\w+", rf"trag\w+ {_GAP}(?:pilas?|baterias?|iman(?:es)?|monedas?)\b", rf"frasco {_GAP}(?:pastillas|pepas|medicinas?|medicamentos?|jarabe)\b",
        rf"tom\w+ (?:muchas|demasiadas) {_GAP}(?:pastillas|pepas|medicinas|medicamentos)\b",
        rf"(?:mord\w+|pic\w+) {_GAP}(?:culebra|serpiente|vibora|alacran|escorpion)\b", r"overdose", r"snake ?bite", r"poison")),
)

# Never treated as denied: "no tengo ideas suicidas" is worth a human answer too
CRISIS = _any(
    r"suicid", r"(?:quiero|quisiera|deseo) (?:\w+ )?mori", r"matarme", r"me (?:quiero|voy a) matar", r"quitarme la vida",
    r"acabar con (?:mi vida|todo)", r"cort\w+ las venas",
    r"no quiero (?:seguir )?(?:vivir|viviendo)", r"sentido (?:a|de) (?:la vida|vivir)", r"(?:hacerme|me hago) dano", r"cortarme", r"kill myself", r"want to die", r"self harm")
_FEAR_OF_DYING = re.compile(r"\bno (?:me )?(?:quiero|quisiera|deseo) morir")

_BABY = re.compile(
    r"\b(?:bebe|nino|nina|hij[oa]) (?:\w+ ){0,3}?de (?:\d+|un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once) (?:dias?|semanas?|mes(?:es)?)\b"
    r"|\bbebe (?:\w+ ){0,5}?tiene (?:\d+|un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once) mes(?:es)?\b"
    r"|\brecien nacid[oa]\b|\bnewborn\b")
_DURATION = re.compile(r"\b(\d+|un|una|dos|tres|cuatro|cinco) (dias?|semanas?|mes(?:es)?)\b")
_NUMBER_WORDS = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5}

# ==================== Patterns that allow an orientation ====================

# (condition, symptoms that must all be present, symptoms of which at least one
# must be present, symptoms that rule the pattern out). Most serious first: it
# decides ties.
_RESPIRATORY = {"tos", "dolor de garganta", "congestión nasal", "estornudos"}
_PATTERNS = (
    ("Neumonía", {"fiebre", "tos", "flema"}, set(), set()),
    ("Asma", {"silbidos al respirar"}, {"antecedente de asma", "tos"}, {"fiebre"}),
    ("Influenza (Gripe)", {"fiebre"}, {"dolor en el cuerpo", "escalofríos", "cansancio", "dolor de cabeza"}, set()),
    ("Gastroenteritis", {"diarrea"}, {"náuseas o vómito", "dolor abdominal", "fiebre"}, set()),
    ("Otitis Media", {"dolor de oído"}, {"secreción o pérdida de audición", "fiebre"}, set()),
    ("Bronquitis", {"tos", "flema"}, set(), {"fiebre"}),
    ("Faringitis", {"dolor de garganta"}, {"dolor al tragar", "fiebre"}, {"tos", "congestión nasal", "estornudos"}),
    ("Migraña", {"dolor de cabeza"}, {"molestia con la luz o el ruido", "dolor pulsátil", "náuseas o vómito"}, {"fiebre", "diarrea"}),
    ("Alergia", {"picazón"}, {"ronchas o sarpullido", "estornudos", "ojos llorosos", "congestión nasal"}, {"fiebre"}),
    ("Resfriado Común", {"congestión nasal"}, {"estornudos", "dolor de garganta", "tos"}, {"fiebre", "picazón"}),
)
_ALWAYS_URGENT = {"Neumonía", "Asma"}


def _possible_conditions(found: Set[str]) -> List[str]:
    matches = []
    for order, (name, required, one_of, excluded) in enumerate(_PATTERNS):
        if not required <= found or found & excluded or (one_of and not found & one_of):
            continue
        # Fever and body aches alone are also how dengue starts
        if name == "Influenza (Gripe)" and not found & _RESPIRATORY:
            continue
        matches.append((-len(found & (required | one_of)), order, name))
    return [name for _, _, name in sorted(matches)]


# ==================== Assessment ====================

def _duration_from_text(text: str) -> Optional[int]:
    days = []
    for amount, unit in _DURATION.findall(text):
        number = _NUMBER_WORDS.get(amount) or int(amount)
        days.append(number * (7 if unit.startswith("semana") else 30 if unit.startswith("mes") else 1))
    return max(days) if days else None


def _alarm_signs(text: str, found: Set[str], is_baby: bool, severity: Optional[float]) -> List[Dict[str, str]]:
    flags = []
    if CRISIS.search(_FEAR_OF_DYING.sub(" ", text)):
        flags.append(("crisis_salud_mental", "Pensamientos de hacerte daño o de quitarte la vida"))
    flags += [(code, message) for code, message, pattern in ALARM_SIGNS if _present(pattern, text)]
    if "rigidez de cuello" in found and found & {"fiebre", "dolor de cabeza"} or \
            {"fiebre", "molestia con la luz o el ruido"} <= found:
        flags.append(("posible_meningitis", "Fiebre o dolor de cabeza con rigidez de cuello o molestia con la luz"))
    if "embarazo" in found and found & {"sangrado", "dolor abdominal", "dolor de cabeza"}:
        flags.append(("embarazo_alarma", "Embarazo con sangrado, dolor abdominal o dolor de cabeza"))
    if is_baby and "fiebre" in found:
        flags.append(("fiebre_bebe", "Fiebre en un bebé menor de un año"))
    if severity is not None and severity >= EMERGENCY_SEVERITY:
        flags.append(("gravedad_extrema", f"Gravedad indicada de {severity:g} sobre 10"))
    return [{"code": code, "message": message} for code, message in flags]


def _urgent_reasons(
    found: Set[str], conditions: List[str], age: Optional[float],
    severity: Optional[float], duration: Optional[int]
) -> List[str]:
    reasons = []
    if severity is not None and severity >= URGENT_SEVERITY:
        reasons.append(f"Indicaste una gravedad de {severity:g} sobre 10.")
    general = found & {"fiebre", "náuseas o vómito", "diarrea", "mareo"}
    if age is not None and age < 5 and general:
        reasons.append("Los niños menores de 5 años pueden empeorar rápido con estos síntomas.")
    if age is not None and age >= 65 and (general or "tos" in found):
        reasons.append("A partir de los 65 años estos síntomas necesitan valoración pronta.")
    if "embarazo" in found:
        reasons.append("Durante el embarazo cualquier síntoma nuevo necesita valoración.")
    if "fiebre" in found and duration is not None and duration >= 3:
        reasons.append("La fiebre dura tres días o más.")
    if "fiebre" in found and found & {"dolor en el cuerpo", "dolor detrás de los ojos", "ronchas o sarpullido"}:
        reasons.append(
            "La fiebre con dolor en el cuerpo, detrás de los ojos o sarpullido también puede ser dengue. "
            "No tomes aspirina ni ibuprofeno hasta que un médico lo descarte."
        )
    if "sangrado" in found:
        reasons.append("Un sangrado sin causa clara necesita valoración.")
    if _ALWAYS_URGENT & set(conditions):
        reasons.append("Los síntomas pueden corresponder a un problema respiratorio que necesita atención médica pronta.")
    return reasons


def assess(
    symptoms: Union[str, Iterable[Any], None],
    age: Optional[float] = None,
    severity: Optional[float] = None,
    duration_days: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Triage free-text symptoms (Spanish, with the common English terms).

    age, severity (0-10) and duration_days may be None when unknown; they are
    never replaced by a made-up value. An age of 0 means under one year.
    """
    if isinstance(symptoms, str):
        symptoms = [symptoms]
    # Sorted, so that the order in which symptoms are listed does not matter
    text = " . ".join(sorted(filter(None, (normalize(s) for s in symptoms or []))))
    found = {name for name, pattern in SYMPTOMS.items() if _present(pattern, text)}
    is_baby = bool(_BABY.search(text)) or (age is not None and age < 1)
    duration = duration_days or _duration_from_text(text)

    result = {
        "model_name": ENGINE_NAME,
        "status": "emergency",
        "is_emergency": True,
        "triage_level": "emergency",
        "title": "Busca atención de urgencias ahora",
        "prediction": None,
        "prediction_label": None,
        "possible_conditions": [],
        "confidence": None,
        "confidence_percentage": None,
        "recognized_symptoms": sorted(found),
        "red_flags": _alarm_signs(text, found, is_baby, severity),
        "emergency_phone": EMERGENCY_PHONE,
        "clinical_significance": "EMERGENCY",
        "requires_review": True,
        "disclaimer": DISCLAIMER,
    }

    if result["red_flags"]:
        result["reasons"] = [flag["message"] for flag in result["red_flags"]]
        if result["red_flags"][0]["code"] == "crisis_salud_mental":
            result["title"] = "No estás solo: pide ayuda ahora"
            result["message"] = (
                f"Lo que cuentas es importante y hay personas que pueden ayudarte ahora mismo. Llama a la Línea "
                f"{CRISIS_LINE} (gratuita, 24 horas) o al {EMERGENCY_PHONE} si estás en peligro. "
                "Si puedes, quédate con alguien de confianza."
            )
        else:
            result["message"] = (
                f"Lo que describes puede ser una emergencia. Llama al {EMERGENCY_PHONE} o ve al servicio de "
                "urgencias más cercano ahora. No esperes a ver si mejora ni conduzcas tú."
            )
        return result

    conditions = _possible_conditions(found)
    reasons = _urgent_reasons(found, conditions, age, severity, duration)
    urgent = bool(reasons)
    when = "Consulta a un médico hoy mismo." if urgent else "Si no mejoras o tienes dudas, consulta a un médico."
    alarm = (
        f"Llama al {EMERGENCY_PHONE} o ve a urgencias si tienes dolor en el pecho, dificultad para respirar, "
        "desmayo, confusión, debilidad en un lado del cuerpo, sangrado que no para o un dolor muy fuerte."
    )
    result.update({
        "is_emergency": False,
        # Without enough basis the level is unknown: "routine" would reassure without grounds
        "triage_level": "urgent" if urgent else "routine" if conditions else "undetermined",
        "emergency_phone": None,
        "clinical_significance": "URGENT" if urgent else "REQUIRES_REVIEW",
        "reasons": reasons,
    })

    if conditions:
        label = conditions[0]
        result.update({
            "status": "orientation",
            "title": f"Tus síntomas son compatibles con: {label}",
            "prediction": CONDITION_CODES[label],
            "prediction_label": label,
            "possible_conditions": conditions,
            "message": f"Tus síntomas son compatibles con {label}, pero solo un profesional puede confirmarlo. {when} {alarm}",
        })
    else:
        result.update({
            "status": "insufficient_information",
            "title": "No hay información suficiente para orientar un diagnóstico",
            "message": (
                "Con lo que has contado no hay base suficiente para sugerir un diagnóstico ni para descartar "
                "algo grave. Describe qué otros síntomas tienes, desde cuándo y cómo han cambiado. "
                f"{when} {alarm}"
            ),
        })
    return result
