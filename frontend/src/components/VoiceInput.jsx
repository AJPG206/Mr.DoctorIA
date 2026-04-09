import React, { useRef, useState } from 'react';
import { Button, HStack, Text, Spinner, useToast, Box } from '@chakra-ui/react';

export default function VoiceInput({ onResult }) {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const mediaRecorder = useRef(null);
  const audioChunks = useRef([]);
  const toast = useToast();

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      
      recorder.ondataavailable = (event) => {
        audioChunks.current.push(event.data);
      };

      recorder.onstop = async () => {
        setIsProcessing(true);
        const blob = new Blob(audioChunks.current, { type: 'audio/wav' });
        audioChunks.current = [];

        try {
          // Mock transcription - en producción iría a Google Speech-to-Text
          const mockTranscription = 'Me duele la cabeza hace dos días';
          onResult(mockTranscription);
          setIsProcessing(false);
        } catch (error) {
          toast({ 
            title: 'Error', 
            description: 'No pude procesar el audio', 
            status: 'error',
            duration: 3,
            isClosable: true
          });
          setIsProcessing(false);
        }
      };

      mediaRecorder.current = recorder;
      recorder.start();
      setIsRecording(true);

      // Stop after 30 seconds automáticamente
      setTimeout(() => {
        if (recorder.state !== 'inactive') {
          recorder.stop();
          stream.getTracks().forEach(track => track.stop());
          setIsRecording(false);
        }
      }, 30000);
    } catch (error) {
      toast({ 
        title: 'Error', 
        description: 'No puedo acceder al micrófono', 
        status: 'error',
        duration: 3,
        isClosable: true
      });
    }
  };

  const stopRecording = () => {
    if (mediaRecorder.current && mediaRecorder.current.state === 'recording') {
      mediaRecorder.current.stop();
      setIsRecording(false);
    }
  };

  return (
    <Box w="100%">
      {isRecording ? (
        <HStack w="100%" spacing={3} justify="center" bg="rgba(255,255,255,0.2)" p={3} borderRadius="lg">
          <Spinner color="white" size="lg" />
          <Text color="white" fontWeight="bold" fontSize="md">🎤 Escuchando (máx 30s)...</Text>
          <Button
            colorScheme="red"
            size="sm"
            onClick={stopRecording}
            fontWeight="bold"
          >
            Detener
          </Button>
        </HStack>
      ) : isProcessing ? (
        <HStack w="100%" spacing={3} justify="center" bg="rgba(255,255,255,0.2)" p={3} borderRadius="lg">
          <Spinner color="white" size="lg" />
          <Text color="white" fontWeight="bold" fontSize="md">Procesando audio...</Text>
        </HStack>
      ) : (
        <Button
          w="100%"
          size="lg"
          bg="white"
          color="#667eea"
          fontWeight="bold"
          fontSize="md"
          onClick={startRecording}
          _hover={{ bg: '#f0f0f0' }}
        >
          🎤 Presiona para hablar
        </Button>
      )}
    </Box>
  );
}
