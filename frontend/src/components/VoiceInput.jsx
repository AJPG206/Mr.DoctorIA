import React, { useEffect, useRef, useState } from 'react';
import { Box, Button, HStack, Spinner, Text } from '@chakra-ui/react';
import { transcriptionService } from '../services/api';

const MAX_RECORDING_MS = 30000;

// Graba la voz y entrega el texto transcrito por el servidor.
// El paciente lo revisa antes de enviarlo; si algo falla, no se entrega ningún texto.
export default function VoiceInput({ onResult, isDisabled }) {
  const [status, setStatus] = useState('idle'); // idle | recording | processing
  const [error, setError] = useState('');
  const recorderRef = useRef(null);
  const timerRef = useRef(null);
  const isMounted = useRef(true);

  const releaseMicrophone = () => {
    clearTimeout(timerRef.current);
    recorderRef.current?.stream.getTracks().forEach((track) => track.stop());
  };

  useEffect(() => {
    isMounted.current = true;
    return () => {
      isMounted.current = false;
      releaseMicrophone();
    };
  }, []);

  const transcribe = async (audio) => {
    setStatus('processing');
    try {
      const { data } = await transcriptionService.create(audio);
      if (!isMounted.current) return;
      if (data.text) {
        onResult(data.text);
      } else {
        setError('No escuché ninguna voz. Inténtalo de nuevo o escribe tu respuesta.');
      }
    } catch {
      if (isMounted.current) {
        setError('No pude convertir tu voz en texto. Escribe tu respuesta.');
      }
    } finally {
      if (isMounted.current) setStatus('idle');
    }
  };

  const stopRecording = () => {
    if (recorderRef.current?.state === 'recording') recorderRef.current.stop();
  };

  const startRecording = async () => {
    setError('');
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (!isMounted.current) {
        stream.getTracks().forEach((track) => track.stop());
        return;
      }
      const recorder = new MediaRecorder(stream);
      const chunks = [];
      recorder.ondataavailable = (event) => chunks.push(event.data);
      recorder.onstop = () => {
        releaseMicrophone();
        if (isMounted.current) transcribe(new Blob(chunks, { type: recorder.mimeType }));
      };

      recorderRef.current = recorder;
      recorder.start();
      setStatus('recording');
      timerRef.current = setTimeout(stopRecording, MAX_RECORDING_MS);
    } catch {
      setError('No puedo acceder al micrófono. Revisa el permiso o escribe tu respuesta.');
    }
  };

  if (status !== 'idle') {
    const isRecording = status === 'recording';
    return (
      <HStack w="100%" spacing={3} justify="center" bg="rgba(255,255,255,0.2)" p={3} borderRadius="lg">
        <Spinner color="white" size="lg" />
        <Text color="white" fontWeight="bold" fontSize="md">
          {isRecording ? '🎤 Escuchando (máx 30s)...' : 'Convirtiendo tu voz en texto...'}
        </Text>
        {isRecording && (
          <Button colorScheme="red" size="sm" fontWeight="bold" onClick={stopRecording}>
            Detener
          </Button>
        )}
      </HStack>
    );
  }

  return (
    <Box w="100%" textAlign="center">
      <Button
        w="100%"
        size="lg"
        bg="white"
        color="#667eea"
        fontWeight="bold"
        fontSize="md"
        onClick={startRecording}
        isDisabled={isDisabled}
        _hover={{ bg: '#f0f0f0' }}
      >
        🎤 Presiona para hablar
      </Button>
      {error && (
        <Text color="white" fontSize="sm" mt={2} role="alert">{error}</Text>
      )}
    </Box>
  );
}
