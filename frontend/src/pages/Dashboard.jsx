import React from 'react';
import { Box, Container, Typography, Button } from '@mui/material';

export default function Dashboard() {
  return (
    <Container maxWidth="lg" sx={{ py: 5 }}>
      <Box sx={{ textAlign: 'center' }}>
        <Typography variant="h2" component="h1" gutterBottom>
          Welcome to Mr.DoctorIA
        </Typography>
        <Typography variant="h6" color="textSecondary" paragraph>
          AI-powered Healthcare Automation System
        </Typography>
        <Box sx={{ mt: 4 }}>
          <Button variant="contained" size="large" sx={{ mr: 2 }}>
            View Patients
          </Button>
          <Button variant="outlined" size="large">
            New Prediction
          </Button>
        </Box>
      </Box>
    </Container>
  );
}
