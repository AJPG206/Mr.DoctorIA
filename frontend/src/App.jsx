import React, { useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ChakraProvider, Box, Container } from '@chakra-ui/react';
import ChatbotInterface from './pages/ChatbotInterface';
import ResultsPage from './pages/ResultsPage';
import './App.css';

function App() {
  const [diagnosis, setDiagnosis] = useState(null);

  return (
    <ChakraProvider>
      <BrowserRouter>
        <Container maxW="container.md" bg="white" minH="100vh" p={0}>
          <Routes>
            <Route 
              path="/" 
              element={<ChatbotInterface onDiagnosis={setDiagnosis} />}
            />
            <Route 
              path="/results" 
              element={<ResultsPage diagnosis={diagnosis} />}
            />
          </Routes>
        </Container>
      </BrowserRouter>
    </ChakraProvider>
  );
}

export default App;
