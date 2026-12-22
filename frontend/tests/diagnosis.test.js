import test from 'node:test';
import assert from 'node:assert/strict';
import {
  URGENCY,
  formatConfidence,
  getUrgency,
  parseAge,
  parseSeverity,
  toDiagnosis,
} from '../src/utils/diagnosis.js';

test('la confianza mostrada es la que devuelve el servidor', () => {
  const show = (response) => formatConfidence(toDiagnosis(response, 5).confidencePercentage);

  assert.equal(show({ confidence: 0.71, confidence_percentage: 71.0 }), '71 %');
  assert.equal(show({ confidence: 0.694, confidence_percentage: 69.4 }), '69,4 %');
  assert.equal(show({ confidence: 0.71 }), '71 %');
  assert.equal(show({ confidence: 0, confidence_percentage: 0 }), '0 %');
  assert.equal(show({ confidence: 1 }), '100 %');
});

test('no se inventan diagnóstico ni confianza si el servidor no los envía', () => {
  const result = toDiagnosis({ prediction_label: null, confidence: null }, 5);

  assert.equal(result.diagnosis, null);
  assert.equal(formatConfidence(result.confidencePercentage), null);
  assert.equal(getUrgency(result), URGENCY.CONSULT);
});

test('la neumonía siempre es urgente, sea cual sea la confianza', () => {
  for (const confidence of [0.1, 0.71, 0.95]) {
    const result = toDiagnosis({ prediction_label: 'Neumonía', confidence }, 1);
    assert.equal(getUrgency(result), URGENCY.URGENT);
  }
});

test('la urgencia depende de la gravedad indicada, no de la confianza', () => {
  const urgency = (severity, confidence) =>
    getUrgency(toDiagnosis({ prediction_label: 'Migraña', confidence }, severity));

  assert.equal(urgency(3, 0.95), URGENCY.WATCH);
  assert.equal(urgency(7, 0.66), URGENCY.WATCH);
  assert.equal(urgency(8, 0.66), URGENCY.CONSULT);
  assert.equal(urgency(10, 0.66), URGENCY.CONSULT);
});

test('un diagnóstico desconocido pide consultar a un médico', () => {
  const result = toDiagnosis({ prediction_label: 'Otra cosa', confidence: 0.9 }, 2);
  assert.equal(getUrgency(result), URGENCY.CONSULT);
});

test('el nivel del servidor puede subir la urgencia, nunca bajarla', () => {
  const urgency = (response, severity = 3) => getUrgency(toDiagnosis(response, severity));

  assert.equal(
    urgency({ is_emergency: true, triage_level: 'emergency', prediction_label: null }),
    URGENCY.EMERGENCY
  );
  assert.equal(urgency({ triage_level: 'urgent', prediction_label: 'Migraña' }), URGENCY.CONSULT);
  assert.equal(urgency({ triage_level: 'routine', prediction_label: 'Migraña' }), URGENCY.WATCH);
  assert.equal(urgency({ triage_level: 'routine', prediction_label: 'Migraña' }, 9), URGENCY.CONSULT);
  assert.equal(urgency({ triage_level: 'routine', prediction_label: 'Neumonía' }), URGENCY.URGENT);
});

test('sin base suficiente se pide consulta, no se tranquiliza', () => {
  const result = toDiagnosis({ triage_level: 'undetermined', prediction_label: null }, 2);
  assert.equal(getUrgency(result), URGENCY.CONSULT);
});

test('la edad y la gravedad solo aceptan números válidos', () => {
  assert.equal(parseAge('25'), 25);
  assert.equal(parseAge('tengo 40 años'), 40);
  assert.equal(parseAge('0'), 0);
  assert.equal(parseAge('2 meses'), 0);
  assert.equal(parseAge('no sé'), null);
  assert.equal(parseAge('200'), null);
  assert.equal(parseSeverity('8'), 8);
  assert.equal(parseSeverity('8/10'), 8);
  assert.equal(parseSeverity('mucho'), null);
  assert.equal(parseSeverity('0'), null);
  assert.equal(parseSeverity('11'), null);
  assert.equal(parseSeverity('-5'), null);
});
