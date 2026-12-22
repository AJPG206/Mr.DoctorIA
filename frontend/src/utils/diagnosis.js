// Interpretación de la respuesta del servidor para el chat y los resultados

export const URGENCY = {
  EMERGENCY: 'emergency',
  URGENT: 'urgent',
  CONSULT: 'consult',
  WATCH: 'watch',
};

// Urgencia propia de cada diagnóstico. Los que no aparecen aquí piden consulta.
const DIAGNOSIS_URGENCY = {
  'Migraña': URGENCY.WATCH,
  'Resfriado Común': URGENCY.WATCH,
  'Influenza (Gripe)': URGENCY.WATCH,
  'Bronquitis': URGENCY.WATCH,
  'Neumonía': URGENCY.URGENT,
  'Faringitis': URGENCY.WATCH,
  'Otitis Media': URGENCY.WATCH,
  'Gastroenteritis': URGENCY.WATCH,
  'Alergia': URGENCY.WATCH,
  'Asma': URGENCY.CONSULT,
};

// De menor a mayor
const URGENCY_ORDER = [URGENCY.WATCH, URGENCY.CONSULT, URGENCY.URGENT, URGENCY.EMERGENCY];

// Nivel mínimo según el `triage_level` del servidor, cuando lo envía
const TRIAGE_URGENCY = {
  emergency: URGENCY.EMERGENCY,
  urgent: URGENCY.CONSULT,
  routine: URGENCY.WATCH,
};

// Gravedad (1-10) indicada por el paciente a partir de la cual se pide consulta
const HIGH_SEVERITY = 8;

const isNumber = (value) => typeof value === 'number' && Number.isFinite(value);

// El servidor envía `confidence` (0-1) y `confidence_percentage` (0-100)
function getConfidencePercentage({ confidence, confidence_percentage: percentage }) {
  if (isNumber(percentage)) return percentage;
  if (isNumber(confidence)) return confidence * 100;
  return null;
}

export function toDiagnosis(apiResult, severity) {
  return {
    diagnosis: apiResult.prediction_label || null,
    confidencePercentage: getConfidencePercentage(apiResult),
    severity,
    triageLevel: apiResult.is_emergency ? 'emergency' : apiResult.triage_level || null,
    title: apiResult.title || null,
    message: apiResult.message || null,
    redFlags: (apiResult.red_flags || []).map((flag) => flag.message),
    disclaimer: apiResult.disclaimer || null,
  };
}

export function formatConfidence(percentage) {
  if (!isNumber(percentage)) return null;
  return `${percentage.toLocaleString('es', { maximumFractionDigits: 2 })} %`;
}

// La confianza del modelo no indica gravedad, así que no interviene aquí
// Se usa el nivel más alto entre el diagnóstico, el paciente y el servidor.
export function getUrgency({ diagnosis, severity, triageLevel }) {
  const levels = [
    DIAGNOSIS_URGENCY[diagnosis] || URGENCY.CONSULT,
    severity >= HIGH_SEVERITY ? URGENCY.CONSULT : URGENCY.WATCH,
    TRIAGE_URGENCY[triageLevel] || URGENCY.WATCH,
  ];
  return URGENCY_ORDER[Math.max(...levels.map((level) => URGENCY_ORDER.indexOf(level)))];
}

function parseInRange(text, min, max) {
  const match = text.match(/-?\d+/);
  const value = match ? Number(match[0]) : NaN;
  return value >= min && value <= max ? value : null;
}

// «2 meses» es menos de un año, no 2 años
export const parseAge = (text) =>
  /\d+\s*(d[ií]as?|semanas?|mes(es)?)\b/i.test(text) ? 0 : parseInRange(text, 0, 120);
export const parseSeverity = (text) => parseInRange(text, 1, 10);
