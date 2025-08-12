'use client'

import React, { useState, useEffect } from 'react';
import { IntegratedAccountingProvider, useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';
import {
  Container, Grid, Paper, Typography, Box, Tabs, Tab, Card, CardContent,
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Button, TextField, Dialog, DialogTitle, DialogContent, DialogActions,
  Chip, Avatar, LinearProgress, Divider, List, ListItem, ListItemText,
  ListItemIcon, ListItemAvatar, IconButton, Menu, MenuItem, Alert, Snackbar,
  FormControl, InputLabel, Select, Accordion, AccordionSummary, AccordionDetails,
  Autocomplete, ToggleButton, ToggleButtonGroup, Tooltip, Badge, Stack,
  DialogContentText, Checkbox, FormControlLabel, InputAdornment
} from '@mui/material';
import {
  AccountBalance, TrendingUp, Assessment, Receipt, CreditCard,
  MonetizationOn, PieChart, BarChart, Timeline, AccountTree,
  Business, Calculate, Savings, LocalAtm, SwapHoriz,
  ExpandMore, Add, Edit, Delete, Visibility, GetApp,
  Dashboard, BookOnline, Archive, Assignment, AttachMoney,
  Euro, AccountBalanceWallet, CurrencyExchange, Analytics,
  RequestQuote, AccountBox, Speed, Warning, CheckCircle,
  PostAdd, Book, Balance, Search, FilterList, Print,
  Email, Schedule, Lock, LockOpen, Paid, Payment,
  ReceiptLong, Send, CallReceived, CallMade, Description,
  CheckBox, IndeterminateCheckBox, Person, Store
} from '@mui/icons-material';
import ChartOfAccounts from '@/components/ChartOfAccounts';
import TrialBalance from '@/components/TrialBalance';
import JournalEntry from '@/components/JournalEntry';
import BalancedTrialBalance from '@/components/BalancedTrialBalance';
import GeneralLedger from '@/components/GeneralLedger';
import GeneralLedgerModule from '@/components/GeneralLedgerModule';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`erp-tabpanel-${index}`}
      aria-labelledby={`erp-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

// Main Component with Provider Wrapper
export default function AccountingFinanceERP() {
  return (
    <IntegratedAccountingProvider>
      <ERPContent />
    </IntegratedAccountingProvider>
  );
}

function ERPContent() {
  const { 
    accounts, 
    journalEntries, 
    generalLedger,
    getTrialBalance,
    createJournalEntry,
    postJournalEntry,
    validateJournalEntry,
    getAccountByCode,
    refreshAccounts 
  } = useIntegratedAccounting();
  
  const [tabValue, setTabValue] = useState(0);
  const [openDialog, setOpenDialog] = useState(false);
  const [dialogType, setDialogType] = useState('');
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' as 'success' | 'error' });
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [selectedPeriod, setSelectedPeriod] = useState('current');
  const [filterAccount, setFilterAccount] = useState('');
  const [dateRange, setDateRange] = useState({ start: '2024-08-01', end: '2024-08-31' });

  // AR/AP State
  const [arInvoices, setArInvoices] = useState<any[]>([]);
  const [apInvoices, setApInvoices] = useState<any[]>([]);
  const [selectedInvoices, setSelectedInvoices] = useState<string[]>([]);
  const [paymentMode, setPaymentMode] = useState<'single' | 'batch'>('single');

  useEffect(() => {
    fetchDashboardData();
    fetchARAPData();
    refreshAccounts();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/dashboard/comprehensive');
      const data = await response.json();
      setDashboardData(data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    }
  };

  const fetchARAPData = async () => {
    // Simulate AR/AP data
    setArInvoices([
      {
        id: 'INV-2024-001',
        customer: 'ABC Insurance Brokers',
        amount: 25000,
        dueDate: '2024-09-15',
        status: 'open',
        aging: 5,
        premium_type: 'Motor Insurance',
        policy: 'POL-2024-1001'
      },
      {
        id: 'INV-2024-002',
        customer: 'XYZ Corporate',
        amount: 45000,
        dueDate: '2024-09-10',
        status: 'overdue',
        aging: 10,
        premium_type: 'Property Insurance',
        policy: 'POL-2024-2001'
      }
    ]);

    setApInvoices([
      {
        id: 'BILL-2024-001',
        vendor: 'Reinsurance Co Ltd',
        amount: 150000,
        dueDate: '2024-09-20',
        status: 'pending_approval',
        type: 'Reinsurance Premium',
        contract: 'RE-2024-001'
      },
      {
        id: 'BILL-2024-002',
        vendor: 'Claims Assessment Services',
        amount: 5000,
        dueDate: '2024-09-25',
        status: 'approved',
        type: 'Professional Services',
        claim: 'CLM-2024-2001'
      }
    ]);
  };

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const handleOpenDialog = (type: string) => {
    setDialogType(type);
    setOpenDialog(true);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setDialogType('');
  };

  const showSnackbar = (message: string, severity: 'success' | 'error' = 'success') => {
    setSnackbar({ open: true, message, severity });
  };

  const closeSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  // Dashboard Overview Component
  const DashboardOverview = () => (
    <Grid container spacing={3}>
      {/* Key Financial Metrics */}
      <Grid item xs={12}>
        <Typography variant="h5" gutterBottom sx={{ mb: 3, fontWeight: 'bold', color: '#1976d2' }}>
          Financial Dashboard Overview
        </Typography>
      </Grid>

      {/* Summary Cards */}
      <Grid item xs={12} md={3}>
        <Card sx={{ background: 'linear-gradient(45deg, #1976d2, #42a5f5)', color: 'white' }}>
          <CardContent>
            <Box display="flex" alignItems="center">
              <MonetizationOn sx={{ fontSize: 40, mr: 2 }} />
              <Box>
                <Typography variant="h6">Total Revenue</Typography>
                <Typography variant="h4">
                  GHS {dashboardData?.summary?.total_premium_ghs?.toLocaleString() || '0'}
                </Typography>
              </Box>
            </Box>
          </CardContent>
        </Card>
      </Grid>

      <Grid item xs={12} md={3}>
        <Card sx={{ background: 'linear-gradient(45deg, #2e7d32, #66bb6a)', color: 'white' }}>
          <CardContent>
            <Box display="flex" alignItems="center">
              <TrendingUp sx={{ fontSize: 40, mr: 2 }} />
              <Box>
                <Typography variant="h6">CSM Balance</Typography>
                <Typography variant="h4">
                  GHS {dashboardData?.ifrs17?.total_csm_balance?.toLocaleString() || '0'}
                </Typography>
              </Box>
            </Box>
          </CardContent>
        </Card>
      </Grid>

      <Grid item xs={12} md={3}>
        <Card sx={{ background: 'linear-gradient(45deg, #f57c00, #ffb74d)', color: 'white' }}>
          <CardContent>
            <Box display="flex" alignItems="center">
              <Assessment sx={{ fontSize: 40, mr: 2 }} />
              <Box>
                <Typography variant="h6">Solvency Ratio</Typography>
                <Typography variant="h4">{dashboardData?.solvency?.solvency_ratio || '0'}%</Typography>
              </Box>
            </Box>
          </CardContent>
        </Card>
      </Grid>

      <Grid item xs={12} md={3}>
        <Card sx={{ background: 'linear-gradient(45deg, #7b1fa2, #ba68c8)', color: 'white' }}>
          <CardContent>
            <Box display="flex" alignItems="center">
              <AccountBalance sx={{ fontSize: 40, mr: 2 }} />
              <Box>
                <Typography variant="h6">Total Assets</Typography>
                <Typography variant="h4">
                  GHS {dashboardData?.summary?.total_assets?.toLocaleString() || '0'}
                </Typography>
              </Box>
            </Box>
          </CardContent>
        </Card>
      </Grid>

      {/* Quick Actions */}
      <Grid item xs={12}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6" gutterBottom>Quick Actions</Typography>
          <Box display="flex" gap={2} flexWrap="wrap">
            <Button variant="contained" startIcon={<PostAdd />} onClick={() => handleOpenDialog('journal')}>
              New Journal Entry
            </Button>
            <Button variant="outlined" startIcon={<Receipt />} onClick={() => handleOpenDialog('invoice')}>
              Create Invoice
            </Button>
            <Button variant="outlined" startIcon={<Payment />} onClick={() => handleOpenDialog('payment')}>
              Record Payment
            </Button>
            <Button variant="outlined" startIcon={<Analytics />} onClick={() => handleOpenDialog('report')}>
              Generate Report
            </Button>
          </Box>
        </Paper>
      </Grid>
    </Grid>
  );

  // Using the imported comprehensive GeneralLedgerModule component

  // World-Class Accounts Receivable Component
  const AccountsReceivableModule = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h5" fontWeight="bold">
          Accounts Receivable Management
        </Typography>
        <Box display="flex" gap={2}>
          <Chip 
            label={`${arInvoices.filter(i => i.status === 'overdue').length} Overdue`}
            color="error"
            icon={<Warning />}
          />
          <Chip 
            label={`GHS ${arInvoices.reduce((sum, inv) => sum + inv.amount, 0).toLocaleString()} Outstanding`}
            color="primary"
            icon={<AttachMoney />}
          />
        </Box>
      </Box>

      <Grid container spacing={3}>
        {/* AR Summary Cards */}
        <Grid item xs={12} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
            <CardContent>
              <Typography variant="h6" color="white">Current</Typography>
              <Typography variant="h4" color="white">
                GHS 125,000
              </Typography>
              <Typography variant="body2" color="rgba(255,255,255,0.8)">
                0-30 days
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' }}>
            <CardContent>
              <Typography variant="h6" color="white">31-60 Days</Typography>
              <Typography variant="h4" color="white">
                GHS 45,000
              </Typography>
              <Typography variant="body2" color="rgba(255,255,255,0.8)">
                5 invoices
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' }}>
            <CardContent>
              <Typography variant="h6" color="white">61-90 Days</Typography>
              <Typography variant="h4" color="white">
                GHS 20,000
              </Typography>
              <Typography variant="body2" color="rgba(255,255,255,0.8)">
                2 invoices
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card sx={{ background: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)' }}>
            <CardContent>
              <Typography variant="h6" color="white">&gt;90 Days</Typography>
              <Typography variant="h4" color="white">
                GHS 10,000
              </Typography>
              <Typography variant="body2" color="rgba(255,255,255,0.8)">
                1 invoice
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* AR Actions Bar */}
        <Grid item xs={12}>
          <Paper sx={{ p: 2 }}>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Box display="flex" gap={2}>
                <Button variant="contained" startIcon={<Add />}>
                  New Invoice
                </Button>
                <Button variant="outlined" startIcon={<Payment />}>
                  Record Payment
                </Button>
                <Button variant="outlined" startIcon={<Email />}>
                  Send Reminders
                </Button>
                <Button variant="outlined" startIcon={<Description />}>
                  Generate Statement
                </Button>
              </Box>
              
              <ToggleButtonGroup
                value={paymentMode}
                exclusive
                onChange={(e, val) => val && setPaymentMode(val)}
                size="small"
              >
                <ToggleButton value="single">Single</ToggleButton>
                <ToggleButton value="batch">Batch</ToggleButton>
              </ToggleButtonGroup>
            </Box>
          </Paper>
        </Grid>

        {/* AR Invoices Table */}
        <Grid item xs={12}>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow sx={{ bgcolor: 'primary.main' }}>
                  <TableCell padding="checkbox">
                    <Checkbox 
                      color="default"
                      sx={{ color: 'white' }}
                    />
                  </TableCell>
                  <TableCell sx={{ color: 'white' }}>Invoice #</TableCell>
                  <TableCell sx={{ color: 'white' }}>Customer</TableCell>
                  <TableCell sx={{ color: 'white' }}>Policy/Product</TableCell>
                  <TableCell sx={{ color: 'white' }}>Amount</TableCell>
                  <TableCell sx={{ color: 'white' }}>Due Date</TableCell>
                  <TableCell sx={{ color: 'white' }}>Aging</TableCell>
                  <TableCell sx={{ color: 'white' }}>Status</TableCell>
                  <TableCell sx={{ color: 'white' }}>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {arInvoices.map((invoice) => (
                  <TableRow key={invoice.id} hover>
                    <TableCell padding="checkbox">
                      <Checkbox 
                        checked={selectedInvoices.includes(invoice.id)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedInvoices([...selectedInvoices, invoice.id]);
                          } else {
                            setSelectedInvoices(selectedInvoices.filter(id => id !== invoice.id));
                          }
                        }}
                      />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" fontWeight="bold">
                        {invoice.id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Box display="flex" alignItems="center">
                        <Avatar sx={{ width: 30, height: 30, mr: 1 }}>
                          <Person />
                        </Avatar>
                        <Box>
                          <Typography variant="body2">{invoice.customer}</Typography>
                          <Typography variant="caption" color="textSecondary">
                            Premium Account
                          </Typography>
                        </Box>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Box>
                        <Typography variant="body2">{invoice.premium_type}</Typography>
                        <Typography variant="caption" color="textSecondary">
                          {invoice.policy}
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body1" fontWeight="bold">
                        GHS {invoice.amount.toLocaleString()}
                      </Typography>
                    </TableCell>
                    <TableCell>{invoice.dueDate}</TableCell>
                    <TableCell>
                      <Chip 
                        label={`${invoice.aging} days`}
                        size="small"
                        color={invoice.aging > 30 ? 'error' : 'default'}
                      />
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={invoice.status}
                        size="small"
                        color={invoice.status === 'overdue' ? 'error' : 'success'}
                        variant={invoice.status === 'overdue' ? 'filled' : 'outlined'}
                      />
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={1}>
                        <Tooltip title="View Details">
                          <IconButton size="small">
                            <Visibility />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Send Reminder">
                          <IconButton size="small">
                            <Email />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Record Payment">
                          <IconButton size="small">
                            <Payment />
                          </IconButton>
                        </Tooltip>
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Grid>

        {/* Collection Analytics */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>Collection Performance</Typography>
              <List>
                <ListItem>
                  <ListItemText 
                    primary="Average Days to Payment"
                    secondary="23 days"
                  />
                  <Chip label="↓ 5%" color="success" size="small" />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="Collection Rate"
                    secondary="94.5%"
                  />
                  <Chip label="↑ 2%" color="success" size="small" />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="Bad Debt Rate"
                    secondary="0.8%"
                  />
                  <Chip label="Stable" size="small" />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>Top Debtors</Typography>
              <List>
                <ListItem>
                  <ListItemAvatar>
                    <Avatar><Business /></Avatar>
                  </ListItemAvatar>
                  <ListItemText 
                    primary="ABC Insurance Brokers"
                    secondary="GHS 125,000 outstanding"
                  />
                </ListItem>
                <ListItem>
                  <ListItemAvatar>
                    <Avatar><Store /></Avatar>
                  </ListItemAvatar>
                  <ListItemText 
                    primary="XYZ Corporate"
                    secondary="GHS 85,000 outstanding"
                  />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );

  // World-Class Accounts Payable Component
  const AccountsPayableModule = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h5" fontWeight="bold">
          Accounts Payable Management
        </Typography>
        <Box display="flex" gap={2}>
          <Chip 
            label={`${apInvoices.filter(i => i.status === 'pending_approval').length} Pending Approval`}
            color="warning"
            icon={<Schedule />}
          />
          <Chip 
            label={`GHS ${apInvoices.reduce((sum, inv) => sum + inv.amount, 0).toLocaleString()} To Pay`}
            color="primary"
            icon={<Payment />}
          />
        </Box>
      </Box>

      <Grid container spacing={3}>
        {/* AP Summary Cards */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography variant="h6">Due Today</Typography>
                  <Typography variant="h4" color="error">
                    GHS 25,000
                  </Typography>
                </Box>
                <Warning color="error" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography variant="h6">Due This Week</Typography>
                  <Typography variant="h4" color="warning.main">
                    GHS 75,000
                  </Typography>
                </Box>
                <Schedule color="warning" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography variant="h6">Due This Month</Typography>
                  <Typography variant="h4">
                    GHS 155,000
                  </Typography>
                </Box>
                <AttachMoney color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography variant="h6">Available Cash</Typography>
                  <Typography variant="h4" color="success.main">
                    GHS 500,000
                  </Typography>
                </Box>
                <AccountBalanceWallet color="success" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* AP Actions Bar */}
        <Grid item xs={12}>
          <Paper sx={{ p: 2 }}>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Box display="flex" gap={2}>
                <Button variant="contained" startIcon={<Add />}>
                  New Bill
                </Button>
                <Button variant="outlined" startIcon={<Send />}>
                  Process Payments
                </Button>
                <Button 
                  variant="outlined" 
                  startIcon={<CheckBox />}
                  disabled={selectedInvoices.length === 0}
                >
                  Approve Selected ({selectedInvoices.length})
                </Button>
                <Button variant="outlined" startIcon={<Print />}>
                  Payment Run Report
                </Button>
              </Box>
              
              <FormControl size="small" sx={{ minWidth: 200 }}>
                <InputLabel>Payment Method</InputLabel>
                <Select label="Payment Method" defaultValue="eft">
                  <MenuItem value="eft">EFT Transfer</MenuItem>
                  <MenuItem value="cheque">Cheque</MenuItem>
                  <MenuItem value="momo">Mobile Money</MenuItem>
                  <MenuItem value="cash">Cash</MenuItem>
                </Select>
              </FormControl>
            </Box>
          </Paper>
        </Grid>

        {/* AP Bills Table */}
        <Grid item xs={12}>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow sx={{ bgcolor: 'secondary.main' }}>
                  <TableCell padding="checkbox">
                    <Checkbox 
                      color="default"
                      sx={{ color: 'white' }}
                    />
                  </TableCell>
                  <TableCell sx={{ color: 'white' }}>Bill #</TableCell>
                  <TableCell sx={{ color: 'white' }}>Vendor</TableCell>
                  <TableCell sx={{ color: 'white' }}>Type</TableCell>
                  <TableCell sx={{ color: 'white' }}>Reference</TableCell>
                  <TableCell sx={{ color: 'white' }}>Amount</TableCell>
                  <TableCell sx={{ color: 'white' }}>Due Date</TableCell>
                  <TableCell sx={{ color: 'white' }}>Status</TableCell>
                  <TableCell sx={{ color: 'white' }}>Approval</TableCell>
                  <TableCell sx={{ color: 'white' }}>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {apInvoices.map((bill) => (
                  <TableRow key={bill.id} hover>
                    <TableCell padding="checkbox">
                      <Checkbox />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" fontWeight="bold">
                        {bill.id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Box display="flex" alignItems="center">
                        <Avatar sx={{ width: 30, height: 30, mr: 1, bgcolor: 'secondary.main' }}>
                          <Business />
                        </Avatar>
                        <Typography variant="body2">{bill.vendor}</Typography>
                      </Box>
                    </TableCell>
                    <TableCell>{bill.type}</TableCell>
                    <TableCell>
                      <Typography variant="caption">
                        {bill.contract || bill.claim || '-'}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body1" fontWeight="bold">
                        GHS {bill.amount.toLocaleString()}
                      </Typography>
                    </TableCell>
                    <TableCell>{bill.dueDate}</TableCell>
                    <TableCell>
                      <Chip 
                        label={bill.status}
                        size="small"
                        color={
                          bill.status === 'pending_approval' ? 'warning' : 
                          bill.status === 'approved' ? 'success' : 'default'
                        }
                      />
                    </TableCell>
                    <TableCell>
                      {bill.status === 'pending_approval' ? (
                        <Box display="flex" gap={1}>
                          <IconButton size="small" color="success">
                            <CheckCircle />
                          </IconButton>
                          <IconButton size="small" color="error">
                            <Delete />
                          </IconButton>
                        </Box>
                      ) : (
                        <CheckCircle color="success" />
                      )}
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={1}>
                        <Tooltip title="View Details">
                          <IconButton size="small">
                            <Visibility />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Edit">
                          <IconButton size="small">
                            <Edit />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="Process Payment">
                          <IconButton size="small" color="primary">
                            <Send />
                          </IconButton>
                        </Tooltip>
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Grid>

        {/* Payment Schedule */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>Payment Schedule</Typography>
              <List>
                <ListItem>
                  <ListItemIcon>
                    <Schedule color="error" />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Reinsurance Premium"
                    secondary="Due Today - GHS 150,000"
                  />
                  <Button size="small" variant="contained" color="error">
                    Pay Now
                  </Button>
                </ListItem>
                <ListItem>
                  <ListItemIcon>
                    <Schedule color="warning" />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Professional Services"
                    secondary="Due in 5 days - GHS 5,000"
                  />
                  <Button size="small" variant="outlined">
                    Schedule
                  </Button>
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Vendor Analysis */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>Top Vendors</Typography>
              <List>
                <ListItem>
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'primary.main' }}>R</Avatar>
                  </ListItemAvatar>
                  <ListItemText 
                    primary="Reinsurance Co Ltd"
                    secondary="GHS 1,250,000 YTD"
                  />
                  <Chip label="Strategic" color="primary" size="small" />
                </ListItem>
                <ListItem>
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'secondary.main' }}>C</Avatar>
                  </ListItemAvatar>
                  <ListItemText 
                    primary="Claims Assessment Services"
                    secondary="GHS 125,000 YTD"
                  />
                  <Chip label="Preferred" size="small" />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );

  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4 }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Typography variant="h4" gutterBottom>
          Enterprise Resource Planning (ERP) - Financial Management System
        </Typography>
        <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
          IFRS17 Compliant • NIC Ghana Regulatory Reporting • Real-time Financial Analytics
        </Typography>
        
        <Tabs value={tabValue} onChange={handleTabChange} variant="scrollable" scrollButtons="auto">
          <Tab icon={<Dashboard />} label="Dashboard" />
          <Tab icon={<Book />} label="General Ledger" />
          <Tab icon={<CallReceived />} label="Accounts Receivable" />
          <Tab icon={<CallMade />} label="Accounts Payable" />
          <Tab icon={<AccountTree />} label="Chart of Accounts" />
          <Tab icon={<PostAdd />} label="Journal Entry" />
          <Tab icon={<Balance />} label="Trial Balance" />
        </Tabs>
      </Box>

      <TabPanel value={tabValue} index={0}>
        <DashboardOverview />
      </TabPanel>

      <TabPanel value={tabValue} index={1}>
        <GeneralLedgerModule />
      </TabPanel>

      <TabPanel value={tabValue} index={2}>
        <AccountsReceivableModule />
      </TabPanel>

      <TabPanel value={tabValue} index={3}>
        <AccountsPayableModule />
      </TabPanel>

      <TabPanel value={tabValue} index={4}>
        <ChartOfAccounts />
      </TabPanel>

      <TabPanel value={tabValue} index={5}>
        <JournalEntry />
      </TabPanel>

      <TabPanel value={tabValue} index={6}>
        <BalancedTrialBalance />
      </TabPanel>

      {/* Snackbar for notifications */}
      <Snackbar 
        open={snackbar.open} 
        autoHideDuration={6000} 
        onClose={closeSnackbar}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert onClose={closeSnackbar} severity={snackbar.severity} sx={{ width: '100%' }}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Container>
  );
}