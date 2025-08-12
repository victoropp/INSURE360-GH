'use client'

import React, { useState } from 'react';
import {
  Container, Box, Typography, Tab, Tabs, Alert, Paper, Grid
} from '@mui/material';
import { DoubleEntryProvider } from '@/contexts/DoubleEntryContext';
import JournalEntry from '@/components/JournalEntry';
import BalancedTrialBalance from '@/components/BalancedTrialBalance';
import GeneralLedger from '@/components/GeneralLedger';
import { CheckCircle, Book, PostAdd, AccountBalance } from '@mui/icons-material';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div hidden={value !== index} {...other}>
      {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
    </div>
  );
}

function DoubleEntryAccounting() {
  const [tabValue, setTabValue] = useState(0);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
        <AccountBalance sx={{ mr: 2, fontSize: 40 }} />
        Double-Entry Accounting System
      </Typography>
      
      <Alert severity="success" icon={<CheckCircle />} sx={{ mb: 3 }}>
        <Typography variant="subtitle1" fontWeight="bold">
          Balance Guarantee Active
        </Typography>
        <Typography variant="body2">
          This system enforces double-entry bookkeeping principles. Every transaction must balance 
          (total debits = total credits) before it can be posted. The Trial Balance will always remain 
          balanced as only validated journal entries affect account balances.
        </Typography>
      </Alert>

      <Paper sx={{ mb: 3 }}>
        <Tabs 
          value={tabValue} 
          onChange={handleTabChange}
          variant="fullWidth"
          sx={{ borderBottom: 1, borderColor: 'divider' }}
        >
          <Tab 
            label="Journal Entry" 
            icon={<PostAdd />} 
            iconPosition="start"
          />
          <Tab 
            label="Trial Balance" 
            icon={<AccountBalance />} 
            iconPosition="start"
          />
          <Tab 
            label="General Ledger" 
            icon={<Book />} 
            iconPosition="start"
          />
        </Tabs>
      </Paper>

      <TabPanel value={tabValue} index={0}>
        <JournalEntry />
      </TabPanel>

      <TabPanel value={tabValue} index={1}>
        <BalancedTrialBalance />
      </TabPanel>

      <TabPanel value={tabValue} index={2}>
        <GeneralLedger />
      </TabPanel>

      {/* System Rules */}
      <Paper sx={{ mt: 3, p: 2, bgcolor: 'grey.50' }}>
        <Typography variant="h6" gutterBottom>
          System Rules & Controls
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <Typography variant="subtitle2" fontWeight="bold" color="primary">
              1. Balance Requirement
            </Typography>
            <Typography variant="body2">
              Every journal entry must have equal debits and credits before posting
            </Typography>
          </Grid>
          <Grid item xs={12} md={4}>
            <Typography variant="subtitle2" fontWeight="bold" color="primary">
              2. Posting Control
            </Typography>
            <Typography variant="body2">
              Only posted entries affect account balances and appear in Trial Balance
            </Typography>
          </Grid>
          <Grid item xs={12} md={4}>
            <Typography variant="subtitle2" fontWeight="bold" color="primary">
              3. Audit Trail
            </Typography>
            <Typography variant="body2">
              All transactions are tracked with timestamps and cannot be deleted after posting
            </Typography>
          </Grid>
        </Grid>
      </Paper>
    </Container>
  );
}

export default function DoubleEntryPage() {
  return (
    <DoubleEntryProvider>
      <DoubleEntryAccounting />
    </DoubleEntryProvider>
  );
}