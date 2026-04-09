import React from 'react';
import {
  Box,
  Button,
  VStack,
  Heading,
  Text,
  List,
  ListItem,
  ListIcon,
} from '@chakra-ui/react';
import { CheckCircleIcon, WarningIcon } from '@chakra-ui/icons';
import { useNavigate } from 'react-router-dom';

// Mapeo de diagnósticos a recomendaciones médicas
const DIAGNOSIS_RECOMMENDATIONS = {
  'Migraña': {
    explanation: 'La migraña es un dolor de cabeza intenso, a menudo pulsátil, que puede durar horas o días. Puede estar acompañado de náuseas, sensibilidad a la luz o sonido.',
    recommendations: [
      'Descansa en lugar oscuro y tranquilo',
      'Toma mucha agua',
      'Evita pantallas y luces brillantes',
      'Aplica compresas frías en la frente'
    ],
    warnings: [
      'La migraña no mejora con analgésicos normales',
      'Aparece acompañada de fiebre alta',
      'Se acompaña de cambios visuales persistentes',
      'Tienes vómito severo'
    ]
  },
  'Resfriado Común': {
    explanation: 'El resfriado es una infección viral leve. Causa síntomas como congestión nasal, estornudos y dolor de garganta. Generalmente mejora en 5-7 días.',
    recommendations: [
      'Descansa y duerme lo suficiente',
      'Toma líquidos calientes (té con miel)',
      'Usa humidificador para aliviar congestión',
      'Toma vitamina C'
    ],
    warnings: [
      'Los síntomas empeoran después del 3er día',
      'Desarrollas fiebre alta (>38.5°C)',
      'Tienes dificultad para respirar',
      'El congestionamiento no mejora en 2 semanas'
    ]
  },
  'Influenza (Gripe)': {
    explanation: 'La gripe es una infección viral más severa que el resfriado. Causa fiebre, dolores corporales y fatiga. Requiere cuidado especial.',
    recommendations: [
      'Descansa en cama completamente',
      'Toma antipiréticos para la fiebre',
      'Bebe mucho líquido (agua, caldo)',
      'Evita contacto con otras personas'
    ],
    warnings: [
      'La fiebre persiste más de 5 días',
      'Tienes dificultad para respirar',
      'Dolor en el pecho',
      'Confusión o cambios de comportamiento'
    ]
  },
  'Bronquitis': {
    explanation: 'La bronquitis es la inflamación de los tubos bronquiales. Se caracteriza por tos persistente que puede durar varias semanas.',
    recommendations: [
      'Usa humidificador o respira vapor caliente',
      'Toma mucha agua y té caliente',
      'Evita irritantes como humo',
      'Descansa adecuadamente'
    ],
    warnings: [
      'La tos no mejora en 3 semanas',
      'Expulsas sangre con la tos',
      'Tienes dolor en el pecho',
      'Desarrollas fiebre alta'
    ]
  },
  'Neumonía': {
    explanation: 'La neumonía es una infección seria de los pulmones que requiere atención médica inmediata. Causa fiebre, tos y dificultad para respirar.',
    recommendations: [
      'BUSCA ATENCIÓN MÉDICA INMEDIATAMENTE',
      'Descansa en cama',
      'Mantente hidratado',
      'Toma antibióticos prescritos por médico'
    ],
    warnings: [
      'Tienes dificultad para respirar',
      'Dolor en el pecho',
      'Fiebre alta persistente',
      'Cambios en el color de las mucosas'
    ]
  },
  'Faringitis': {
    explanation: 'La faringitis es la inflamación de la garganta, generalmente causada por un virus o bacteria. Causa dolor y dificultad al tragar.',
    recommendations: [
      'Garganta con agua tibia y sal',
      'Toma bebidas calientes',
      'Chupa caramelos sin azúcar',
      'Descansa la voz'
    ],
    warnings: [
      'Tienes fiebre muy alta (>39°C)',
      'Dificultad para tragar saliva',
      'Tienes dificultad para respirar',
      'Aparecen manchas blancas en garganta'
    ]
  },
  'Otitis Media': {
    explanation: 'La otitis media es la inflamación del oído medio, común después de un resfriado. Causa dolor de oído y a veces pérdida de audición temporaria.',
    recommendations: [
      'Aplica calor en el área del oído',
      'Toma analgésicos para el dolor',
      'Evita mojar el oído',
      'Descansa adecuadamente'
    ],
    warnings: [
      'El dolor es muy severo',
      'Hay secreción del oído',
      'Tienes fiebre alta',
      'Hay pérdida de audición severa'
    ]
  },
  'Gastroenteritis': {
    explanation: 'Gastroenteritis es la inflamación del estómago e intestinos. Causa diarrea, vómito y malestar abdominal. Generalmente es causada por virus o bacteria.',
    recommendations: [
      'Bebe pequeños sorbos de agua frecuentemente',
      'Come alimentos blandos (arroz, plátano)',
      'Evita productos lácteos y grasas',
      'Descansa en cama'
    ],
    warnings: [
      'Tienes deshidratación severa',
      'Hay sangre en las heces',
      'Dolor abdominal severo',
      'Fiebre muy alta (>39°C)'
    ]
  },
  'Alergia': {
    explanation: 'Las alergias son reacciones del sistema inmune a sustancias específicas. Pueden causar picazón, inflamación y síntomas respiratorios.',
    recommendations: [
      'Identifica y evita el alérgeno',
      'Toma antihistamínicos',
      'Lava ropa frecuentemente',
      'Mantén espacios limpios'
    ],
    warnings: [
      'Tienes hinchazón en cara o garganta',
      'Dificultad para respirar',
      'Presión arterial muy baja',
      'Síntomas de reacción anafiláctica'
    ]
  },
  'Asma': {
    explanation: 'El asma es una enfermedad crónica que afecta las vías respiratorias. Causa dificultad para respirar, sibilancias y opresión en el pecho.',
    recommendations: [
      'Usa tu inhalador de rescate según lo prescrito',
      'Evita factores desencadenantes',
      'Mantén medicamentos a mano',
      'Monitorea la función pulmonar'
    ],
    warnings: [
      'Dificultad severa para respirar',
      'Labios o dedos azulados',
      'Sibilancias que no mejoran con inhalador',
      'Confusión o cambios de comportamiento'
    ]
  }
};

