'use client'

import React, { useState } from 'react';
import {
  Box, Card, CardContent, Typography, Table, TableBody, TableCell,
  TableContainer, TableHead, TableRow, Paper, Select, MenuItem,
  FormControl, InputLabel, Chip, Alert, Tab, Tabs, Grid
} from '@mui/material';
import { Book, Receipt, AccountBalanceWallet } from '@mui/icons-material';
import { useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';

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

const GeneralLedger: React.FC = () => {
  const { 
    accounts, 
    generalLedger, 
    getAccountLedger,
    journalEntries 
  } = useIntegratedAccounting();
  
  const [selectedAccount, setSelectedAccount] = useState('');
  const [tabValue, setTabValue] = useState(0);

  const handleAccountChange = (accountCode: string) => {
    setSelectedAccount(accountCode);
  };

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const accountLedger = selectedAccount ? getAccountLedger(selectedAccount) : [];
  const selectedAccountData = accounts.find(acc => acc.account_code === selectedAccount);

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" gutterBottom>
          <Book sx={{ mr: 1 }} />
          General Ledger
        </Typography>

        <Tabs value={tabValue} onChange={handleTabChange} sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
          <Tab label="Account Ledger" />
          <Tab label="All Transactions" />
          <Tab label="Journal Entries" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          {/* Account Selection */}
          <FormControl fullWidth sx={{ mb: 3 }}>
            <InputLabel>Select Account</InputLabel>
            <Select
              value={selectedAccount}
              onChange={(e) => handleAccountChange(e.target.value)}
              label="Select Account"
            >
              <MenuItem value="">
                <em>None</em>
              </MenuItem>
              {accounts.map(account => (
                <MenuItem key={account.account_code} value={account.account_code}>
                  {account.account_code} - {account.account_name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {selectedAccountData && (
            <Grid container spacing={2} sx={{ mb: 3 }}>
              <Grid item xs={12} md={3}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary">Account Type</Typography>
                  <Typography variant="h6">{selectedAccountData.account_type}</Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} md={3}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary">Normal Balance</Typography>
                  <Typography variant="h6">{selectedAccountData.normal_balance}</Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} md={3}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary">Current Balance</Typography>
                  <Typography variant="h6">
                    {Math.abs(selectedAccountData.closing_balance).toFixed(2)}
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} md={3}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="text.secondary">Transactions</Typography>
                  <Typography variant="h6">{accountLedger.length}</Typography>
                </Paper>
              </Grid>
            </Grid>
          )}

          {/* Account Ledger Table */}
          {selectedAccount ? (
            accountLedger.length > 0 ? (
              <TableContainer component={Paper} variant="outlined">
                <Table size="small">
                  <TableHead>
                    <TableRow sx={{ bgcolor: 'grey.100' }}>
                      <TableCell>Date</TableCell>
                      <TableCell>Journal Entry</TableCell>
                      <TableCell>Description</TableCell>
                      <TableCell align="right">Debit</TableCell>
                      <TableCell align="right">Credit</TableCell>
                      <TableCell align="right">Balance</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {accountLedger.map((entry) => (
                      <TableRow key={entry.id}>
                        <TableCell>{new Date(entry.entry_date).toLocaleDateString()}</TableCell>
                        <TableCell>{entry.journal_entry_id}</TableCell>
                        <TableCell>{entry.description}</TableCell>
                        <TableCell align="right">
                          {entry.debit_amount > 0 ? entry.debit_amount.toFixed(2) : '-'}
                        </TableCell>
                        <TableCell align="right">
                          {entry.credit_amount > 0 ? entry.credit_amount.toFixed(2) : '-'}
                        </TableCell>
                        <TableCell align="right" sx={{ fontWeight: 'bold' }}>
                          {entry.running_balance.toFixed(2)}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            ) : (
              <Alert severity="info">No transactions found for this account</Alert>
            )
          ) : (
            <Alert severity="info">Select an account to view its ledger</Alert>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          {/* All Transactions */}
          {generalLedger.length > 0 ? (
            <TableContainer component={Paper} variant="outlined">
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ bgcolor: 'grey.100' }}>
                    <TableCell>Date</TableCell>
                    <TableCell>Account</TableCell>
                    <TableCell>Description</TableCell>
                    <TableCell align="right">Debit</TableCell>
                    <TableCell align="right">Credit</TableCell>
                    <TableCell>Posted</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {generalLedger.slice().reverse().map((entry) => {
                    const account = accounts.find(acc => acc.account_code === entry.account_code);
                    return (
                      <TableRow key={entry.id}>
                        <TableCell>{new Date(entry.entry_date).toLocaleDateString()}</TableCell>
                        <TableCell>
                          {entry.account_code} - {account?.account_name}
                        </TableCell>
                        <TableCell>{entry.description}</TableCell>
                        <TableCell align="right">
                          {entry.debit_amount > 0 ? entry.debit_amount.toFixed(2) : '-'}
                        </TableCell>
                        <TableCell align="right">
                          {entry.credit_amount > 0 ? entry.credit_amount.toFixed(2) : '-'}
                        </TableCell>
                        <TableCell>
                          {new Date(entry.posted_date).toLocaleString()}
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          ) : (
            <Alert severity="info">No transactions posted yet</Alert>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          {/* Journal Entries */}
          {journalEntries.length > 0 ? (
            <TableContainer component={Paper} variant="outlined">
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ bgcolor: 'grey.100' }}>
                    <TableCell>Entry #</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell>Description</TableCell>
                    <TableCell>Reference</TableCell>
                    <TableCell align="right">Total Amount</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Balanced</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {journalEntries.slice().reverse().map((entry) => (
                    <TableRow key={entry.id}>
                      <TableCell>{entry.entry_number}</TableCell>
                      <TableCell>{new Date(entry.entry_date).toLocaleDateString()}</TableCell>
                      <TableCell>{entry.description}</TableCell>
                      <TableCell>{entry.reference || '-'}</TableCell>
                      <TableCell align="right">{entry.total_debits.toFixed(2)}</TableCell>
                      <TableCell>
                        <Chip
                          label={entry.status}
                          size="small"
                          color={entry.status === 'posted' ? 'success' : 'default'}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={entry.is_balanced ? 'Balanced' : 'Unbalanced'}
                          size="small"
                          color={entry.is_balanced ? 'success' : 'error'}
                          variant="outlined"
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          ) : (
            <Alert severity="info">No journal entries created yet</Alert>
          )}
        </TabPanel>

        {/* Summary */}
        <Box sx={{ mt: 3, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Typography variant="subtitle2" color="text.secondary">
                <Receipt sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
                Total Journal Entries: {journalEntries.length}
              </Typography>
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography variant="subtitle2" color="text.secondary">
                <AccountBalanceWallet sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
                Posted Entries: {journalEntries.filter(je => je.status === 'posted').length}
              </Typography>
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography variant="subtitle2" color="text.secondary">
                <Book sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
                Total Transactions: {generalLedger.length}
              </Typography>
            </Grid>
          </Grid>
        </Box>
      </CardContent>
    </Card>
  );
};

export default GeneralLedger;