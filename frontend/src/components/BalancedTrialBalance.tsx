'use client'

import React, { useEffect, useState } from 'react';
import {
  Box, Card, CardContent, Typography, Table, TableBody, TableCell,
  TableContainer, TableHead, TableRow, Paper, Chip, Alert, Grid,
  Divider, LinearProgress
} from '@mui/material';
import { CheckCircle, Warning, AccountBalance } from '@mui/icons-material';
import { useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';

const BalancedTrialBalance: React.FC = () => {
  const { getTrialBalance, accounts, journalEntries } = useIntegratedAccounting();
  const [trialBalance, setTrialBalance] = useState<ReturnType<typeof getTrialBalance>>();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const tb = getTrialBalance();
    setTrialBalance(tb);
    setLoading(false);
  }, [accounts, journalEntries]);

  if (loading) {
    return <LinearProgress />;
  }

  if (!trialBalance) {
    return <Alert severity="info">No trial balance data available</Alert>;
  }

  const postedEntries = journalEntries.filter(je => je.status === 'posted');
  const draftEntries = journalEntries.filter(je => je.status === 'draft');

  return (
    <Card>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h5">
            <AccountBalance sx={{ mr: 1 }} />
            Trial Balance (Double-Entry System)
          </Typography>
          {trialBalance.is_balanced ? (
            <Chip
              icon={<CheckCircle />}
              label="BALANCED"
              color="success"
              variant="filled"
            />
          ) : (
            <Chip
              icon={<Warning />}
              label="NOT BALANCED"
              color="error"
              variant="filled"
            />
          )}
        </Box>

        <Divider sx={{ mb: 2 }} />

        {/* Summary Cards */}
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={12} md={3}>
            <Paper sx={{ p: 2, bgcolor: 'primary.light', color: 'white' }}>
              <Typography variant="subtitle2">Total Debits</Typography>
              <Typography variant="h6">{trialBalance.total_debits.toFixed(2)}</Typography>
            </Paper>
          </Grid>
          <Grid item xs={12} md={3}>
            <Paper sx={{ p: 2, bgcolor: 'secondary.light', color: 'white' }}>
              <Typography variant="subtitle2">Total Credits</Typography>
              <Typography variant="h6">{trialBalance.total_credits.toFixed(2)}</Typography>
            </Paper>
          </Grid>
          <Grid item xs={12} md={3}>
            <Paper sx={{ p: 2, bgcolor: trialBalance.is_balanced ? 'success.main' : 'error.main', color: 'white' }}>
              <Typography variant="subtitle2">Difference</Typography>
              <Typography variant="h6">
                {Math.abs(trialBalance.total_debits - trialBalance.total_credits).toFixed(2)}
              </Typography>
            </Paper>
          </Grid>
          <Grid item xs={12} md={3}>
            <Paper sx={{ p: 2 }}>
              <Typography variant="subtitle2">Posted Entries</Typography>
              <Typography variant="h6">{postedEntries.length}</Typography>
              <Typography variant="caption" color="text.secondary">
                {draftEntries.length} drafts pending
              </Typography>
            </Paper>
          </Grid>
        </Grid>

        {/* Balance Guarantee Alert */}
        <Alert severity="success" icon={<CheckCircle />} sx={{ mb: 3 }}>
          <Typography variant="subtitle2" fontWeight="bold">
            Double-Entry System Active
          </Typography>
          <Typography variant="body2">
            All transactions must balance before posting. The trial balance will always be balanced
            as only validated journal entries affect account balances.
          </Typography>
        </Alert>

        {/* Trial Balance Table */}
        <TableContainer component={Paper} variant="outlined">
          <Table size="small">
            <TableHead>
              <TableRow sx={{ bgcolor: 'grey.100' }}>
                <TableCell>Account Code</TableCell>
                <TableCell>Account Name</TableCell>
                <TableCell>Type</TableCell>
                <TableCell align="right">Debit Balance</TableCell>
                <TableCell align="right">Credit Balance</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {trialBalance.accounts
                .filter(acc => acc.debit_balance > 0 || acc.credit_balance > 0)
                .map(account => (
                  <TableRow key={account.account_code}>
                    <TableCell>{account.account_code}</TableCell>
                    <TableCell>{account.account_name}</TableCell>
                    <TableCell>
                      <Chip
                        label={account.account_type}
                        size="small"
                        color={
                          account.account_type === 'Asset' || account.account_type === 'Expense'
                            ? 'primary'
                            : 'secondary'
                        }
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell align="right">
                      {account.debit_balance > 0 ? account.debit_balance.toFixed(2) : '-'}
                    </TableCell>
                    <TableCell align="right">
                      {account.credit_balance > 0 ? account.credit_balance.toFixed(2) : '-'}
                    </TableCell>
                  </TableRow>
                ))}
              
              {/* Total Row */}
              <TableRow sx={{ bgcolor: 'grey.100', fontWeight: 'bold' }}>
                <TableCell colSpan={3} align="right">
                  <Typography variant="subtitle2" fontWeight="bold">
                    TOTALS
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="subtitle2" fontWeight="bold" color="primary">
                    {trialBalance.total_debits.toFixed(2)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="subtitle2" fontWeight="bold" color="secondary">
                    {trialBalance.total_credits.toFixed(2)}
                  </Typography>
                </TableCell>
              </TableRow>
            </TableBody>
          </Table>
        </TableContainer>

        {/* Empty State */}
        {trialBalance.accounts.filter(acc => acc.debit_balance > 0 || acc.credit_balance > 0).length === 0 && (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Typography variant="h6" color="text.secondary">
              No Posted Transactions Yet
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Create and post journal entries to see balances
            </Typography>
          </Box>
        )}

        {/* Balance Status Footer */}
        <Box sx={{ mt: 3, p: 2, bgcolor: trialBalance.is_balanced ? 'success.light' : 'error.light', borderRadius: 1 }}>
          <Typography variant="body2" align="center">
            {trialBalance.is_balanced ? (
              <>
                <CheckCircle sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
                Trial Balance is in balance. Total Debits equal Total Credits.
              </>
            ) : (
              <>
                <Warning sx={{ fontSize: 16, mr: 1, verticalAlign: 'middle' }} />
                System Error: Trial Balance should always be balanced. Please contact support.
              </>
            )}
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
};

export default BalancedTrialBalance;