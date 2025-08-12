'use client'

import React, { useState, useEffect } from 'react';
import { useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';
import {
  Box, Typography, Paper, Grid, Button, TextField, Dialog, DialogTitle, 
  DialogContent, DialogActions, Table, TableBody, TableCell, TableContainer, 
  TableHead, TableRow, Chip, IconButton, Accordion, AccordionSummary, 
  AccordionDetails, Alert, Tabs, Tab, FormControl, InputLabel, Select, 
  MenuItem, Tooltip, Card, CardContent, LinearProgress, Divider,
  List, ListItem, ListItemText, ListItemIcon, Badge, Switch,
  FormControlLabel, InputAdornment, ToggleButton, ToggleButtonGroup
} from '@mui/material';
import {
  AccountTree, ExpandMore, Add, Edit, Delete, Search, FilterList,
  AccountBalance, TrendingUp, AttachMoney, Receipt, CreditCard,
  MonetizationOn, AccountBalanceWallet, Euro, LocalAtm, SwapHoriz,
  CheckCircle, Warning, Info, GetApp, Upload, Visibility,
  Lock, LockOpen, Timeline, Assessment, BookOnline, Assignment
} from '@mui/icons-material';

interface Account {
  account_code: string;
  account_name: string;
  account_type: 'Asset' | 'Liability' | 'Equity' | 'Revenue' | 'Expense';
  parent_account?: string;
  ifrs17_category?: string;
  is_control_account?: boolean;
  description?: string;
  normal_balance: 'Debit' | 'Credit';
  is_active: boolean;
  balance?: number;
  ytd_movement?: number;
  mtd_movement?: number;
  children?: Account[];
}

interface ChartOfAccountsProps {
  onAccountSelect?: (account: Account) => void;
}

export default function ChartOfAccounts({ onAccountSelect }: ChartOfAccountsProps) {
  const { 
    accounts: contextAccounts, 
    getAccountByCode, 
    updateAccountBalance,
    createAccount,
    updateAccount,
    deleteAccount,
    loading: contextLoading,
    error: contextError
  } = useIntegratedAccounting();
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [filteredAccounts, setFilteredAccounts] = useState<Account[]>([]);
  const [selectedAccount, setSelectedAccount] = useState<Account | null>(null);
  const [openDialog, setOpenDialog] = useState(false);
  const [dialogMode, setDialogMode] = useState<'add' | 'edit' | 'view'>('add');
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');
  const [viewMode, setViewMode] = useState<'hierarchy' | 'flat' | 'ifrs17'>('hierarchy');
  const [tabValue, setTabValue] = useState(0);
  const [loading, setLoading] = useState(false);
  
  // Form state for new/edit account
  const [formData, setFormData] = useState({
    account_code: '',
    account_name: '',
    account_type: 'Asset' as Account['account_type'],
    parent_account: '',
    description: '',
    ifrs17_category: '',
    is_control_account: false,
    is_active: true,
    opening_balance: 0
  });

  // IFRS17-compliant Chart of Accounts now comes from context
  // Commenting out local defaultAccounts as we use context data
  /* const defaultAccounts: Account[] = [
    // ASSETS (1000 series)
    {
      account_code: '1000',
      account_name: 'ASSETS',
      account_type: 'Asset',
      is_control_account: true,
      normal_balance: 'Debit',
      is_active: true,
      description: 'Total Assets',
      children: [
        {
          account_code: '1100',
          account_name: 'Cash and Cash Equivalents',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          balance: 5250000,
          children: [
            {
              account_code: '1110',
              account_name: 'Cash in Bank - Operating',
              account_type: 'Asset',
              parent_account: '1100',
              normal_balance: 'Debit',
              is_active: true,
              balance: 3500000
            },
            {
              account_code: '1120',
              account_name: 'Cash in Bank - Premium Collection',
              account_type: 'Asset',
              parent_account: '1100',
              normal_balance: 'Debit',
              is_active: true,
              balance: 1500000
            },
            {
              account_code: '1130',
              account_name: 'Mobile Money Wallets',
              account_type: 'Asset',
              parent_account: '1100',
              normal_balance: 'Debit',
              is_active: true,
              balance: 250000,
              description: 'MTN MoMo, Vodafone Cash, AirtelTigo'
            }
          ]
        },
        {
          account_code: '1200',
          account_name: 'Investments',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          balance: 45000000,
          children: [
            {
              account_code: '1210',
              account_name: 'Government Securities',
              account_type: 'Asset',
              parent_account: '1200',
              normal_balance: 'Debit',
              is_active: true,
              balance: 30000000
            },
            {
              account_code: '1220',
              account_name: 'Corporate Bonds',
              account_type: 'Asset',
              parent_account: '1200',
              normal_balance: 'Debit',
              is_active: true,
              balance: 10000000
            },
            {
              account_code: '1230',
              account_name: 'Equity Securities',
              account_type: 'Asset',
              parent_account: '1200',
              normal_balance: 'Debit',
              is_active: true,
              balance: 5000000
            }
          ]
        },
        {
          account_code: '1300',
          account_name: 'Insurance Contract Assets',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          ifrs17_category: 'Insurance_Asset',
          balance: 12500000,
          description: 'IFRS17 Insurance Contract Assets',
          children: [
            {
              account_code: '1310',
              account_name: 'Premiums Receivable',
              account_type: 'Asset',
              parent_account: '1300',
              normal_balance: 'Debit',
              is_active: true,
              balance: 8500000
            },
            {
              account_code: '1320',
              account_name: 'Acquisition Costs Asset',
              account_type: 'Asset',
              parent_account: '1300',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Acquisition_Asset',
              balance: 2000000
            },
            {
              account_code: '1330',
              account_name: 'Insurance Contract Asset - PAA',
              account_type: 'Asset',
              parent_account: '1300',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'PAA_Asset',
              balance: 2000000
            }
          ]
        },
        {
          account_code: '1400',
          account_name: 'Reinsurance Contract Assets',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          ifrs17_category: 'Reinsurance_Asset',
          balance: 8750000,
          description: 'IFRS17 Reinsurance Held Assets',
          children: [
            {
              account_code: '1410',
              account_name: 'Reinsurance CSM Asset',
              account_type: 'Asset',
              parent_account: '1400',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Reinsurance_CSM',
              balance: 3500000
            },
            {
              account_code: '1420',
              account_name: 'Reinsurance LIC Asset',
              account_type: 'Asset',
              parent_account: '1400',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Reinsurance_LIC',
              balance: 2750000
            },
            {
              account_code: '1430',
              account_name: 'Reinsurance Recoveries Receivable',
              account_type: 'Asset',
              parent_account: '1400',
              normal_balance: 'Debit',
              is_active: true,
              balance: 2500000
            }
          ]
        }
      ]
    },
    // LIABILITIES (2000 series)
    {
      account_code: '2000',
      account_name: 'LIABILITIES',
      account_type: 'Liability',
      is_control_account: true,
      normal_balance: 'Credit',
      is_active: true,
      description: 'Total Liabilities',
      children: [
        {
          account_code: '2100',
          account_name: 'Insurance Contract Liabilities',
          account_type: 'Liability',
          parent_account: '2000',
          normal_balance: 'Credit',
          is_active: true,
          ifrs17_category: 'Insurance_Liability',
          balance: 85000000,
          description: 'IFRS17 Insurance Contract Liabilities',
          children: [
            {
              account_code: '2110',
              account_name: 'CSM Liability',
              account_type: 'Liability',
              parent_account: '2100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'CSM',
              balance: 25000000,
              description: 'Contractual Service Margin'
            },
            {
              account_code: '2115',
              account_name: 'Loss Component',
              account_type: 'Liability',
              parent_account: '2100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'Loss_Component',
              balance: 1500000,
              description: 'Onerous Contract Loss Component'
            },
            {
              account_code: '2120',
              account_name: 'Risk Adjustment Liability',
              account_type: 'Liability',
              parent_account: '2100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'RA',
              balance: 8500000,
              description: 'Non-Financial Risk Adjustment'
            },
            {
              account_code: '2125',
              account_name: 'Best Estimate Liability',
              account_type: 'Liability',
              parent_account: '2100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'BEL',
              balance: 35000000,
              description: 'Present Value of Future Cash Flows'
            },
            {
              account_code: '2130',
              account_name: 'Liability for Incurred Claims',
              account_type: 'Liability',
              parent_account: '2100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'LIC',
              balance: 15000000,
              children: [
                {
                  account_code: '2131',
                  account_name: 'Outstanding Claims Reserve',
                  account_type: 'Liability',
                  parent_account: '2130',
                  normal_balance: 'Credit',
                  is_active: true,
                  balance: 10000000
                },
                {
                  account_code: '2132',
                  account_name: 'IBNR Reserve',
                  account_type: 'Liability',
                  parent_account: '2130',
                  normal_balance: 'Credit',
                  is_active: true,
                  balance: 5000000,
                  description: 'Incurred But Not Reported'
                }
              ]
            }
          ]
        },
        {
          account_code: '2200',
          account_name: 'Other Financial Liabilities',
          account_type: 'Liability',
          parent_account: '2000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 8000000,
          children: [
            {
              account_code: '2210',
              account_name: 'Accounts Payable',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              balance: 3200000
            },
            {
              account_code: '2220',
              account_name: 'Accrued Expenses',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              balance: 1800000
            },
            {
              account_code: '2230',
              account_name: 'Reinsurance Payables',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              balance: 2000000
            },
            {
              account_code: '2240',
              account_name: 'Commission Payables',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              balance: 1000000
            }
          ]
        }
      ]
    },
    // EQUITY (3000 series)
    {
      account_code: '3000',
      account_name: 'EQUITY',
      account_type: 'Equity',
      is_control_account: true,
      normal_balance: 'Credit',
      is_active: true,
      description: 'Total Equity',
      children: [
        {
          account_code: '3100',
          account_name: 'Share Capital',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 15000000
        },
        {
          account_code: '3200',
          account_name: 'Retained Earnings',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 8000000
        },
        {
          account_code: '3300',
          account_name: 'Other Comprehensive Income',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 2000000,
          children: [
            {
              account_code: '3310',
              account_name: 'Insurance Finance - OCI',
              account_type: 'Equity',
              parent_account: '3300',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'OCI_Insurance',
              balance: 1500000,
              description: 'IFRS17 OCI Option'
            },
            {
              account_code: '3320',
              account_name: 'Investment Revaluation Reserve',
              account_type: 'Equity',
              parent_account: '3300',
              normal_balance: 'Credit',
              is_active: true,
              balance: 500000
            }
          ]
        },
        {
          account_code: '3400',
          account_name: 'General Reserves',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 5000000
        }
      ]
    },
    // REVENUE (4000 series)
    {
      account_code: '4000',
      account_name: 'REVENUE',
      account_type: 'Revenue',
      is_control_account: true,
      normal_balance: 'Credit',
      is_active: true,
      description: 'Total Revenue',
      children: [
        {
          account_code: '4100',
          account_name: 'Insurance Revenue',
          account_type: 'Revenue',
          parent_account: '4000',
          normal_balance: 'Credit',
          is_active: true,
          ifrs17_category: 'Insurance_Revenue',
          balance: 25000000,
          description: 'IFRS17 Insurance Revenue',
          children: [
            {
              account_code: '4110',
              account_name: 'Insurance Revenue - CSM Release',
              account_type: 'Revenue',
              parent_account: '4100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'CSM_Release',
              balance: 18500000,
              description: 'Service Pattern Release'
            },
            {
              account_code: '4120',
              account_name: 'Insurance Revenue - Risk Adjustment Release',
              account_type: 'Revenue',
              parent_account: '4100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'RA_Release',
              balance: 4500000
            },
            {
              account_code: '4130',
              account_name: 'Insurance Revenue - Experience Adjustments',
              account_type: 'Revenue',
              parent_account: '4100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'Experience_Adj',
              balance: 2000000
            }
          ]
        },
        {
          account_code: '4200',
          account_name: 'Reinsurance Revenue',
          account_type: 'Revenue',
          parent_account: '4000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 3500000,
          children: [
            {
              account_code: '4210',
              account_name: 'Ceding Commission Income',
              account_type: 'Revenue',
              parent_account: '4200',
              normal_balance: 'Credit',
              is_active: true,
              balance: 2500000
            },
            {
              account_code: '4220',
              account_name: 'Reinsurance Recoveries',
              account_type: 'Revenue',
              parent_account: '4200',
              normal_balance: 'Credit',
              is_active: true,
              balance: 1000000
            }
          ]
        },
        {
          account_code: '4300',
          account_name: 'Investment Income',
          account_type: 'Revenue',
          parent_account: '4000',
          normal_balance: 'Credit',
          is_active: true,
          balance: 3250000,
          children: [
            {
              account_code: '4310',
              account_name: 'Interest Income',
              account_type: 'Revenue',
              parent_account: '4300',
              normal_balance: 'Credit',
              is_active: true,
              balance: 2000000
            },
            {
              account_code: '4320',
              account_name: 'Dividend Income',
              account_type: 'Revenue',
              parent_account: '4300',
              normal_balance: 'Credit',
              is_active: true,
              balance: 750000
            },
            {
              account_code: '4330',
              account_name: 'Realized Gains',
              account_type: 'Revenue',
              parent_account: '4300',
              normal_balance: 'Credit',
              is_active: true,
              balance: 500000
            }
          ]
        }
      ]
    },
    // EXPENSES (5000 series)
    {
      account_code: '5000',
      account_name: 'EXPENSES',
      account_type: 'Expense',
      is_control_account: true,
      normal_balance: 'Debit',
      is_active: true,
      description: 'Total Expenses',
      children: [
        {
          account_code: '5100',
          account_name: 'Insurance Service Expenses',
          account_type: 'Expense',
          parent_account: '5000',
          normal_balance: 'Debit',
          is_active: true,
          ifrs17_category: 'Insurance_Expense',
          balance: 18000000,
          children: [
            {
              account_code: '5110',
              account_name: 'Claims and Benefits Incurred',
              account_type: 'Expense',
              parent_account: '5100',
              normal_balance: 'Debit',
              is_active: true,
              balance: 15250000
            },
            {
              account_code: '5120',
              account_name: 'Claims Handling Costs',
              account_type: 'Expense',
              parent_account: '5100',
              normal_balance: 'Debit',
              is_active: true,
              balance: 1250000
            },
            {
              account_code: '5140',
              account_name: 'Losses on Onerous Contracts',
              account_type: 'Expense',
              parent_account: '5100',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Onerous_Loss',
              balance: 1500000
            }
          ]
        },
        {
          account_code: '5200',
          account_name: 'Insurance Acquisition Expenses',
          account_type: 'Expense',
          parent_account: '5000',
          normal_balance: 'Debit',
          is_active: true,
          balance: 4500000,
          children: [
            {
              account_code: '5210',
              account_name: 'Commission Expenses',
              account_type: 'Expense',
              parent_account: '5200',
              normal_balance: 'Debit',
              is_active: true,
              balance: 3000000
            },
            {
              account_code: '5220',
              account_name: 'Underwriting Expenses',
              account_type: 'Expense',
              parent_account: '5200',
              normal_balance: 'Debit',
              is_active: true,
              balance: 1000000
            },
            {
              account_code: '5230',
              account_name: 'Policy Administration Expenses',
              account_type: 'Expense',
              parent_account: '5200',
              normal_balance: 'Debit',
              is_active: true,
              balance: 500000
            }
          ]
        },
        {
          account_code: '5300',
          account_name: 'Finance Costs',
          account_type: 'Expense',
          parent_account: '5000',
          normal_balance: 'Debit',
          is_active: true,
          balance: 1500000,
          children: [
            {
              account_code: '5310',
              account_name: 'Insurance Finance Costs',
              account_type: 'Expense',
              parent_account: '5300',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Insurance_Finance',
              balance: 1050000,
              description: 'Discount Unwinding'
            },
            {
              account_code: '5320',
              account_name: 'Investment Management Costs',
              account_type: 'Expense',
              parent_account: '5300',
              normal_balance: 'Debit',
              is_active: true,
              balance: 450000
            }
          ]
        },
        {
          account_code: '5400',
          account_name: 'Operating Expenses',
          account_type: 'Expense',
          parent_account: '5000',
          normal_balance: 'Debit',
          is_active: true,
          balance: 6500000,
          children: [
            {
              account_code: '5410',
              account_name: 'Staff Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              balance: 4000000
            },
            {
              account_code: '5420',
              account_name: 'Technology Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              balance: 1500000
            },
            {
              account_code: '5430',
              account_name: 'Regulatory Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              balance: 500000,
              description: 'NIC Levies & Compliance'
            },
            {
              account_code: '5440',
              account_name: 'Occupancy Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              balance: 500000
            }
          ]
        }
      ]
    }
  ]; */

  useEffect(() => {
    // Load accounts from context
    if (contextAccounts && contextAccounts.length > 0) {
      setAccounts(contextAccounts);
    } else {
      loadAccounts();
    }
  }, [contextAccounts]);

  useEffect(() => {
    filterAccounts();
  }, [searchTerm, filterType, accounts]);

  const loadAccounts = async () => {
    setLoading(true);
    try {
      // In production, would fetch from API
      // const response = await fetch('http://localhost:9000/api/v1/accounts');
      // const data = await response.json();
      // setAccounts(data);
      
      // Use context accounts
      if (contextAccounts && contextAccounts.length > 0) {
        setAccounts(contextAccounts);
      }
    } catch (error) {
      console.error('Error loading accounts:', error);
      if (contextAccounts && contextAccounts.length > 0) {
        setAccounts(contextAccounts);
      }
    } finally {
      setLoading(false);
    }
  };

  const filterAccounts = () => {
    let filtered = [...accounts];

    // Apply search filter
    if (searchTerm) {
      filtered = filterAccountsRecursive(filtered, searchTerm.toLowerCase());
    }

    // Apply type filter
    if (filterType !== 'all') {
      if (filterType === 'ifrs17') {
        filtered = filterIFRS17Accounts(filtered);
      } else {
        filtered = filtered.filter(acc => acc.account_type === filterType);
      }
    }

    setFilteredAccounts(filtered);
  };

  const filterAccountsRecursive = (accountList: Account[], term: string): Account[] => {
    return accountList.reduce((acc: Account[], account) => {
      const matchesSearch = 
        account.account_code.toLowerCase().includes(term) ||
        account.account_name.toLowerCase().includes(term) ||
        account.description?.toLowerCase().includes(term);

      if (matchesSearch) {
        acc.push({ ...account });
      } else if (account.children) {
        const filteredChildren = filterAccountsRecursive(account.children, term);
        if (filteredChildren.length > 0) {
          acc.push({ ...account, children: filteredChildren });
        }
      }
      return acc;
    }, []);
  };

  const filterIFRS17Accounts = (accountList: Account[]): Account[] => {
    return accountList.reduce((acc: Account[], account) => {
      if (account.ifrs17_category) {
        acc.push({ ...account });
      } else if (account.children) {
        const filteredChildren = filterIFRS17Accounts(account.children);
        if (filteredChildren.length > 0) {
          acc.push({ ...account, children: filteredChildren });
        }
      }
      return acc;
    }, []);
  };

  const handleAccountClick = (account: Account) => {
    setSelectedAccount(account);
    if (onAccountSelect) {
      onAccountSelect(account);
    }
  };

  const handleAddAccount = () => {
    setSelectedAccount(null);
    setDialogMode('add');
    setFormData({
      account_code: '',
      account_name: '',
      account_type: 'Asset',
      parent_account: '',
      description: '',
      ifrs17_category: '',
      is_control_account: false,
      is_active: true,
      opening_balance: 0
    });
    setOpenDialog(true);
  };

  const handleEditAccount = (account: Account) => {
    setSelectedAccount(account);
    setDialogMode('edit');
    setFormData({
      account_code: account.account_code,
      account_name: account.account_name,
      account_type: account.account_type,
      parent_account: account.parent_account || '',
      description: account.description || '',
      ifrs17_category: account.ifrs17_category || '',
      is_control_account: account.is_control_account || false,
      is_active: account.is_active,
      opening_balance: account.balance || 0
    });
    setOpenDialog(true);
  };

  const handleViewAccount = (account: Account) => {
    setSelectedAccount(account);
    setDialogMode('view');
    setOpenDialog(true);
  };

  const handleSaveAccount = async () => {
    setLoading(true);
    
    try {
      if (dialogMode === 'add') {
        // Create new account with automatic Trial Balance initialization
        const newAccount: any = {
          ...formData,
          normal_balance: formData.account_type === 'Asset' || formData.account_type === 'Expense' ? 'Debit' : 'Credit',
          balance: formData.opening_balance,
          opening_balance_dr: formData.account_type === 'Asset' || formData.account_type === 'Expense' ? formData.opening_balance : 0,
          opening_balance_cr: formData.account_type === 'Liability' || formData.account_type === 'Equity' || formData.account_type === 'Revenue' ? formData.opening_balance : 0,
          closing_balance_dr: formData.account_type === 'Asset' || formData.account_type === 'Expense' ? formData.opening_balance : 0,
          closing_balance_cr: formData.account_type === 'Liability' || formData.account_type === 'Equity' || formData.account_type === 'Revenue' ? formData.opening_balance : 0
        };
        
        const success = await createAccount(newAccount);
        if (success) {
          setOpenDialog(false);
          // Account automatically appears in Trial Balance due to shared context
          alert('Account created successfully! It will now appear in both Chart of Accounts and Trial Balance.');
        } else {
          alert(contextError || 'Failed to create account');
        }
      } else if (dialogMode === 'edit' && selectedAccount) {
        // Update existing account
        const updates = {
          ...formData,
          balance: formData.opening_balance
        };
        
        const success = await updateAccount(selectedAccount.account_code, updates);
        if (success) {
          setOpenDialog(false);
          alert('Account updated successfully!');
        } else {
          alert(contextError || 'Failed to update account');
        }
      }
    } catch (error) {
      console.error('Error saving account:', error);
      alert('An error occurred while saving the account');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteAccount = async (account: Account) => {
    if (confirm(`Are you sure you want to delete account ${account.account_code} - ${account.account_name}?`)) {
      const success = await deleteAccount(account.account_code);
      if (success) {
        alert('Account deleted successfully!');
      } else {
        alert(contextError || 'Failed to delete account');
      }
    }
  };

  const getAccountTypeIcon = (type: string) => {
    switch (type) {
      case 'Asset': return <AccountBalance color="primary" />;
      case 'Liability': return <CreditCard color="error" />;
      case 'Equity': return <AccountBalanceWallet color="success" />;
      case 'Revenue': return <TrendingUp color="info" />;
      case 'Expense': return <Receipt color="warning" />;
      default: return <AttachMoney />;
    }
  };

  const getAccountTypeColor = (type: string) => {
    switch (type) {
      case 'Asset': return 'primary';
      case 'Liability': return 'error';
      case 'Equity': return 'success';
      case 'Revenue': return 'info';
      case 'Expense': return 'warning';
      default: return 'default';
    }
  };

  const renderHierarchicalView = (accountList: Account[], level: number = 0) => {
    return accountList.map((account) => (
      <Accordion key={account.account_code} defaultExpanded={level === 0}>
        <AccordionSummary expandIcon={account.children ? <ExpandMore /> : null}>
          <Box display="flex" alignItems="center" width="100%">
            <Box display="flex" alignItems="center" flex={1}>
              {getAccountTypeIcon(account.account_type)}
              <Typography variant="body1" sx={{ ml: 2, fontWeight: level === 0 ? 'bold' : 'normal' }}>
                {account.account_code} - {account.account_name}
              </Typography>
              {account.ifrs17_category && (
                <Chip 
                  label={account.ifrs17_category} 
                  size="small" 
                  color="secondary" 
                  sx={{ ml: 2 }}
                />
              )}
            </Box>
            <Box display="flex" alignItems="center" gap={2}>
              {account.balance !== undefined && (
                <Typography variant="body2" sx={{ fontWeight: 'bold', color: account.balance < 0 ? 'error.main' : 'text.primary' }}>
                  GHS {account.balance.toLocaleString()}
                </Typography>
              )}
              <Chip 
                label={account.account_type} 
                size="small" 
                color={getAccountTypeColor(account.account_type) as any}
              />
              <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleViewAccount(account); }}>
                <Visibility />
              </IconButton>
              <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleEditAccount(account); }}>
                <Edit />
              </IconButton>
            </Box>
          </Box>
        </AccordionSummary>
        {account.children && (
          <AccordionDetails>
            {renderHierarchicalView(account.children, level + 1)}
          </AccordionDetails>
        )}
      </Accordion>
    ));
  };

  const renderFlatView = () => {
    const flatAccounts = flattenAccounts(filteredAccounts);
    
    return (
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Account Code</TableCell>
              <TableCell>Account Name</TableCell>
              <TableCell>Type</TableCell>
              <TableCell>Parent</TableCell>
              <TableCell>IFRS17 Category</TableCell>
              <TableCell align="right">Balance</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="center">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {flatAccounts.map((account) => (
              <TableRow key={account.account_code} hover onClick={() => handleAccountClick(account)}>
                <TableCell>{account.account_code}</TableCell>
                <TableCell>{account.account_name}</TableCell>
                <TableCell>
                  <Chip 
                    label={account.account_type} 
                    size="small" 
                    color={getAccountTypeColor(account.account_type) as any}
                  />
                </TableCell>
                <TableCell>{account.parent_account || '-'}</TableCell>
                <TableCell>
                  {account.ifrs17_category ? (
                    <Chip label={account.ifrs17_category} size="small" color="secondary" />
                  ) : '-'}
                </TableCell>
                <TableCell align="right">
                  {account.balance !== undefined ? `GHS ${account.balance.toLocaleString()}` : '-'}
                </TableCell>
                <TableCell>
                  <Chip 
                    label={account.is_active ? 'Active' : 'Inactive'} 
                    size="small" 
                    color={account.is_active ? 'success' : 'default'}
                  />
                </TableCell>
                <TableCell align="center">
                  <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleViewAccount(account); }}>
                    <Visibility />
                  </IconButton>
                  <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleEditAccount(account); }}>
                    <Edit />
                  </IconButton>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    );
  };

  const flattenAccounts = (accountList: Account[]): Account[] => {
    const flat: Account[] = [];
    const traverse = (accounts: Account[]) => {
      accounts.forEach(account => {
        flat.push(account);
        if (account.children) {
          traverse(account.children);
        }
      });
    };
    traverse(accountList);
    return flat;
  };

  const renderIFRS17View = () => {
    const ifrs17Accounts = filterIFRS17Accounts(accounts);
    
    return (
      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Alert severity="info" sx={{ mb: 2 }}>
            IFRS17-specific accounts with specialized categories for insurance contract accounting
          </Alert>
        </Grid>
        
        {/* Insurance Contract Assets */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <AccountBalance sx={{ mr: 1 }} />
                Insurance Contract Assets
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <List dense>
                {flattenAccounts(ifrs17Accounts)
                  .filter(acc => acc.ifrs17_category && acc.account_type === 'Asset')
                  .map(account => (
                    <ListItem key={account.account_code}>
                      <ListItemIcon>
                        <CheckCircle color="primary" />
                      </ListItemIcon>
                      <ListItemText 
                        primary={`${account.account_code} - ${account.account_name}`}
                        secondary={account.ifrs17_category}
                      />
                      <Typography variant="body2" fontWeight="bold">
                        GHS {account.balance?.toLocaleString() || '0'}
                      </Typography>
                    </ListItem>
                  ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Insurance Contract Liabilities */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <CreditCard sx={{ mr: 1 }} />
                Insurance Contract Liabilities
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <List dense>
                {flattenAccounts(ifrs17Accounts)
                  .filter(acc => acc.ifrs17_category && acc.account_type === 'Liability')
                  .map(account => (
                    <ListItem key={account.account_code}>
                      <ListItemIcon>
                        <Warning color="error" />
                      </ListItemIcon>
                      <ListItemText 
                        primary={`${account.account_code} - ${account.account_name}`}
                        secondary={account.ifrs17_category}
                      />
                      <Typography variant="body2" fontWeight="bold">
                        GHS {account.balance?.toLocaleString() || '0'}
                      </Typography>
                    </ListItem>
                  ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Insurance Revenue & Expenses */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Timeline sx={{ mr: 1 }} />
                Insurance Revenue & Service Expenses
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="success.main" gutterBottom>
                    Revenue Accounts
                  </Typography>
                  <List dense>
                    {flattenAccounts(ifrs17Accounts)
                      .filter(acc => acc.ifrs17_category && acc.account_type === 'Revenue')
                      .map(account => (
                        <ListItem key={account.account_code}>
                          <ListItemText 
                            primary={account.account_name}
                            secondary={`${account.account_code} | ${account.ifrs17_category}`}
                          />
                          <Typography variant="body2" color="success.main">
                            {account.balance?.toLocaleString() || '0'}
                          </Typography>
                        </ListItem>
                      ))}
                  </List>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="error.main" gutterBottom>
                    Expense Accounts
                  </Typography>
                  <List dense>
                    {flattenAccounts(ifrs17Accounts)
                      .filter(acc => acc.ifrs17_category && acc.account_type === 'Expense')
                      .map(account => (
                        <ListItem key={account.account_code}>
                          <ListItemText 
                            primary={account.account_name}
                            secondary={`${account.account_code} | ${account.ifrs17_category}`}
                          />
                          <Typography variant="body2" color="error.main">
                            {account.balance?.toLocaleString() || '0'}
                          </Typography>
                        </ListItem>
                      ))}
                  </List>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    );
  };

  return (
    <Box>
      {/* Header */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h5" fontWeight="bold">
          <AccountTree sx={{ mr: 1 }} />
          Chart of Accounts
        </Typography>
        <Box display="flex" gap={2}>
          <Button variant="outlined" startIcon={<Upload />}>
            Import
          </Button>
          <Button variant="outlined" startIcon={<GetApp />}>
            Export
          </Button>
          <Button variant="contained" startIcon={<Add />} onClick={handleAddAccount}>
            Add Account
          </Button>
        </Box>
      </Box>

      {/* Filters and Search */}
      <Paper sx={{ p: 2, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={4}>
            <TextField
              fullWidth
              placeholder="Search accounts..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <Search />
                  </InputAdornment>
                )
              }}
            />
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Filter by Type</InputLabel>
              <Select
                value={filterType}
                onChange={(e) => setFilterType(e.target.value)}
                label="Filter by Type"
              >
                <MenuItem value="all">All Accounts</MenuItem>
                <MenuItem value="Asset">Assets</MenuItem>
                <MenuItem value="Liability">Liabilities</MenuItem>
                <MenuItem value="Equity">Equity</MenuItem>
                <MenuItem value="Revenue">Revenue</MenuItem>
                <MenuItem value="Expense">Expenses</MenuItem>
                <MenuItem value="ifrs17">IFRS17 Only</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={3}>
            <ToggleButtonGroup
              value={viewMode}
              exclusive
              onChange={(e, newMode) => newMode && setViewMode(newMode)}
              aria-label="view mode"
            >
              <ToggleButton value="hierarchy" aria-label="hierarchy view">
                <Tooltip title="Hierarchy View">
                  <AccountTree />
                </Tooltip>
              </ToggleButton>
              <ToggleButton value="flat" aria-label="flat view">
                <Tooltip title="Flat View">
                  <Assignment />
                </Tooltip>
              </ToggleButton>
              <ToggleButton value="ifrs17" aria-label="ifrs17 view">
                <Tooltip title="IFRS17 View">
                  <BookOnline />
                </Tooltip>
              </ToggleButton>
            </ToggleButtonGroup>
          </Grid>
          <Grid item xs={12} md={2}>
            <Box display="flex" alignItems="center">
              <Typography variant="body2" sx={{ mr: 1 }}>
                Total Accounts:
              </Typography>
              <Badge badgeContent={flattenAccounts(filteredAccounts).length} color="primary">
                <AccountBalance />
              </Badge>
            </Box>
          </Grid>
        </Grid>
      </Paper>

      {/* Summary Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Total Assets
              </Typography>
              <Typography variant="h6" color="primary">
                GHS 76.5M
              </Typography>
              <LinearProgress variant="determinate" value={30} sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Total Liabilities
              </Typography>
              <Typography variant="h6" color="error">
                GHS 93.0M
              </Typography>
              <LinearProgress variant="determinate" value={37} color="error" sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Total Equity
              </Typography>
              <Typography variant="h6" color="success">
                GHS 30.0M
              </Typography>
              <LinearProgress variant="determinate" value={12} color="success" sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                YTD Revenue
              </Typography>
              <Typography variant="h6" color="info">
                GHS 31.75M
              </Typography>
              <LinearProgress variant="determinate" value={85} color="info" sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                YTD Expenses
              </Typography>
              <Typography variant="h6" color="warning">
                GHS 30.5M
              </Typography>
              <LinearProgress variant="determinate" value={80} color="warning" sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Main Content Area */}
      {loading ? (
        <Box display="flex" justifyContent="center" p={4}>
          <LinearProgress sx={{ width: '50%' }} />
        </Box>
      ) : (
        <Box>
          {viewMode === 'hierarchy' && renderHierarchicalView(filteredAccounts)}
          {viewMode === 'flat' && renderFlatView()}
          {viewMode === 'ifrs17' && renderIFRS17View()}
        </Box>
      )}

      {/* Account Details Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>
          {dialogMode === 'add' && 'Add New Account'}
          {dialogMode === 'edit' && 'Edit Account'}
          {dialogMode === 'view' && 'Account Details'}
        </DialogTitle>
        <DialogContent>
          {selectedAccount && dialogMode === 'view' && (
            <Box>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">Account Code</Typography>
                  <Typography variant="body1">{selectedAccount.account_code}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">Account Name</Typography>
                  <Typography variant="body1">{selectedAccount.account_name}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">Account Type</Typography>
                  <Chip 
                    label={selectedAccount.account_type} 
                    color={getAccountTypeColor(selectedAccount.account_type) as any}
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">Normal Balance</Typography>
                  <Typography variant="body1">{selectedAccount.normal_balance}</Typography>
                </Grid>
                {selectedAccount.ifrs17_category && (
                  <Grid item xs={6}>
                    <Typography variant="subtitle2" color="textSecondary">IFRS17 Category</Typography>
                    <Chip label={selectedAccount.ifrs17_category} color="secondary" />
                  </Grid>
                )}
                {selectedAccount.balance !== undefined && (
                  <Grid item xs={6}>
                    <Typography variant="subtitle2" color="textSecondary">Current Balance</Typography>
                    <Typography variant="h6" color="primary">
                      GHS {selectedAccount.balance.toLocaleString()}
                    </Typography>
                  </Grid>
                )}
                {selectedAccount.description && (
                  <Grid item xs={12}>
                    <Typography variant="subtitle2" color="textSecondary">Description</Typography>
                    <Typography variant="body1">{selectedAccount.description}</Typography>
                  </Grid>
                )}
              </Grid>
            </Box>
          )}
          
          {(dialogMode === 'add' || dialogMode === 'edit') && (
            <Box>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <TextField
                    fullWidth
                    label="Account Code"
                    value={formData.account_code}
                    onChange={(e) => setFormData({...formData, account_code: e.target.value})}
                    required
                    disabled={dialogMode === 'edit'}
                    helperText="Unique identifier"
                  />
                </Grid>
                <Grid item xs={6}>
                  <TextField
                    fullWidth
                    label="Account Name"
                    value={formData.account_name}
                    onChange={(e) => setFormData({...formData, account_name: e.target.value})}
                    required
                  />
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth required>
                    <InputLabel>Account Type</InputLabel>
                    <Select
                      value={formData.account_type}
                      onChange={(e) => setFormData({...formData, account_type: e.target.value as Account['account_type']})}
                      label="Account Type"
                    >
                      <MenuItem value="Asset">Asset</MenuItem>
                      <MenuItem value="Liability">Liability</MenuItem>
                      <MenuItem value="Equity">Equity</MenuItem>
                      <MenuItem value="Revenue">Revenue</MenuItem>
                      <MenuItem value="Expense">Expense</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={6}>
                  <TextField
                    fullWidth
                    label="Opening Balance"
                    type="number"
                    value={formData.opening_balance}
                    onChange={(e) => setFormData({...formData, opening_balance: parseFloat(e.target.value) || 0})}
                  />
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Description"
                    value={formData.description}
                    onChange={(e) => setFormData({...formData, description: e.target.value})}
                    multiline
                    rows={2}
                  />
                </Grid>
                <Grid item xs={6}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={formData.is_active}
                        onChange={(e) => setFormData({...formData, is_active: e.target.checked})}
                      />
                    }
                    label="Active"
                  />
                </Grid>
              </Grid>
              
              <Alert severity="info" sx={{ mt: 2 }}>
                <strong>Auto-Integration:</strong> This account will automatically appear in Trial Balance with proper debit/credit initialization.
              </Alert>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          {dialogMode === 'view' && selectedAccount && (
            <Button onClick={() => handleEditAccount(selectedAccount)} color="primary">
              Edit
            </Button>
          )}
          {(dialogMode === 'add' || dialogMode === 'edit') && (
            <Button 
              onClick={handleSaveAccount} 
              color="primary" 
              variant="contained"
              disabled={loading || !formData.account_code || !formData.account_name}
            >
              {loading ? 'Saving...' : 'Save Account'}
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
}