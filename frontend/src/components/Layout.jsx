import React from 'react';
import { AppBar, Toolbar, Typography, Container, Box } from '@mui/material';
import { Link } from 'react-router-dom';

export default function Layout({ children }) {
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Mr.DoctorIA
          </Typography>
          <Link to="/" style={{ color: 'white', marginRight: '20px', textDecoration: 'none' }}>
            Dashboard
          </Link>
          <Link to="/patients" style={{ color: 'white', textDecoration: 'none' }}>
            Patients
          </Link>
        </Toolbar>
      </AppBar>
      
      <Box component="main" sx={{ flex: 1 }}>
        <Container maxWidth="lg" sx={{ py: 3 }}>
          {children}
        </Container>
      </Box>

      <Box component="footer" sx={{ bgcolor: '#f5f5f5', py: 2, mt: 4 }}>
        <Container>
          <Typography variant="body2" color="textSecondary" align="center">
            Mr.DoctorIA © 2026 - HSIL Hackathon
          </Typography>
        </Container>
      </Box>
    </Box>
  );
}