export default function ResultsPage({ diagnosis }) {
  const navigate = useNavigate();

  if (!diagnosis) {
    return (
      <Box bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" minH="100vh" p={4}>
        <Text color="white">Cargando resultado...</Text>
      </Box>
    );
  }

  const diagnosisName = diagnosis.diagnosis || 'Resultado';
  const recommendations = DIAGNOSIS_RECOMMENDATIONS[diagnosisName] || {
    explanation: diagnosis.explanation || 'Este síntoma requiere evaluación médica.',
    recommendations: ['Consulta con un profesional médico'],
    warnings: ['Busca atención médica si los síntomas empeoran']
  };

  const isSevere = diagnosis.confidence > 0.8;

  return (
    <Box bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" minH="100vh" p={4}>
      <VStack spacing={6} align="stretch" pb={8}>
        {/* Result Card */}
        <Box bg="white" borderRadius="lg" p={6} boxShadow="lg" mt={4}>
          <Heading size="lg" mb={4} color="#667eea">
            💊 {diagnosisName}
          </Heading>

          <Box bg="#f9f9f9" p={4} borderRadius="md" mb={4}>
            <Text fontSize="md" mb={2}>
              <strong>Confianza:</strong> {Math.round((diagnosis.confidence || diagnosis.confidence_percentage || 0))}%
            </Text>
            <Text 
              fontSize="md" 
              color={isSevere ? 'red.600' : 'green.600'} 
              fontWeight="bold"
            >
              {isSevere ? '⚠️ Requiere atención' : '✅ Probablemente manejable'}
            </Text>
          </Box>

          {/* Simple Explanation */}
          <Box bg="#fffbea" p={4} borderRadius="md" mb={4}>
            <Text fontSize="md" fontWeight="bold" mb={2}>¿Qué es esto?</Text>
            <Text fontSize="sm" lineHeight="1.8">
              {recommendations.explanation}
            </Text>
          </Box>

          {/* What to Do */}
          <Box bg="#f0f9ff" p={4} borderRadius="md" mb={4}>
            <Text fontSize="md" fontWeight="bold" mb={3}>¿Qué debo hacer?</Text>
            <List spacing={2}>
              {recommendations.recommendations.map((rec, idx) => (
                <ListItem fontSize="sm" key={idx}>
                  <ListIcon as={CheckCircleIcon} color="green.500" />
                  {rec}
                </ListItem>
              ))}
            </List>
          </Box>

          {/* When to See Doctor */}
          {(isSevere || diagnosisName === 'Neumonía') && (
            <Box bg="#fee" p={4} borderRadius="md" mb={4} borderLeftWidth={4} borderLeftColor="red.500">
              <Text fontSize="md" fontWeight="bold" mb={3} color="red.700">
                ⚠️ CONSULTA UN DOCTOR SI:
              </Text>
              <List spacing={2}>
                {recommendations.warnings.map((warning, idx) => (
                  <ListItem fontSize="sm" key={idx}>
                    <ListIcon as={WarningIcon} color="red.500" />
                    {warning}
                  </ListItem>
                ))}
              </List>
            </Box>
          )}
        </Box>

        {/* Action Buttons */}
        <VStack spacing={3} w="100%">
          <Button
            w="100%"
            size="lg"
            bg="white"
            color="#667eea"
            fontWeight="bold"
            fontSize="md"
          >
            🏥 Buscar clínicas cercanas
          </Button>
          <Button
            w="100%"
            size="lg"
            bg="white"
            color="#667eea"
            fontWeight="bold"
            fontSize="md"
          >
            ☎️ Hablar con doctor ($25k)
          </Button>
          <Button
            w="100%"
            size="lg"
            bg="rgba(255,255,255,0.2)"
            color="white"
            fontWeight="bold"
            fontSize="md"
            onClick={() => navigate('/')}
          >
            ← Nueva búsqueda
          </Button>
        </VStack>
      </VStack>
    </Box>
  );
}
