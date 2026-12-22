import React, { useState } from 'react';
import {
  Box,
  Button,
  VStack,
  HStack,
  Text,
  Heading,
  useToast,
  Input,
  Spinner,
} from '@chakra-ui/react';
import { useNavigate } from 'react-router-dom';
import VoiceInput from '../components/VoiceInput';
import axios from 'axios';
import { parseAge, parseSeverity, toDiagnosis } from '../utils/diagnosis';

const CONVERSATION_STEPS = {
  INICIO: 'inicio',
  SINTOMAS: 'sintomas',
  EDAD: 'edad',
  SEVERIDAD: 'severidad',
  RESULTADO: 'resultado',
};

export default function ChatbotInterface({ onDiagnosis }) {
  const [step, setStep] = useState(CONVERSATION_STEPS.INICIO);
  const [patientData, setPatientData] = useState({});
  const [messages, setMessages] = useState([
    { type: 'bot', text: '👋 Hola! ¿Cómo estás hoy?' }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const toast = useToast();
  const navigate = useNavigate();

  const askForSymptom = () => {
    setMessages(prev => [...prev, {
      type: 'bot',
      text: '✍️ Cuéntame con tus palabras qué síntoma tienes.'
    }]);
    setStep(CONVERSATION_STEPS.SINTOMAS);
  };

  // El texto dictado se deja en el campo para que el paciente lo revise y lo envíe
  const handleTranscription = (text) => {
    if (step === CONVERSATION_STEPS.INICIO) askForSymptom();
    setInputValue(text);
  };

  const handleResponse = async (input) => {
    if (!input.trim()) return;

    setMessages(prev => [...prev, { type: 'user', text: input }]);
    setInputValue('');

    try {
      switch (step) {
        case CONVERSATION_STEPS.INICIO:
        case CONVERSATION_STEPS.SINTOMAS:
          setPatientData(prev => ({
            ...prev,
            symptom_description: input
          }));
          setMessages(prev => [...prev, {
            type: 'bot',
            text: '🙋 ¿Cuántos años tienes? (ejemplo: 25)'
          }]);
          setStep(CONVERSATION_STEPS.EDAD);
          break;

        case CONVERSATION_STEPS.EDAD:
          const age = parseAge(input);
          if (age === null) {
            setMessages(prev => [...prev, {
              type: 'bot',
              text: 'No entendí la edad. Escribe un número entre 0 y 120.'
            }]);
            break;
          }
          setPatientData(prev => ({ ...prev, age }));
          setMessages(prev => [...prev, {
            type: 'bot',
            text: '📊 ¿Qué tanta gravedad? (1=leve, 10=muy grave)'
          }]);
          setStep(CONVERSATION_STEPS.SEVERIDAD);
          break;

        case CONVERSATION_STEPS.SEVERIDAD:
          const severity = parseSeverity(input);
          if (severity === null) {
            setMessages(prev => [...prev, {
              type: 'bot',
              text: 'No entendí la gravedad. Escribe un número del 1 al 10.'
            }]);
            break;
          }
          const finalData = {
            ...patientData,
            severity,
            symptoms: [patientData.symptom_description]
          };

          setIsLoading(true);
          
          try {
            // Call the real API endpoint
            const response = await axios.post(
              'http://localhost:8000/api/v1/predictions/demo',
              {
                symptoms: finalData.symptoms,
                age: finalData.age,
                gender: finalData.gender || 'M',
                severity: severity
              }
            );

            onDiagnosis(toDiagnosis(response.data, severity));
            navigate('/results');
          } catch (error) {
            console.error('Prediction error:', error);
            
            toast({ 
              title: 'Error en la predicción', 
              description: error.message || 'No se pudo conectar con el servidor',
              status: 'error',
              duration: 5000,
              isClosable: true
            });
            
            // Keep the user in the same step
            setMessages(prev => [...prev, {
              type: 'bot',
              text: '❌ Error al procesar. Por favor, intenta de nuevo. Si es una emergencia, llama al 123.'
            }]);
          } finally {
            setIsLoading(false);
          }
          break;
      }
    } catch (error) {
      toast({ 
        title: 'Error', 
        description: error.message, 
        status: 'error',
        duration: 5000,
        isClosable: true
      });
    }
  };

  return (
    <Box bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" minH="100vh" p={4}>
      <VStack spacing={4} align="stretch">
        {/* Header */}
        <Box textAlign="center" color="white" pt={4}>
          <Heading size="lg">🏥 Mr.DoctorIA</Heading>
          <Text fontSize="sm">Diagnosis inteligente, para todos</Text>
        </Box>

        {/* Chat Messages */}
        <Box
          bg="white"
          borderRadius="lg"
          p={4}
          minH="350px"
          maxH="450px"
          overflowY="auto"
          boxShadow="lg"
        >
          <VStack align="start" spacing={3}>
            {messages.map((msg, idx) => (
              <HStack
                key={idx}
                w="100%"
                justify={msg.type === 'user' ? 'flex-end' : 'flex-start'}
              >
                <Box
                  bg={msg.type === 'user' ? '#667eea' : '#f0f0f0'}
                  color={msg.type === 'user' ? 'white' : 'black'}
                  borderRadius="lg"
                  p={3}
                  maxW="80%"
                  wordBreak="break-word"
                  fontSize="md"
                >
                  <Text>{msg.text}</Text>
                </Box>
              </HStack>
            ))}
          </VStack>
        </Box>

        {/* Input Options */}
        <VStack spacing={2} w="100%">
          {step === CONVERSATION_STEPS.INICIO && (
            <VStack w="100%" spacing={2}>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                fontSize="md"
                onClick={() => handleResponse('Me duele la cabeza')}
              >
                😷 Me duele la cabeza
              </Button>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                fontSize="md"
                onClick={() => handleResponse('Tengo fiebre')}
              >
                🤒 Tengo fiebre
              </Button>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                fontSize="md"
                onClick={() => handleResponse('Me duele el estómago')}
              >
                🤢 Me duele el estómago
              </Button>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                fontSize="md"
                onClick={askForSymptom}
              >
                ✍️ Otro
              </Button>
            </VStack>
          )}

          {step !== CONVERSATION_STEPS.INICIO && (
            <HStack w="100%" spacing={2}>
              <Input
                placeholder="Tu respuesta..."
                size="lg"
                bg="white"
                fontSize="md"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={(e) => {
                  if (e.key === 'Enter' && !isLoading) {
                    handleResponse(e.target.value);
                    setInputValue('');
                  }
                }}
              />
              <Button
                size="lg"
                colorScheme="purple"
                onClick={() => {
                  handleResponse(inputValue);
                  setInputValue('');
                }}
                isDisabled={isLoading}
                isLoading={isLoading}
              >
                {isLoading ? <Spinner size="sm" /> : '➤'}
              </Button>
            </HStack>
          )}
        </VStack>

        {/* Voice Input */}
        <VoiceInput onResult={handleTranscription} isDisabled={isLoading} />
      </VStack>
    </Box>
  );
}
