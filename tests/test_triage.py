"""
Safety tests for the symptom triage: same input same output, alarm signs before
any diagnosis, and no diagnosis without enough basis.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from backend.app.services.triage import CONDITION_CODES, assess

ROOT = Path(__file__).parent.parent


def codes(result):
    return {flag["code"] for flag in result["red_flags"]}


EMERGENCIES = [
    # Reported by the project owner's review
    ("dolor en el pecho y me falta el aire", "dolor_pecho"),
    ("dolor en el pecho y me falta el aire", "dificultad_respirar"),
    ("No puedo respirar", "dificultad_respirar"),
    # Breathing
    ("me cuesta mucho respirar", "dificultad_respirar"),
    ("mi hijo no puede respirar", "dificultad_respirar"),
    ("casi no puedo dormir ni respirar", "dificultad_respirar"),
    ("Siento que me ahogo", "dificultad_respirar"),
    ("tengo dificultad para respirar", "dificultad_respirar"),
    ("no puedo resprar", "dificultad_respirar"),
    ("shortness_of_breath", "dificultad_respirar"),
    ("I can't breathe", "dificultad_respirar"),
    ("tiene los labios morados", "coloracion_azulada"),
    # Heart
    ("me duele el pecho", "dolor_pecho"),
    ("ME DUELE MUCHO EL PECHO!!", "dolor_pecho"),
    ("siento una presión en el pecho", "dolor_pecho"),
    ("el pecho me aprieta", "dolor_pecho"),
    ("me duele la cabeza y el pecho", "dolor_pecho"),
    ("chest pain", "dolor_pecho"),
    # Stroke
    ("se me durmió la mitad de la cara", "posible_acv"),
    ("tiene la boca torcida", "posible_acv"),
    ("no puedo mover el brazo", "posible_acv"),
    ("de repente no puede hablar", "posible_acv"),
    ("perdí la visión de un ojo", "posible_acv"),
    # Consciousness
    ("me desmayé hace un rato", "alteracion_conciencia"),
    ("mi papá no responde", "alteracion_conciencia"),
    ("tuvo una convulsión", "alteracion_conciencia"),
    ("está muy confundido y desorientado", "alteracion_conciencia"),
    # Bleeding
    ("estoy vomitando sangre", "sangrado_grave"),
    ("toso con sangre", "sangrado_grave"),
    ("la herida no para de sangrar", "sangrado_grave"),
    # Allergy
    ("se me hinchó la cara", "reaccion_alergica_grave"),
    ("se me está cerrando la garganta", "reaccion_alergica_grave"),
    # Headache and meningitis
    ("es el peor dolor de cabeza de mi vida", "cefalea_alarma"),
    ("fiebre y el cuello rígido", "posible_meningitis"),
    ("fiebre alta y me molesta la luz", "posible_meningitis"),
    # Others
    ("tengo un dolor de estómago insoportable", "dolor_abdominal_intenso"),
    ("me golpeé la cabeza al caer", "traumatismo_grave"),
    ("tomé muchas pastillas", "intoxicacion"),
    ("me mordió una culebra", "intoxicacion"),
    ("estoy embarazada y tengo sangrado", "embarazo_alarma"),
    ("me quiero morir", "crisis_salud_mental"),
    ("he pensado en suicidarme", "crisis_salud_mental"),
]


@pytest.mark.parametrize("text,code", EMERGENCIES)
def test_alarm_signs_refer_to_emergency_without_diagnosis(text, code):
    result = assess([text])
    assert code in codes(result)
    assert result["status"] == "emergency"
    assert result["is_emergency"] is True
    assert result["triage_level"] == "emergency"
    assert result["prediction_label"] is None
    assert result["possible_conditions"] == []
    assert result["emergency_phone"] == "123"
    assert "123" in result["message"]


# Everyday wordings that an earlier version of the rules missed or could miss
EMERGENCY_WORDINGS = [
    "me falta la respiración cuando camino",
    "siento que no me llega aire a los pulmones",
    "me duele aquí en el pecho cuando respiro",
    "tengo una presión fuerte en medio del pecho",
    "me dio un dolor que va del pecho al brazo",
    "mi papá habla enredado y tiene la cara chueca",
    "se le paralizó medio cuerpo",
    "no puedo ver por un ojo desde hace una hora",
    "mi hijo se puso tieso y temblaba",
    "está como ido y no contesta",
    "perdió el conocimiento",
    "me sale mucha sangre de la nariz y no para",
    "escupo flema con sangre",
    "vomité algo como café molido",
    "la cara se me está hinchando después de una pastilla",
    "tengo ronchas y se me cierra el pecho",
    "el bebé tiene 38.5 y tiene un mes",
    "tengo mucha fiebre y no puedo mover el cuello",
    "dolor de cabeza horrible que empezó de golpe",
    "me tomé 30 acetaminofén",
    "me picó un alacrán",
    "siento ganas de matarme",
    "estoy pensando en quitarme la vida",
    "sufrí un accidente en moto",
    "me quemé toda la mano con aceite",
    "no me deja respirar el dolor",
    "respiro con mucha dificultad",
    "tengo el pecho apretado",
    "siento un peso en el pecho",
    "me duele el brazo izquierdo y sudo frio",
    "dolor en el lado izquierdo del pecho",
    "me duele muy fuerte el pecho",
    "dolor pecho",
    "dolor: en el pecho",
    "mi mamá se desmayó",
    "mi esposo está inconsciente",
    "le está dando un ataque epiléptico",
    "no siento el lado derecho del cuerpo",
    "no siento la mitad de la cara",
    "no puedo levantarme, se me fue la fuerza en las piernas",
    "veo doble de repente",
    "sangre en el vómito",
    "orino sangre y me desmaye",
    "me tragué una pila",
    "me corté las venas",
    "ya no quiero vivir",
    "quiero acabar con todo",
    "no aguanto el dolor de cabeza, es el mas fuerte que he tenido",
    "me falta el ayre",
    "me aogo",
    "no puedo respirarr",
    "fiebre de 40 y convulsiones",
    "mi bebe de 3 meses tiene calentura",
    "tengo la lengua hinchada",
    "se le puso la piel morada",
    "perdi mucha sangre",
    "me quiero matar",
    "mi hijo se tomó un frasco de pastillas",
    "Sin poder respirar",
    "no logro tomar aire",
    "me quedo sin aire",
    "respiración agitada, me sofoco",
    "siento que me muero",
    "dolor torácico",
    "chest hurts",
    "I cannot breathe",
    "trouble breathing",
    "no puedo parar de sangrar",
    "me está dando un infarto",
    "no tengo fiebre, tengo dolor en el pecho",
    "no tengo sino dolor en el pecho",
    "no solo dolor en el pecho",
    "un dolor en el pecho no me deja dormir",
    "me aprieta el corazón",
    "siento que se me sale el corazón y me falta aire",
    "no me pasa el aire",
    "estoy respirando muy rápido",
    "mi abuela no puede hablar bien",
    "se le fue la boca de lado",
    "tengo el brazo dormido y no lo puedo levantar",
    "se cayó y no despierta",
    "le dio un derrame",
    "boto sangre por la boca",
    "hago popó negro",
    "me salió sangre al toser",
    "tengo mucho sangrado",
    "se me cerró la garganta después de comer maní",
    "picadura de abeja y se me hinchó todo",
    "bebí límpido",
    "mi niña de 20 días tiene fiebre",
    "fiebre, vómito y no puede doblar la nuca",
    "dolor en la boca del estómago insoportable",
    "no soporto el dolor de barriga",
    "pienso en hacerme daño",
    "no le encuentro sentido a vivir",
    "me duele pecho y espalda",
    "opresión torácica",
    "my chest feels tight",
    "mi bebé está morado",
    "me desvanecí",
    "tengo 8 meses de embarazo y estoy sangrando",
    "vomito con sangre",
]


@pytest.mark.parametrize("text", EMERGENCY_WORDINGS)
def test_everyday_wordings_refer_to_emergency(text):
    assert assess([text])["status"] == "emergency"


def test_alarm_sign_wins_over_a_clear_symptom_pattern():
    result = assess(["diarrea", "vómito", "dolor en el pecho"])
    assert result["status"] == "emergency"
    assert result["prediction_label"] is None


def test_suicide_risk_points_to_the_crisis_line():
    assert "106" in assess(["quiero quitarme la vida"])["message"]


@pytest.mark.parametrize("text", [
    "no tengo dolor en el pecho, solo estornudos",
    "tos sin dolor en el pecho",
    "me duele la garganta, no me falta el aire",
    "no tengo fiebre ni dolor en el pecho",
    "no puedo respirar bien por la nariz",
    "dolor de garganta y flema en el pecho",
    "Me duele la cabeza",
    "estos días me siento cansado",
    "",
    "me duele al orinar",
    "mareo leve",
    "dolor de cabeza leve desde ayer",
    "nada de fiebre, solo tos",
    "me tomé 500 mg de acetaminofén",
    "mi papá tiene 40 años y tos",
    "me tomé un vaso de agua",
    "tengo tos y estornudos",
    "estoy cansado y sin fuerzas",
    "me pica la piel y tengo ronchas",
    "tengo gases",
    "me duele una muela",
    "quiero mejorar pronto",
    "me muero de sueño",
    "tos con flema y mocos",
    "dolor de cabeza y náuseas",
    "me arde el estomago",
    "me duelen las piernas",
    "tengo la cara roja",
    "no me he desmayado",
    "no tengo convulsiones ni confusión",
    "no he vomitado sangre",
    "no hay sangre en las heces",
    "me caí y me duele la rodilla",
    "Hola",
    "tengo diarrea y dolor de estómago",
    "no tengo dificultad para respirar",
    "no siento presión en el pecho",
    "respiro bien",
    "tos seca",
    "me golpee la rodilla",
    "los ojos hinchados por alergia",
    "tos sin flema",
    "no tengo pecho apretado",
    "me quedé dormido",
    "me cansé de estudiar",
    "se me tapó la nariz y no puedo respirar por la nariz",
    "tengo un ojo rojo",
    "me corté el dedo",
    "pérdida de apetito",
    "dolor de espalda",
    "estoy resfriado",
    "me siento mal",
    "tengo la presión alta",
    "no me duele el pecho ni me falta el aire",
    "me duele la mano",
])
def test_negated_or_mild_symptoms_are_not_emergencies(text):
    assert assess([text])["status"] != "emergency"


@pytest.mark.parametrize("text", [
    "no tengo dolor en el pecho pero no puedo respirar",
    "no tengo tos. Me duele el pecho",
    "no es la primera vez que me duele el pecho",
    "no se me quita el dolor en el pecho",
])
def test_negation_only_covers_what_it_denies(text):
    assert assess([text])["status"] == "emergency"


@pytest.mark.parametrize("symptoms", [
    ["Me duele la cabeza"],
    ["Tengo fiebre"],
    ["Me duele el estómago"],
    ["dolor"],
    ["estos días me siento cansado"],
    ["me duele la rodilla"],
    ["Otro síntoma"],
    ["asdfgh"],
    [""],
    [],
])
def test_without_enough_basis_it_says_so(symptoms):
    result = assess(symptoms)
    assert result["status"] == "insufficient_information"
    assert result["prediction_label"] is None
    assert result["prediction"] is None
    assert result["requires_review"] is True
    # Never reassure without grounds, and always say when to seek urgent care
    assert result["triage_level"] != "routine"
    assert "123" in result["message"]


@pytest.mark.parametrize("symptoms,expected", [
    (["dolor de cabeza", "náuseas", "me molesta la luz"], "Migraña"),
    (["severe headache", "light sensitivity"], "Migraña"),
    (["runny nose", "nasal congestion", "sneezing"], "Resfriado Común"),
    (["fever", "cough", "body aches", "chills"], "Influenza (Gripe)"),
    (["tos con flema"], "Bronquitis"),
    (["fiebre", "tos con flema"], "Neumonía"),
    (["sore throat", "difficulty swallowing"], "Faringitis"),
    (["ear pain", "hearing loss"], "Otitis Media"),
    (["nausea", "vomiting", "diarrhea", "stomach pain"], "Gastroenteritis"),
    (["picazón y ronchas"], "Alergia"),
    (["asthma", "wheezing"], "Asma"),
])
def test_consistent_patterns_give_an_orientation(symptoms, expected):
    result = assess(symptoms)
    assert result["status"] == "orientation"
    assert result["prediction_label"] == expected
    assert result["prediction"] == CONDITION_CODES[expected]
    assert result["requires_review"] is True


def test_denied_symptoms_do_not_count():
    assert assess(["tos con flema, sin fiebre"])["prediction_label"] == "Bronquitis"


@pytest.mark.parametrize("symptoms", [["me duele la cabeza"], ["No puedo respirar"], ["fiebre y tos"]])
def test_confidence_is_never_invented(symptoms):
    result = assess(symptoms)
    assert result["confidence"] is None
    assert result["confidence_percentage"] is None


def test_severity_changes_the_result():
    levels = [assess(["me duele la cabeza"], severity=s)["triage_level"] for s in (3, 7, 10)]
    assert levels == ["undetermined", "urgent", "emergency"]


def test_age_changes_the_result():
    levels = [assess(["tengo fiebre"], age=a)["triage_level"] for a in (0, 3, 30, 80)]
    assert levels == ["emergency", "urgent", "undetermined", "urgent"]


def test_baby_age_in_the_text_counts():
    assert assess(["mi bebé de 2 meses tiene fiebre"])["status"] == "emergency"


def test_unknown_age_is_not_treated_as_a_baby():
    assert assess(["tengo fiebre"], age=None)["triage_level"] == "undetermined"


def test_long_fever_and_possible_dengue_are_urgent():
    assert assess(["tengo fiebre"], duration_days=4)["triage_level"] == "urgent"
    assert assess(["tengo fiebre hace 4 días"])["triage_level"] == "urgent"
    dengue = assess(["fiebre y dolor detrás de los ojos"])
    assert dengue["triage_level"] == "urgent"
    assert any("dengue" in reason for reason in dengue["reasons"])


def test_pneumonia_and_asthma_are_at_least_urgent():
    assert assess(["fiebre", "tos con flema"])["triage_level"] == "urgent"
    assert assess(["asma", "silbidos al respirar"])["triage_level"] == "urgent"


@pytest.mark.parametrize("symptoms", [
    ["Me duele la cabeza"],
    ["dolor en el pecho y me falta el aire"],
    ["No puedo respirar"],
    ["fiebre", "tos", "dolor de garganta", "escalofríos"],
])
def test_same_input_same_result(symptoms):
    first = assess(symptoms, age=40, severity=5)
    assert all(assess(symptoms, age=40, severity=5) == first for _ in range(50))
    assert assess(list(reversed(symptoms)), age=40, severity=5) == first


def test_same_result_in_another_process():
    """Set and hash ordering changes between processes; the result must not"""
    script = (
        "import json; from backend.app.services.triage import assess;"
        "print(json.dumps(assess(['fiebre', 'tos con flema', 'dolor en el pecho', 'me ahogo']), sort_keys=True))"
    )
    outputs = {
        subprocess.run(
            [sys.executable, "-c", script], cwd=ROOT, check=True, capture_output=True, text=True,
            env={**os.environ, "PYTHONHASHSEED": seed, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8",
        ).stdout
        for seed in ("0", "1", "2")
    }
    assert len(outputs) == 1
