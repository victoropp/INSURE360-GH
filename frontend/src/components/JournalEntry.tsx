'use client'

import React, { useState, useEffect } from 'react';
import {
  Box, Button, Card, CardContent, Typography, Grid, TextField,
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Paper, IconButton, Alert, Chip, MenuItem, Select, FormControl,
  InputLabel, Divider, Tooltip
} from '@mui/material';
import {
  Add, Delete, Save, Check, Clear, Warning, Balance, PostAdd
} from '@mui/icons-material';
import { useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';
import { JournalEntryLine } from '@/types/accounting';

const JournalEntryComponent: React.FC = () => {
  const {
    accounts,
    createJournalEntry,
    postJournalEntry,
    journalEntries,
    validateJournalEntry
  } = useIntegratedAccounting();

  const [entryDate, setEntryDate] = useState(new Date().toISOString().split('T')[0]);
  const [description, setDescription] = useState('');
  const [reference, setReference] = useState('');
  const [lines, setLines] = useState<JournalEntryLine[]>([
    {
      id: '1',
      account_code: '',
      account_name: '',
      description: '',
      debit_amount: 0,
      credit_amount: 0
    },
    {
      id: '2',
      account_code: '',
      account_name: '',
      description: '',
      debit_amount: 0,
      credit_amount: 0
    }
  ]);
  
  const [totalDebits, setTotalDebits] = useState(0);
  const [totalCredits, setTotalCredits] = useState(0);
  const [isBalanced, setIsBalanced] = useState(false);
  const [errors, setErrors] = useState<string[]>([]);
  const [success, setSuccess] = useState('');

  // Calculate totals whenever lines change
  useEffect(() => {
    const debits = lines.reduce((sum, line) => sum + (line.debit_amount || 0), 0);
    const credits = lines.reduce((sum, line) => sum + (line.credit_amount || 0), 0);
    setTotalDebits(debits);
    setTotalCredits(credits);
    setIsBalanced(Math.abs(debits - credits) < 0.01 && debits > 0);
  }, [lines]);

  const handleAddLine = () => {
    setLines([...lines, {
      id: String(lines.length + 1),
      account_code: '',
      account_name: '',
      description: '',
      debit_amount: 0,
      credit_amount: 0
    }]);
  };

  const handleRemoveLine = (index: number) => {
    if (lines.length > 2) {
      setLines(lines.filter((_, i) => i !== index));
    }
  };

  const handleAccountChange = (index: number, accountCode: string) => {
    const account = accounts.find(acc => acc.account_code === accountCode);
    if (account) {
      const newLines = [...lines];
      newLines[index] = {
        ...newLines[index],
        account_code: accountCode,
        account_name: account.account_name
      };
      setLines(newLines);
    }
  };

  const handleAmountChange = (index: number, field: 'debit_amount' | 'credit_amount', value: string) => {
    const amount = parseFloat(value) || 0;
    const newLines = [...lines];
    
    // If entering debit, clear credit and vice versa
    if (field === 'debit_amount') {
      newLines[index] = {
        ...newLines[index],
        debit_amount: amount,
        credit_amount: 0
      };
    } else {
      newLines[index] = {
        ...newLines[index],
        debit_amount: 0,
        credit_amount: amount
      };
    }
    
    setLines(newLines);
  };

  const handleDescriptionChange = (index: number, value: string) => {
    const newLines = [...lines];
    newLines[index] = {
      ...newLines[index],
      description: value
    };
    setLines(newLines);
  };

  const handleSaveEntry = async (post: boolean = false) => {
    setErrors([]);
    setSuccess('');

    // Validate entry
    const validLines = lines.filter(line => 
      line.account_code && (line.debit_amount > 0 || line.credit_amount > 0)
    );

    if (validLines.length < 2) {
      setErrors(['Journal entry must have at least 2 lines']);
      return;
    }

    if (!isBalanced) {
      setErrors([`Entry is not balanced. Difference: ${Math.abs(totalDebits - totalCredits).toFixed(2)}`]);
      return;
    }

    // Create journal entry
    const result = await createJournalEntry({
      entry_date: entryDate,
      description,
      reference,
      lines: validLines,
      status: 'draft',
      created_by: 'user'
    });

    if (result.is_valid) {
      setSuccess('Journal entry created successfully');
      
      // If post immediately
      if (post && journalEntries.length > 0) {
        const latestEntry = journalEntries[journalEntries.length - 1];
        const postResult = await postJournalEntry(latestEntry.id);
        
        if (postResult.is_valid) {
          setSuccess('Journal entry posted successfully');
          // Reset form
          resetForm();
        } else {
          setErrors(postResult.errors);
        }
      } else {
        // Reset form
        resetForm();
      }
    } else {
      setErrors(result.errors);
    }
  };

  const resetForm = () => {
    setEntryDate(new Date().toISOString().split('T')[0]);
    setDescription('');
    setReference('');
    setLines([
      {
        id: '1',
        account_code: '',
        account_name: '',
        description: '',
        debit_amount: 0,
        credit_amount: 0
      },
      {
        id: '2',
        account_code: '',
        account_name: '',
        description: '',
        debit_amount: 0,
        credit_amount: 0
      }
    ]);
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" gutterBottom>
          <PostAdd sx={{ mr: 1 }} />
          Create Journal Entry
        </Typography>
        <Divider sx={{ mb: 3 }} />

        {/* Header Information */}
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              label="Entry Date"
              type="date"
              value={entryDate}
              onChange={(e) => setEntryDate(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              label="Reference"
              value={reference}
              onChange={(e) => setReference(e.target.value)}
              placeholder="e.g., INV-001"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Enter journal entry description"
            />
          </Grid>
        </Grid>

        {/* Journal Lines */}
        <TableContainer component={Paper} variant="outlined">
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Account</TableCell>
                <TableCell>Description</TableCell>
                <TableCell align="right">Debit</TableCell>
                <TableCell align="right">Credit</TableCell>
                <TableCell align="center">Action</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {lines.map((line, index) => (
                <TableRow key={line.id}>
                  <TableCell>
                    <FormControl fullWidth size="small">
                      <Select
                        value={line.account_code}
                        onChange={(e) => handleAccountChange(index, e.target.value)}
                        displayEmpty
                      >
                        <MenuItem value="">
                          <em>Select Account</em>
                        </MenuItem>
                        {accounts.map(account => (
                          <MenuItem key={account.account_code} value={account.account_code}>
                            {account.account_code} - {account.account_name}
                          </MenuItem>
                        ))}
                      </Select>
                    </FormControl>
                  </TableCell>
                  <TableCell>
                    <TextField
                      fullWidth
                      size="small"
                      value={line.description}
                      onChange={(e) => handleDescriptionChange(index, e.target.value)}
                      placeholder="Line description"
                    />
                  </TableCell>
                  <TableCell align="right">
                    <TextField
                      size="small"
                      type="number"
                      value={line.debit_amount || ''}
                      onChange={(e) => handleAmountChange(index, 'debit_amount', e.target.value)}
                      inputProps={{ min: 0, step: 0.01 }}
                      sx={{ width: 120 }}
                    />
                  </TableCell>
                  <TableCell align="right">
                    <TextField
                      size="small"
                      type="number"
                      value={line.credit_amount || ''}
                      onChange={(e) => handleAmountChange(index, 'credit_amount', e.target.value)}
                      inputProps={{ min: 0, step: 0.01 }}
                      sx={{ width: 120 }}
                    />
                  </TableCell>
                  <TableCell align="center">
                    <IconButton
                      size="small"
                      onClick={() => handleRemoveLine(index)}
                      disabled={lines.length <= 2}
                    >
                      <Delete />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
              {/* Totals Row */}
              <TableRow>
                <TableCell colSpan={2} align="right">
                  <Typography variant="subtitle2" fontWeight="bold">
                    Totals:
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography 
                    variant="subtitle2" 
                    fontWeight="bold"
                    color={isBalanced ? 'success.main' : 'error.main'}
                  >
                    {totalDebits.toFixed(2)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography 
                    variant="subtitle2" 
                    fontWeight="bold"
                    color={isBalanced ? 'success.main' : 'error.main'}
                  >
                    {totalCredits.toFixed(2)}
                  </Typography>
                </TableCell>
                <TableCell />
              </TableRow>
            </TableBody>
          </Table>
        </TableContainer>

        {/* Balance Status */}
        <Box sx={{ mt: 2, mb: 2 }}>
          {isBalanced ? (
            <Alert severity="success" icon={<Balance />}>
              Entry is balanced - Ready to save
            </Alert>
          ) : totalDebits > 0 || totalCredits > 0 ? (
            <Alert severity="warning" icon={<Warning />}>
              Entry is not balanced - Difference: {Math.abs(totalDebits - totalCredits).toFixed(2)}
            </Alert>
          ) : (
            <Alert severity="info">
              Enter debit and credit amounts
            </Alert>
          )}
        </Box>

        {/* Error Messages */}
        {errors.length > 0 && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {errors.map((error, index) => (
              <div key={index}>{error}</div>
            ))}
          </Alert>
        )}

        {/* Success Message */}
        {success && (
          <Alert severity="success" sx={{ mb: 2 }}>
            {success}
          </Alert>
        )}

        {/* Action Buttons */}
        <Box sx={{ display: 'flex', gap: 2, justifyContent: 'space-between' }}>
          <Button
            variant="outlined"
            startIcon={<Add />}
            onClick={handleAddLine}
          >
            Add Line
          </Button>
          
          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              variant="outlined"
              startIcon={<Clear />}
              onClick={resetForm}
            >
              Clear
            </Button>
            <Tooltip title="Save as draft">
              <span>
                <Button
                  variant="contained"
                  color="primary"
                  startIcon={<Save />}
                  onClick={() => handleSaveEntry(false)}
                  disabled={!isBalanced}
                >
                  Save Draft
                </Button>
              </span>
            </Tooltip>
            <Tooltip title="Save and post immediately">
              <span>
                <Button
                  variant="contained"
                  color="success"
                  startIcon={<Check />}
                  onClick={() => handleSaveEntry(true)}
                  disabled={!isBalanced}
                >
                  Post Entry
                </Button>
              </span>
            </Tooltip>
          </Box>
        </Box>

        {/* Recent Entries */}
        {journalEntries.length > 0 && (
          <Box sx={{ mt: 4 }}>
            <Typography variant="h6" gutterBottom>
              Recent Journal Entries
            </Typography>
            <TableContainer component={Paper} variant="outlined">
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Entry #</TableCell>
                    <TableCell>Date</TableCell>
                    <TableCell>Description</TableCell>
                    <TableCell align="right">Debits</TableCell>
                    <TableCell align="right">Credits</TableCell>
                    <TableCell>Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {journalEntries.slice(-5).reverse().map(entry => (
                    <TableRow key={entry.id}>
                      <TableCell>{entry.entry_number}</TableCell>
                      <TableCell>{entry.entry_date}</TableCell>
                      <TableCell>{entry.description}</TableCell>
                      <TableCell align="right">{entry.total_debits.toFixed(2)}</TableCell>
                      <TableCell align="right">{entry.total_credits.toFixed(2)}</TableCell>
                      <TableCell>
                        <Chip
                          label={entry.status}
                          size="small"
                          color={entry.status === 'posted' ? 'success' : 'default'}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default JournalEntryComponent;