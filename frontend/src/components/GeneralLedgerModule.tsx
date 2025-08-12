'use client'

import React, { useState, useEffect } from 'react';
import {
  Box, Grid, Paper, Typography, Button, TextField, Dialog, DialogTitle, DialogContent,
  DialogActions, Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Chip, Avatar, IconButton, Menu, MenuItem, Alert, Snackbar, Tabs, Tab,
  FormControl, InputLabel, Select, Card, CardContent, LinearProgress, Divider,
  List, ListItem, ListItemText, ListItemIcon, Tooltip, Badge, Stack,
  ToggleButton, ToggleButtonGroup, Autocomplete, InputAdornment, Checkbox,
  FormControlLabel, DialogContentText, Stepper, Step, StepLabel
} from '@mui/material';
import {
  Add, Edit, Delete, Visibility, GetApp, Print, Search, FilterList,
  CheckCircle, Warning, Error, Schedule, Lock, LockOpen, PostAdd,
  AttachMoney, TrendingUp, Assessment, AccountBalance, Receipt,
  CompareArrows, Assignment, VerifiedUser, Description, CloudUpload,
  Refresh, ArrowForward, ArrowBack, MoreVert, Close, Check,
  PendingActions, Block, PlayArrow, Pause, Stop, RestartAlt,
  Analytics, Timeline, BarChart, ShowChart, DateRange
} from '@mui/icons-material';
import { useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';

interface GLTransaction {
  transaction_id: string;
  transaction_number: string;
  transaction_date: string;
  period: string;
  transaction_type: string;
  description: string;
  reference?: string;
  lines: GLTransactionLine[];
  total_debits: number;
  total_credits: number;
  status: string;
  created_date: string;
  created_by: string;
  posted_date?: string;
  posted_by?: string;
  ifrs17_attributes?: any;
  supporting_docs?: string[];
}

interface GLTransactionLine {
  account_code: string;
  account_name?: string;
  description?: string;
  debit: number;
  credit: number;
  ifrs17_category?: string;
}

interface GLPeriod {
  period_id: string;
  period_name: string;
  start_date: string;
  end_date: string;
  status: string;
  opening_balance: number;
  closing_balance?: number;
  closed_date?: string;
  closed_by?: string;
}

export default function GeneralLedgerModule() {
  // State Management
  const { accounts, getAccountByCode, refreshAccounts } = useIntegratedAccounting();
  const [transactions, setTransactions] = useState<GLTransaction[]>([]);
  const [periods, setPeriods] = useState<GLPeriod[]>([]);
  const [currentPeriod, setCurrentPeriod] = useState<string>('');
  const [selectedTransaction, setSelectedTransaction] = useState<GLTransaction | null>(null);
  const [loading, setLoading] = useState(false);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' as 'success' | 'error' });
  
  // Configuration States
  const [transactionTypes, setTransactionTypes] = useState<any[]>([]);
  const [glAccounts, setGlAccounts] = useState<any[]>([]);
  
  // Dialog States
  const [openTransactionDialog, setOpenTransactionDialog] = useState(false);
  const [openPeriodDialog, setOpenPeriodDialog] = useState(false);
  const [openReconciliationDialog, setOpenReconciliationDialog] = useState(false);
  const [openReportDialog, setOpenReportDialog] = useState(false);
  
  // Filter States
  const [filterPeriod, setFilterPeriod] = useState('');
  const [filterAccount, setFilterAccount] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterType, setFilterType] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  
  // Tab State
  const [tabValue, setTabValue] = useState(0);
  
  // New Transaction Form State
  const [newTransaction, setNewTransaction] = useState<Partial<GLTransaction>>({
    description: '',
    transaction_type: '',
    reference: '',
    lines: [
      { account_code: '', account_name: '', description: '', debit: 0, credit: 0 },
      { account_code: '', account_name: '', description: '', debit: 0, credit: 0 }
    ]
  });

  // Load data on mount
  useEffect(() => {
    loadTransactions();
    loadPeriods();
    loadConfiguration();
    loadGLAccounts();
    refreshAccounts();
  }, []);

  const loadTransactions = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (filterPeriod) params.append('period', filterPeriod);
      if (filterAccount) params.append('account', filterAccount);
      if (filterStatus !== 'all') params.append('status', filterStatus);
      if (filterType !== 'all') params.append('transaction_type', filterType);

      const response = await fetch(`http://localhost:9000/api/v1/general-ledger/transactions?${params}`);
      const data = await response.json();
      setTransactions(data.transactions || []);
    } catch (error) {
      console.error('Error loading transactions:', error);
      showSnackbar('Failed to load transactions', 'error');
    } finally {
      setLoading(false);
    }
  };

  const loadPeriods = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/general-ledger/periods');
      const data = await response.json();
      setPeriods(data.periods || []);
      setCurrentPeriod(data.current_period || '');
      if (!filterPeriod && data.current_period) {
        setFilterPeriod(data.current_period);
      }
    } catch (error) {
      console.error('Error loading periods:', error);
    }
  };

  const loadConfiguration = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/configuration/transaction-types');
      const data = await response.json();
      setTransactionTypes(data.transaction_types || []);
    } catch (error) {
      console.error('Error loading configuration:', error);
    }
  };

  const loadGLAccounts = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/general-ledger/accounts');
      const data = await response.json();
      setGlAccounts(data.accounts || []);
    } catch (error) {
      console.error('Error loading GL accounts:', error);
    }
  };

  const generateReference = async (type: string) => {
    try {
      const response = await fetch(`http://localhost:9000/api/v1/configuration/reference/generate?reference_type=${type}`);
      const data = await response.json();
      return data.reference;
    } catch (error) {
      console.error('Error generating reference:', error);
      return null;
    }
  };

  const createTransaction = async () => {
    try {
      // Validate transaction
      const totalDebits = newTransaction.lines?.reduce((sum, line) => sum + (line.debit || 0), 0) || 0;
      const totalCredits = newTransaction.lines?.reduce((sum, line) => sum + (line.credit || 0), 0) || 0;
      
      if (Math.abs(totalDebits - totalCredits) > 0.01) {
        showSnackbar(`Transaction not balanced. Debits: ${totalDebits}, Credits: ${totalCredits}`, 'error');
        return;
      }

      // Generate reference if not provided
      let reference = newTransaction.reference;
      if (!reference) {
        const refType = newTransaction.transaction_type === 'PREM' ? 'premium' :
                       newTransaction.transaction_type === 'CLM' ? 'claim' :
                       newTransaction.transaction_type === 'ADJ' ? 'adjustment' :
                       'journal_entry';
        reference = await generateReference(refType);
      }

      const response = await fetch('http://localhost:9000/api/v1/general-ledger/transactions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...newTransaction,
          reference,
          period: filterPeriod || currentPeriod,
          transaction_date: new Date().toISOString().split('T')[0]
        })
      });

      if (!response.ok) throw new Error('Failed to create transaction');
      
      const result = await response.json();
      showSnackbar('Transaction created successfully', 'success');
      setOpenTransactionDialog(false);
      loadTransactions();
      
      // Reset form
      setNewTransaction({
        description: '',
        transaction_type: '',
        reference: '',
        lines: [
          { account_code: '', account_name: '', description: '', debit: 0, credit: 0 },
          { account_code: '', account_name: '', description: '', debit: 0, credit: 0 }
        ]
      });
    } catch (error) {
      console.error('Error creating transaction:', error);
      showSnackbar('Failed to create transaction', 'error');
    }
  };

  const postTransaction = async (transactionId: string) => {
    try {
      const response = await fetch(`http://localhost:9000/api/v1/general-ledger/transactions/${transactionId}/post`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });

      if (!response.ok) throw new Error('Failed to post transaction');
      
      showSnackbar('Transaction posted successfully', 'success');
      loadTransactions();
    } catch (error) {
      console.error('Error posting transaction:', error);
      showSnackbar('Failed to post transaction', 'error');
    }
  };

  const closePeriod = async (periodId: string, closeType: 'soft' | 'hard') => {
    try {
      const response = await fetch(`http://localhost:9000/api/v1/general-ledger/periods/${periodId}/close?close_type=${closeType}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });

      if (!response.ok) throw new Error('Failed to close period');
      
      showSnackbar(`Period ${closeType} closed successfully`, 'success');
      loadPeriods();
      setOpenPeriodDialog(false);
    } catch (error) {
      console.error('Error closing period:', error);
      showSnackbar('Failed to close period', 'error');
    }
  };

  const generateReport = async (reportType: string) => {
    try {
      const response = await fetch(`http://localhost:9000/api/v1/general-ledger/reports/financial-statements?period=${filterPeriod}&statement_type=${reportType}`);
      const data = await response.json();
      
      // In production, this would download or display the report
      console.log('Report generated:', data);
      showSnackbar('Report generated successfully', 'success');
      setOpenReportDialog(false);
    } catch (error) {
      console.error('Error generating report:', error);
      showSnackbar('Failed to generate report', 'error');
    }
  };

  const showSnackbar = (message: string, severity: 'success' | 'error') => {
    setSnackbar({ open: true, message, severity });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'posted': return 'success';
      case 'draft': return 'default';
      case 'pending_approval': return 'warning';
      case 'reversed': return 'error';
      default: return 'default';
    }
  };

  const getPeriodStatusColor = (status: string) => {
    switch (status) {
      case 'open': return 'success';
      case 'soft_close': return 'warning';
      case 'hard_close': return 'error';
      default: return 'default';
    }
  };

  // Transaction Form Component
  const TransactionForm = () => {
    // Handle transaction type change
    const handleTransactionTypeChange = async (typeCode: string) => {
      // Auto-generate reference for the selected type
      const refType = typeCode === 'PREM' ? 'premium' :
                     typeCode === 'CLM' ? 'claim' :
                     typeCode === 'ADJ' ? 'adjustment' :
                     'journal_entry';
      const reference = await generateReference(refType);
      
      // Set default accounts if configured
      const selectedType = transactionTypes.find(t => t.code === typeCode);
      
      setNewTransaction(prev => {
        const updatedLines = [...(prev.lines || [])];
        if (selectedType && selectedType.default_debit && selectedType.default_credit) {
          if (updatedLines[0]) updatedLines[0].account_code = selectedType.default_debit;
          if (updatedLines[1]) updatedLines[1].account_code = selectedType.default_credit;
        }
        return {
          ...prev,
          transaction_type: typeCode,
          reference: reference || prev.reference,
          lines: updatedLines
        };
      });
    };

    return (
    <Box>
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="Description"
            value={newTransaction.description || ''}
            onChange={(e) => setNewTransaction(prev => ({ ...prev, description: e.target.value }))}
            multiline
            rows={2}
          />
        </Grid>
        <Grid item xs={6}>
          <FormControl fullWidth>
            <InputLabel>Transaction Type</InputLabel>
            <Select
              value={newTransaction.transaction_type}
              onChange={(e) => handleTransactionTypeChange(e.target.value)}
            >
              {transactionTypes.map(type => (
                <MenuItem key={type.code} value={type.code}>
                  {type.name}
                  {type.ifrs17_specific && (
                    <Chip size="small" label="IFRS17" sx={{ ml: 1 }} />
                  )}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={6}>
          <TextField
            fullWidth
            label="Reference (Auto-generated)"
            value={newTransaction.reference || ''}
            InputProps={{
              readOnly: true,
              startAdornment: <Lock sx={{ mr: 1, color: 'action.active' }} />
            }}
            helperText="Reference is auto-generated for data integrity"
          />
        </Grid>
      </Grid>

      <Typography variant="h6" sx={{ mt: 3, mb: 2 }}>Transaction Lines</Typography>
      <TableContainer>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Account</TableCell>
              <TableCell>Description</TableCell>
              <TableCell align="right">Debit</TableCell>
              <TableCell align="right">Credit</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {newTransaction.lines?.map((line, index) => (
              <TableRow key={index}>
                <TableCell>
                  <Autocomplete
                    size="small"
                    options={glAccounts.length > 0 ? glAccounts : accounts.filter(a => !a.is_control_account)}
                    getOptionLabel={(option) => `${option.code || option.account_code} - ${option.name || option.account_name}`}
                    value={glAccounts.find(a => a.code === line.account_code) || accounts.find(a => a.account_code === line.account_code) || null}
                    onChange={(e, value) => {
                      setNewTransaction(prev => {
                        const updatedLines = [...(prev.lines || [])];
                        updatedLines[index] = { 
                          ...updatedLines[index], 
                          account_code: value?.code || value?.account_code || '',
                          account_name: value?.name || value?.account_name || ''
                        };
                        return { ...prev, lines: updatedLines };
                      });
                    }}
                    renderInput={(params) => <TextField {...params} placeholder="Type to search accounts..." />}
                    sx={{ minWidth: 250 }}
                    filterOptions={(options, params) => {
                      const filtered = options.filter(option => {
                        const label = `${option.code || option.account_code} - ${option.name || option.account_name}`.toLowerCase();
                        return label.includes(params.inputValue.toLowerCase());
                      });
                      return filtered.slice(0, 50); // Limit to 50 results for performance
                    }}
                    isOptionEqualToValue={(option, value) => 
                      (option.code || option.account_code) === (value?.code || value?.account_code)
                    }
                  />
                </TableCell>
                <TableCell>
                  <TextField
                    size="small"
                    value={line.description || ''}
                    onChange={(e) => {
                      setNewTransaction(prev => {
                        const updatedLines = [...(prev.lines || [])];
                        updatedLines[index] = { ...updatedLines[index], description: e.target.value };
                        return { ...prev, lines: updatedLines };
                      });
                    }}
                    placeholder="Line description"
                  />
                </TableCell>
                <TableCell align="right">
                  <TextField
                    size="small"
                    type="number"
                    value={line.debit || 0}
                    onChange={(e) => {
                      setNewTransaction(prev => {
                        const updatedLines = [...(prev.lines || [])];
                        updatedLines[index] = { ...updatedLines[index], debit: parseFloat(e.target.value) || 0, credit: 0 };
                        return { ...prev, lines: updatedLines };
                      });
                    }}
                    InputProps={{
                      startAdornment: <InputAdornment position="start">GHS</InputAdornment>,
                      inputProps: { min: 0, step: 0.01 }
                    }}
                    sx={{ width: 150 }}
                  />
                </TableCell>
                <TableCell align="right">
                  <TextField
                    size="small"
                    type="number"
                    value={line.credit || 0}
                    onChange={(e) => {
                      setNewTransaction(prev => {
                        const updatedLines = [...(prev.lines || [])];
                        updatedLines[index] = { ...updatedLines[index], credit: parseFloat(e.target.value) || 0, debit: 0 };
                        return { ...prev, lines: updatedLines };
                      });
                    }}
                    InputProps={{
                      startAdornment: <InputAdornment position="start">GHS</InputAdornment>,
                      inputProps: { min: 0, step: 0.01 }
                    }}
                    sx={{ width: 150 }}
                  />
                </TableCell>
                <TableCell>
                  <IconButton
                    size="small"
                    onClick={() => {
                      setNewTransaction(prev => ({
                        ...prev,
                        lines: prev.lines?.filter((_, i) => i !== index) || []
                      }));
                    }}
                    disabled={(newTransaction.lines?.length || 0) <= 2}
                  >
                    <Delete />
                  </IconButton>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
      
      <Box sx={{ mt: 2, display: 'flex', justifyContent: 'space-between' }}>
        <Button
          startIcon={<Add />}
          onClick={() => {
            setNewTransaction(prev => ({
              ...prev,
              lines: [...(prev.lines || []), { account_code: '', debit: 0, credit: 0, description: '' }]
            }));
          }}
        >
          Add Line
        </Button>
        
        <Box>
          <Typography variant="body2" color={
            Math.abs(
              (newTransaction.lines?.reduce((sum, line) => sum + line.debit, 0) || 0) -
              (newTransaction.lines?.reduce((sum, line) => sum + line.credit, 0) || 0)
            ) < 0.01 ? 'success.main' : 'error.main'
          }>
            Debits: GHS {newTransaction.lines?.reduce((sum, line) => sum + line.debit, 0).toFixed(2)} | 
            Credits: GHS {newTransaction.lines?.reduce((sum, line) => sum + line.credit, 0).toFixed(2)}
          </Typography>
        </Box>
      </Box>
    </Box>
  );
  };

  return (
    <Box>
      {/* Header */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h5" fontWeight="bold">
          General Ledger Management
        </Typography>
        <Stack direction="row" spacing={2}>
          <Chip
            icon={<Schedule />}
            label={`Period: ${currentPeriod}`}
            color="primary"
            variant="outlined"
          />
          <Chip
            icon={<CheckCircle />}
            label={`${transactions.filter(t => t.status === 'posted').length} Posted`}
            color="success"
          />
          <Chip
            icon={<Warning />}
            label={`${transactions.filter(t => t.status === 'pending_approval').length} Pending`}
            color="warning"
          />
        </Stack>
      </Box>

      {/* Tabs */}
      <Paper sx={{ mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="Transactions" icon={<Receipt />} iconPosition="start" />
          <Tab label="Periods" icon={<DateRange />} iconPosition="start" />
          <Tab label="Analytics" icon={<Analytics />} iconPosition="start" />
          <Tab label="Reports" icon={<Assessment />} iconPosition="start" />
        </Tabs>
      </Paper>

      {/* Tab Panels */}
      {tabValue === 0 && (
        <Box>
          {/* Filters and Actions */}
          <Paper sx={{ p: 2, mb: 3 }}>
            <Grid container spacing={2} alignItems="center">
              <Grid item xs={12} md={3}>
                <TextField
                  fullWidth
                  size="small"
                  placeholder="Search transactions..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  InputProps={{
                    startAdornment: <Search sx={{ mr: 1, color: 'action.active' }} />
                  }}
                />
              </Grid>
              <Grid item xs={12} md={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>Period</InputLabel>
                  <Select
                    value={filterPeriod}
                    onChange={(e) => setFilterPeriod(e.target.value)}
                  >
                    <MenuItem value="">All</MenuItem>
                    {periods.map(p => (
                      <MenuItem key={p.period_id} value={p.period_id}>{p.period_name}</MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>Status</InputLabel>
                  <Select
                    value={filterStatus}
                    onChange={(e) => setFilterStatus(e.target.value)}
                  >
                    <MenuItem value="all">All</MenuItem>
                    <MenuItem value="draft">Draft</MenuItem>
                    <MenuItem value="pending_approval">Pending</MenuItem>
                    <MenuItem value="posted">Posted</MenuItem>
                    <MenuItem value="reversed">Reversed</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>Type</InputLabel>
                  <Select
                    value={filterType}
                    onChange={(e) => setFilterType(e.target.value)}
                  >
                    <MenuItem value="all">All</MenuItem>
                    <MenuItem value="premium">Premium</MenuItem>
                    <MenuItem value="claim">Claim</MenuItem>
                    <MenuItem value="adjustment">Adjustment</MenuItem>
                    <MenuItem value="ifrs17_csm">IFRS17 CSM</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={3}>
                <Stack direction="row" spacing={1}>
                  <Button
                    variant="outlined"
                    startIcon={<Refresh />}
                    onClick={loadTransactions}
                  >
                    Refresh
                  </Button>
                  <Button
                    variant="contained"
                    startIcon={<PostAdd />}
                    onClick={() => setOpenTransactionDialog(true)}
                  >
                    New Entry
                  </Button>
                </Stack>
              </Grid>
            </Grid>
          </Paper>

          {/* Transactions Table */}
          <TableContainer component={Paper}>
            {loading && <LinearProgress />}
            <Table>
              <TableHead>
                <TableRow sx={{ bgcolor: 'primary.main' }}>
                  <TableCell sx={{ color: 'white' }}>Transaction #</TableCell>
                  <TableCell sx={{ color: 'white' }}>Date</TableCell>
                  <TableCell sx={{ color: 'white' }}>Type</TableCell>
                  <TableCell sx={{ color: 'white' }}>Description</TableCell>
                  <TableCell sx={{ color: 'white' }} align="right">Debits</TableCell>
                  <TableCell sx={{ color: 'white' }} align="right">Credits</TableCell>
                  <TableCell sx={{ color: 'white' }}>Status</TableCell>
                  <TableCell sx={{ color: 'white' }}>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {transactions.map((transaction) => (
                  <TableRow key={transaction.transaction_id} hover>
                    <TableCell>
                      <Typography variant="body2" fontWeight="bold">
                        {transaction.transaction_number}
                      </Typography>
                    </TableCell>
                    <TableCell>{transaction.transaction_date}</TableCell>
                    <TableCell>
                      <Chip
                        label={transaction.transaction_type}
                        size="small"
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">{transaction.description}</Typography>
                      {transaction.reference && (
                        <Typography variant="caption" color="textSecondary">
                          Ref: {transaction.reference}
                        </Typography>
                      )}
                    </TableCell>
                    <TableCell align="right">
                      <Typography variant="body2" fontWeight="bold">
                        GHS {transaction.total_debits.toLocaleString()}
                      </Typography>
                    </TableCell>
                    <TableCell align="right">
                      <Typography variant="body2" fontWeight="bold">
                        GHS {transaction.total_credits.toLocaleString()}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={transaction.status}
                        size="small"
                        color={getStatusColor(transaction.status) as any}
                        icon={transaction.status === 'posted' ? <CheckCircle /> : 
                              transaction.status === 'pending_approval' ? <PendingActions /> : undefined}
                      />
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={1}>
                        <Tooltip title="View Details">
                          <IconButton
                            size="small"
                            onClick={() => setSelectedTransaction(transaction)}
                          >
                            <Visibility />
                          </IconButton>
                        </Tooltip>
                        {transaction.status === 'draft' && (
                          <Tooltip title="Post Transaction">
                            <IconButton
                              size="small"
                              onClick={() => postTransaction(transaction.transaction_id)}
                            >
                              <PlayArrow />
                            </IconButton>
                          </Tooltip>
                        )}
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Box>
      )}

      {tabValue === 1 && (
        <Box>
          {/* Periods Management */}
          <Grid container spacing={3}>
            {periods.map((period) => (
              <Grid item xs={12} md={6} lg={3} key={period.period_id}>
                <Card>
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="center">
                      <Typography variant="h6">{period.period_name}</Typography>
                      <Chip
                        label={period.status.replace('_', ' ')}
                        size="small"
                        color={getPeriodStatusColor(period.status) as any}
                      />
                    </Box>
                    <Divider sx={{ my: 2 }} />
                    <List dense>
                      <ListItem>
                        <ListItemText
                          primary="Period"
                          secondary={`${period.start_date} to ${period.end_date}`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText
                          primary="Opening Balance"
                          secondary={`GHS ${period.opening_balance.toLocaleString()}`}
                        />
                      </ListItem>
                      {period.closing_balance && (
                        <ListItem>
                          <ListItemText
                            primary="Closing Balance"
                            secondary={`GHS ${period.closing_balance.toLocaleString()}`}
                          />
                        </ListItem>
                      )}
                    </List>
                    {period.status === 'open' && (
                      <Box sx={{ mt: 2 }}>
                        <Button
                          fullWidth
                          variant="outlined"
                          onClick={() => {
                            setFilterPeriod(period.period_id);
                            setOpenPeriodDialog(true);
                          }}
                        >
                          Close Period
                        </Button>
                      </Box>
                    )}
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {tabValue === 2 && (
        <Box>
          {/* Analytics Dashboard */}
          <Grid container spacing={3}>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center">
                    <Avatar sx={{ bgcolor: 'primary.main', mr: 2 }}>
                      <TrendingUp />
                    </Avatar>
                    <Box>
                      <Typography variant="h6">85.5%</Typography>
                      <Typography variant="body2" color="textSecondary">
                        Automation Rate
                      </Typography>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center">
                    <Avatar sx={{ bgcolor: 'success.main', mr: 2 }}>
                      <CheckCircle />
                    </Avatar>
                    <Box>
                      <Typography variant="h6">98.5%</Typography>
                      <Typography variant="body2" color="textSecondary">
                        IFRS17 Compliance
                      </Typography>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center">
                    <Avatar sx={{ bgcolor: 'warning.main', mr: 2 }}>
                      <Schedule />
                    </Avatar>
                    <Box>
                      <Typography variant="h6">3 Days</Typography>
                      <Typography variant="body2" color="textSecondary">
                        Avg Close Time
                      </Typography>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Box display="flex" alignItems="center">
                    <Avatar sx={{ bgcolor: 'info.main', mr: 2 }}>
                      <VerifiedUser />
                    </Avatar>
                    <Box>
                      <Typography variant="h6">96%</Typography>
                      <Typography variant="body2" color="textSecondary">
                        Audit Readiness
                      </Typography>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Box>
      )}

      {tabValue === 3 && (
        <Box>
          {/* Reports Section */}
          <Grid container spacing={3}>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>Income Statement</Typography>
                  <Typography variant="body2" color="textSecondary" paragraph>
                    Generate comprehensive income statement with IFRS17 compliance
                  </Typography>
                  <Button
                    fullWidth
                    variant="contained"
                    startIcon={<Assessment />}
                    onClick={() => generateReport('income_statement')}
                  >
                    Generate
                  </Button>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>Balance Sheet</Typography>
                  <Typography variant="body2" color="textSecondary" paragraph>
                    Complete balance sheet with insurance-specific accounts
                  </Typography>
                  <Button
                    fullWidth
                    variant="contained"
                    startIcon={<AccountBalance />}
                    onClick={() => generateReport('balance_sheet')}
                  >
                    Generate
                  </Button>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>Trial Balance</Typography>
                  <Typography variant="body2" color="textSecondary" paragraph>
                    Detailed trial balance with account reconciliation status
                  </Typography>
                  <Button
                    fullWidth
                    variant="contained"
                    startIcon={<CompareArrows />}
                    onClick={() => generateReport('trial_balance')}
                  >
                    Generate
                  </Button>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>Cash Flow Statement</Typography>
                  <Typography variant="body2" color="textSecondary" paragraph>
                    Operating, investing, and financing activities with reconciliation
                  </Typography>
                  <Button
                    fullWidth
                    variant="contained"
                    startIcon={<Timeline />}
                    onClick={() => generateReport('cash_flow')}
                  >
                    Generate
                  </Button>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>Statement of Changes in Equity</Typography>
                  <Typography variant="body2" color="textSecondary" paragraph>
                    Equity movements including dividends and comprehensive income
                  </Typography>
                  <Button
                    fullWidth
                    variant="contained"
                    startIcon={<TrendingUp />}
                    onClick={() => generateReport('equity_changes')}
                  >
                    Generate
                  </Button>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>Complete Financial Package</Typography>
                  <Typography variant="body2" color="textSecondary" paragraph>
                    All five financial statements in one comprehensive report
                  </Typography>
                  <Button
                    fullWidth
                    variant="contained"
                    color="secondary"
                    startIcon={<Description />}
                    onClick={() => generateReport('all')}
                  >
                    Generate All
                  </Button>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Box>
      )}

      {/* New Transaction Dialog */}
      <Dialog open={openTransactionDialog} onClose={() => setOpenTransactionDialog(false)} maxWidth="lg" fullWidth>
        <DialogTitle>
          <Box display="flex" justifyContent="space-between" alignItems="center">
            <Typography variant="h6">Create New GL Transaction</Typography>
            <IconButton onClick={() => setOpenTransactionDialog(false)}>
              <Close />
            </IconButton>
          </Box>
        </DialogTitle>
        <DialogContent>
          <TransactionForm />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenTransactionDialog(false)}>Cancel</Button>
          <Button variant="contained" onClick={createTransaction}>Create Transaction</Button>
        </DialogActions>
      </Dialog>

      {/* Period Close Dialog */}
      <Dialog open={openPeriodDialog} onClose={() => setOpenPeriodDialog(false)}>
        <DialogTitle>Close Accounting Period</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Choose the type of period closure for {periods.find(p => p.period_id === filterPeriod)?.period_name}:
          </DialogContentText>
          <List>
            <ListItem>
              <ListItemIcon><Warning color="warning" /></ListItemIcon>
              <ListItemText
                primary="Soft Close"
                secondary="Allows adjustments but prevents new transactions"
              />
            </ListItem>
            <ListItem>
              <ListItemIcon><Lock color="error" /></ListItemIcon>
              <ListItemText
                primary="Hard Close"
                secondary="Permanently closes the period, no further changes allowed"
              />
            </ListItem>
          </List>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenPeriodDialog(false)}>Cancel</Button>
          <Button onClick={() => closePeriod(filterPeriod, 'soft')} color="warning">Soft Close</Button>
          <Button onClick={() => closePeriod(filterPeriod, 'hard')} color="error">Hard Close</Button>
        </DialogActions>
      </Dialog>

      {/* Snackbar */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
      >
        <Alert onClose={() => setSnackbar({ ...snackbar, open: false })} severity={snackbar.severity}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}