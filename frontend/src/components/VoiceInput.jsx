import React from 'react';
import { Box, Button, Text } from '@chakra-ui/react';

// Desactivado hasta que haya un servicio de transcripción real.
// No debe enviar nunca un texto que el paciente no haya dicho.
export default function VoiceInput() {
  return (
    <Box w="100%" textAlign="center">
      <Button w="100%" size="lg" bg="white" color="#667eea" fontWeight="bold" fontSize="md" isDisabled>
        🎤 Hablar (no disponible)
      </Button>
      <Text color="white" fontSize="sm" mt={2}>
        El dictado por voz todavía no está disponible. Escribe tu respuesta.
      </Text>
    </Box>
  );
}
