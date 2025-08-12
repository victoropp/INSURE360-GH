'use client'

import React, { useState, useEffect } from 'react';
import { useIntegratedAccounting } from '@/contexts/IntegratedAccountingContext';
import {
  Box, Typography, Paper, Grid, Button, TextField, Dialog, DialogTitle,
  DialogContent, DialogActions, Table, TableBody, TableCell, TableContainer,
  TableHead, TableRow, Chip, IconButton, Alert, Tabs, Tab, FormControl,
  InputLabel, Select, MenuItem, Tooltip, Card, CardContent, LinearProgress,
  Divider, List, ListItem, ListItemText, ListItemIcon, Badge, Switch,
  FormControlLabel, InputAdornment, ToggleButton, ToggleButtonGroup,
  Collapse, TableFooter, Autocomplete, Stack
} from '@mui/material';
import {
  Balance, ExpandMore, ExpandLess, GetApp, Upload, Refresh, Print,
  CheckCircle, Warning, Error, Info, Assessment, Timeline, TrendingUp,
  AccountBalance, AttachMoney, Receipt, CreditCard, MonetizationOn,
  AccountBalanceWallet, Euro, LocalAtm, SwapHoriz, Lock, LockOpen,
  FilterList, Search, Visibility, Edit, Calculate, BookOnline,
  Assignment, VerifiedUser, PendingActions, CheckBox, IndeterminateCheckBox
} from '@mui/icons-material';

interface TrialBalanceAccount {
  account_code: string;
  account_name: string;
  account_type: 'Asset' | 'Liability' | 'Equity' | 'Revenue' | 'Expense';
  ifrs17_category?: string;
  opening_balance_dr: number;
  opening_balance_cr: number;
  period_debits: number;
  period_credits: number;
  adjustments_dr: number;
  adjustments_cr: number;
  closing_balance_dr: number;
  closing_balance_cr: number;
  ytd_movement: number;
  is_reconciled: boolean;
  last_activity_date?: string;
  variance?: number;
  budget_variance?: number;
  children?: TrialBalanceAccount[];
}

interface TrialBalanceProps {
  periodStart?: Date;
  periodEnd?: Date;
  onExport?: (data: any) => void;
}

export default function TrialBalance({ periodStart, periodEnd, onExport }: TrialBalanceProps) {
  const { accounts: contextAccounts, getAccountByCode } = useIntegratedAccounting();
  const [trialBalanceData, setTrialBalanceData] = useState<TrialBalanceAccount[]>([]);
  const [filteredData, setFilteredData] = useState<TrialBalanceAccount[]>([]);
  const [selectedPeriod, setSelectedPeriod] = useState({
    start: periodStart || new Date(new Date().getFullYear(), new Date().getMonth(), 1),
    end: periodEnd || new Date()
  });
  const [loading, setLoading] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const [viewMode, setViewMode] = useState<'standard' | 'ifrs17' | 'comparative' | 'adjusted'>('standard');
  const [filterType, setFilterType] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedRows, setExpandedRows] = useState<Set<string>>(new Set());
  const [showOnlyVariances, setShowOnlyVariances] = useState(false);
  const [showZeroBalances, setShowZeroBalances] = useState(true);
  const [selectedAccounts, setSelectedAccounts] = useState<Set<string>>(new Set());
  const [periodLocked, setPeriodLocked] = useState(false);
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  // IFRS17-compliant Trial Balance data now comes from AccountingContext
  // Convert context accounts to trial balance format
  const convertAccountsToTrialBalance = (): TrialBalanceAccount[] => {
    if (!contextAccounts || contextAccounts.length === 0) return [];
    
    return contextAccounts.map(account => ({
      account_code: account.account_code,
      account_name: account.account_name,
      account_type: account.account_type,
      ifrs17_category: account.ifrs17_category,
      opening_balance_dr: account.opening_balance_dr || 0,
      opening_balance_cr: account.opening_balance_cr || 0,
      period_debits: account.period_debits || 0,
      period_credits: account.period_credits || 0,
      adjustments_dr: account.adjustments_dr || 0,
      adjustments_cr: account.adjustments_cr || 0,
      closing_balance_dr: account.closing_balance_dr || 0,
      closing_balance_cr: account.closing_balance_cr || 0,
      ytd_movement: account.ytd_movement || 0,
      is_reconciled: account.is_reconciled || false,
      last_activity_date: account.last_activity_date,
      variance: account.variance,
      budget_variance: account.budget_variance,
      children: account.children ? account.children.map(child => ({
        ...child,
        opening_balance_dr: child.opening_balance_dr || 0,
        opening_balance_cr: child.opening_balance_cr || 0,
        period_debits: child.period_debits || 0,
        period_credits: child.period_credits || 0,
        adjustments_dr: child.adjustments_dr || 0,
        adjustments_cr: child.adjustments_cr || 0,
        closing_balance_dr: child.closing_balance_dr || 0,
        closing_balance_cr: child.closing_balance_cr || 0,
        ytd_movement: child.ytd_movement || 0,
        is_reconciled: child.is_reconciled || false
      })) : []
    }));
  };

  // Commenting out local generateTrialBalanceData as we use context data
  /* const generateTrialBalanceData = (): TrialBalanceAccount[] => {
    return [
      // ASSETS
      {
        account_code: '1000',
        account_name: 'ASSETS',
        account_type: 'Asset',
        opening_balance_dr: 71500000,
        opening_balance_cr: 0,
        period_debits: 8750000,
        period_credits: 3500000,
        adjustments_dr: 250000,
        adjustments_cr: 0,
        closing_balance_dr: 76500000,
        closing_balance_cr: 0,
        ytd_movement: 5000000,
        is_reconciled: true,
        children: [
          {
            account_code: '1100',
            account_name: 'Cash and Cash Equivalents',
            account_type: 'Asset',
            opening_balance_dr: 4750000,
            opening_balance_cr: 0,
            period_debits: 3500000,
            period_credits: 3000000,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 5250000,
            closing_balance_cr: 0,
            ytd_movement: 500000,
            is_reconciled: true,
            last_activity_date: '2024-03-15'
          },
          {
            account_code: '1300',
            account_name: 'Insurance Contract Assets',
            account_type: 'Asset',
            ifrs17_category: 'Insurance_Asset',
            opening_balance_dr: 11500000,
            opening_balance_cr: 0,
            period_debits: 2250000,
            period_credits: 1250000,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 12500000,
            closing_balance_cr: 0,
            ytd_movement: 1000000,
            is_reconciled: true,
            variance: 50000,
            last_activity_date: '2024-03-18'
          },
          {
            account_code: '1400',
            account_name: 'Reinsurance Contract Assets',
            account_type: 'Asset',
            ifrs17_category: 'Reinsurance_Asset',
            opening_balance_dr: 8000000,
            opening_balance_cr: 0,
            period_debits: 1500000,
            period_credits: 750000,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 8750000,
            closing_balance_cr: 0,
            ytd_movement: 750000,
            is_reconciled: true,
            last_activity_date: '2024-03-20'
          }
        ]
      },
      // LIABILITIES
      {
        account_code: '2000',
        account_name: 'LIABILITIES',
        account_type: 'Liability',
        opening_balance_dr: 0,
        opening_balance_cr: 88500000,
        period_debits: 2500000,
        period_credits: 7000000,
        adjustments_dr: 0,
        adjustments_cr: 500000,
        closing_balance_dr: 0,
        closing_balance_cr: 93000000,
        ytd_movement: 4500000,
        is_reconciled: true,
        children: [
          {
            account_code: '2100',
            account_name: 'Insurance Contract Liabilities',
            account_type: 'Liability',
            ifrs17_category: 'Insurance_Liability',
            opening_balance_dr: 0,
            opening_balance_cr: 82000000,
            period_debits: 1500000,
            period_credits: 4500000,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 0,
            closing_balance_cr: 85000000,
            ytd_movement: 3000000,
            is_reconciled: true,
            children: [
              {
                account_code: '2110',
                account_name: 'CSM Liability',
                account_type: 'Liability',
                ifrs17_category: 'CSM',
                opening_balance_dr: 0,
                opening_balance_cr: 23500000,
                period_debits: 750000,
                period_credits: 2250000,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 0,
                closing_balance_cr: 25000000,
                ytd_movement: 1500000,
                is_reconciled: true,
                last_activity_date: '2024-03-22'
              },
              {
                account_code: '2115',
                account_name: 'Loss Component',
                account_type: 'Liability',
                ifrs17_category: 'Loss_Component',
                opening_balance_dr: 0,
                opening_balance_cr: 1200000,
                period_debits: 100000,
                period_credits: 400000,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 0,
                closing_balance_cr: 1500000,
                ytd_movement: 300000,
                is_reconciled: true,
                variance: -50000,
                last_activity_date: '2024-03-20'
              },
              {
                account_code: '2120',
                account_name: 'Risk Adjustment Liability',
                account_type: 'Liability',
                ifrs17_category: 'RA',
                opening_balance_dr: 0,
                opening_balance_cr: 8000000,
                period_debits: 250000,
                period_credits: 750000,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 0,
                closing_balance_cr: 8500000,
                ytd_movement: 500000,
                is_reconciled: true,
                last_activity_date: '2024-03-21'
              }
            ]
          }
        ]
      },
      // EQUITY
      {
        account_code: '3000',
        account_name: 'EQUITY',
        account_type: 'Equity',
        opening_balance_dr: 0,
        opening_balance_cr: 28000000,
        period_debits: 0,
        period_credits: 2000000,
        adjustments_dr: 0,
        adjustments_cr: 0,
        closing_balance_dr: 0,
        closing_balance_cr: 30000000,
        ytd_movement: 2000000,
        is_reconciled: true,
        children: [
          {
            account_code: '3100',
            account_name: 'Share Capital',
            account_type: 'Equity',
            opening_balance_dr: 0,
            opening_balance_cr: 15000000,
            period_debits: 0,
            period_credits: 0,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 0,
            closing_balance_cr: 15000000,
            ytd_movement: 0,
            is_reconciled: true
          },
          {
            account_code: '3310',
            account_name: 'Insurance Finance - OCI',
            account_type: 'Equity',
            ifrs17_category: 'OCI_Insurance',
            opening_balance_dr: 0,
            opening_balance_cr: 1200000,
            period_debits: 0,
            period_credits: 300000,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 0,
            closing_balance_cr: 1500000,
            ytd_movement: 300000,
            is_reconciled: true,
            last_activity_date: '2024-03-19'
          }
        ]
      },
      // REVENUE
      {
        account_code: '4000',
        account_name: 'REVENUE',
        account_type: 'Revenue',
        opening_balance_dr: 0,
        opening_balance_cr: 0,
        period_debits: 250000,
        period_credits: 32000000,
        adjustments_dr: 0,
        adjustments_cr: 0,
        closing_balance_dr: 0,
        closing_balance_cr: 31750000,
        ytd_movement: 31750000,
        is_reconciled: true,
        children: [
          {
            account_code: '4100',
            account_name: 'Insurance Revenue',
            account_type: 'Revenue',
            ifrs17_category: 'Insurance_Revenue',
            opening_balance_dr: 0,
            opening_balance_cr: 0,
            period_debits: 0,
            period_credits: 25000000,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 0,
            closing_balance_cr: 25000000,
            ytd_movement: 25000000,
            is_reconciled: true,
            children: [
              {
                account_code: '4110',
                account_name: 'Insurance Revenue - CSM Release',
                account_type: 'Revenue',
                ifrs17_category: 'CSM_Release',
                opening_balance_dr: 0,
                opening_balance_cr: 0,
                period_debits: 0,
                period_credits: 18500000,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 0,
                closing_balance_cr: 18500000,
                ytd_movement: 18500000,
                is_reconciled: true,
                last_activity_date: '2024-03-22'
              },
              {
                account_code: '4120',
                account_name: 'Insurance Revenue - Risk Adjustment Release',
                account_type: 'Revenue',
                ifrs17_category: 'RA_Release',
                opening_balance_dr: 0,
                opening_balance_cr: 0,
                period_debits: 0,
                period_credits: 4500000,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 0,
                closing_balance_cr: 4500000,
                ytd_movement: 4500000,
                is_reconciled: true,
                last_activity_date: '2024-03-22'
              }
            ]
          }
        ]
      },
      // EXPENSES
      {
        account_code: '5000',
        account_name: 'EXPENSES',
        account_type: 'Expense',
        opening_balance_dr: 0,
        opening_balance_cr: 0,
        period_debits: 30500000,
        period_credits: 250000,
        adjustments_dr: 250000,
        adjustments_cr: 0,
        closing_balance_dr: 30500000,
        closing_balance_cr: 0,
        ytd_movement: 30500000,
        is_reconciled: true,
        children: [
          {
            account_code: '5100',
            account_name: 'Insurance Service Expenses',
            account_type: 'Expense',
            ifrs17_category: 'Insurance_Expense',
            opening_balance_dr: 0,
            opening_balance_cr: 0,
            period_debits: 18000000,
            period_credits: 0,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 18000000,
            closing_balance_cr: 0,
            ytd_movement: 18000000,
            is_reconciled: true,
            children: [
              {
                account_code: '5110',
                account_name: 'Claims and Benefits Incurred',
                account_type: 'Expense',
                opening_balance_dr: 0,
                opening_balance_cr: 0,
                period_debits: 15250000,
                period_credits: 0,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 15250000,
                closing_balance_cr: 0,
                ytd_movement: 15250000,
                is_reconciled: true,
                last_activity_date: '2024-03-23'
              },
              {
                account_code: '5140',
                account_name: 'Losses on Onerous Contracts',
                account_type: 'Expense',
                ifrs17_category: 'Onerous_Loss',
                opening_balance_dr: 0,
                opening_balance_cr: 0,
                period_debits: 1500000,
                period_credits: 0,
                adjustments_dr: 0,
                adjustments_cr: 0,
                closing_balance_dr: 1500000,
                closing_balance_cr: 0,
                ytd_movement: 1500000,
                is_reconciled: false,
                variance: -100000,
                last_activity_date: '2024-03-20'
              }
            ]
          },
          {
            account_code: '5310',
            account_name: 'Insurance Finance Costs',
            account_type: 'Expense',
            ifrs17_category: 'Insurance_Finance',
            opening_balance_dr: 0,
            opening_balance_cr: 0,
            period_debits: 1050000,
            period_credits: 0,
            adjustments_dr: 0,
            adjustments_cr: 0,
            closing_balance_dr: 1050000,
            closing_balance_cr: 0,
            ytd_movement: 1050000,
            is_reconciled: true,
            last_activity_date: '2024-03-21'
          }
        ]
      }
    ];
  };

  }; */

  useEffect(() => {
    // Load trial balance from context when accounts change
    if (contextAccounts && contextAccounts.length > 0) {
      const tbData = convertAccountsToTrialBalance();
      setTrialBalanceData(tbData);
      validateTrialBalance();
    } else {
      loadTrialBalance();
    }
  }, [selectedPeriod, contextAccounts]);

  useEffect(() => {
    filterTrialBalance();
  }, [searchTerm, filterType, showOnlyVariances, showZeroBalances, trialBalanceData]);

  const loadTrialBalance = async () => {
    setLoading(true);
    try {
      // In production, would fetch from API with period parameters
      const response = await fetch('http://localhost:9000/api/v1/subledger/trial-balance');
      const data = await response.json();
      
      if (data.trial_balance) {
        // Map API data to our structure
        setTrialBalanceData(data.trial_balance);
      } else {
        // Use context data for demo
        const tbData = convertAccountsToTrialBalance();
        setTrialBalanceData(tbData);
      }
      
      // Validate trial balance
      validateTrialBalance();
    } catch (error) {
      console.error('Error loading trial balance:', error);
      // Use context data as fallback
      const tbData = convertAccountsToTrialBalance();
      setTrialBalanceData(tbData);
      validateTrialBalance();
    } finally {
      setLoading(false);
    }
  };

  const validateTrialBalance = () => {
    const errors: string[] = [];
    const data = trialBalanceData.length > 0 ? trialBalanceData : convertAccountsToTrialBalance();
    
    // Calculate total debits and credits
    let totalDebits = 0;
    let totalCredits = 0;
    
    const calculateTotals = (accounts: TrialBalanceAccount[]) => {
      accounts.forEach(account => {
        if (!account.children || account.children.length === 0) {
          totalDebits += account.closing_balance_dr;
          totalCredits += account.closing_balance_cr;
        }
        if (account.children) {
          calculateTotals(account.children);
        }
      });
    };
    
    calculateTotals(data);
    
    // Check if trial balance is balanced
    if (Math.abs(totalDebits - totalCredits) > 0.01) {
      errors.push(`Trial balance is out of balance. Difference: GHS ${Math.abs(totalDebits - totalCredits).toLocaleString()}`);
    }
    
    // Check for unreconciled accounts
    const checkReconciliation = (accounts: TrialBalanceAccount[]) => {
      accounts.forEach(account => {
        if (!account.is_reconciled && (account.closing_balance_dr > 0 || account.closing_balance_cr > 0)) {
          errors.push(`Account ${account.account_code} - ${account.account_name} is not reconciled`);
        }
        if (account.children) {
          checkReconciliation(account.children);
        }
      });
    };
    
    checkReconciliation(data);
    
    // Check for IFRS17 compliance
    const ifrs17Accounts = ['2110', '2120', '4110', '4120'];
    ifrs17Accounts.forEach(code => {
      const account = findAccount(data, code);
      if (!account) {
        errors.push(`Missing required IFRS17 account: ${code}`);
      }
    });
    
    setValidationErrors(errors);
  };

  const findAccount = (accounts: TrialBalanceAccount[], code: string): TrialBalanceAccount | null => {
    for (const account of accounts) {
      if (account.account_code === code) return account;
      if (account.children) {
        const found = findAccount(account.children, code);
        if (found) return found;
      }
    }
    return null;
  };

  const filterTrialBalance = () => {
    let filtered = [...trialBalanceData];
    
    // Apply search filter
    if (searchTerm) {
      filtered = filterAccountsRecursive(filtered, searchTerm.toLowerCase());
    }
    
    // Apply type filter
    if (filterType !== 'all') {
      if (filterType === 'ifrs17') {
        filtered = filterIFRS17Accounts(filtered);
      } else if (filterType === 'variances') {
        filtered = filterVarianceAccounts(filtered);
      } else {
        filtered = filtered.filter(acc => acc.account_type === filterType);
      }
    }
    
    // Apply variance filter
    if (showOnlyVariances) {
      filtered = filterVarianceAccounts(filtered);
    }
    
    // Apply zero balance filter
    if (!showZeroBalances) {
      filtered = filterNonZeroAccounts(filtered);
    }
    
    setFilteredData(filtered);
  };

  const filterAccountsRecursive = (accounts: TrialBalanceAccount[], term: string): TrialBalanceAccount[] => {
    return accounts.reduce((acc: TrialBalanceAccount[], account) => {
      const matchesSearch = 
        account.account_code.toLowerCase().includes(term) ||
        account.account_name.toLowerCase().includes(term);
      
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

  const filterIFRS17Accounts = (accounts: TrialBalanceAccount[]): TrialBalanceAccount[] => {
    return accounts.reduce((acc: TrialBalanceAccount[], account) => {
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

  const filterVarianceAccounts = (accounts: TrialBalanceAccount[]): TrialBalanceAccount[] => {
    return accounts.reduce((acc: TrialBalanceAccount[], account) => {
      if (account.variance && account.variance !== 0) {
        acc.push({ ...account });
      } else if (account.children) {
        const filteredChildren = filterVarianceAccounts(account.children);
        if (filteredChildren.length > 0) {
          acc.push({ ...account, children: filteredChildren });
        }
      }
      return acc;
    }, []);
  };

  const filterNonZeroAccounts = (accounts: TrialBalanceAccount[]): TrialBalanceAccount[] => {
    return accounts.reduce((acc: TrialBalanceAccount[], account) => {
      const hasBalance = account.closing_balance_dr > 0 || account.closing_balance_cr > 0;
      if (hasBalance) {
        acc.push({ ...account });
      } else if (account.children) {
        const filteredChildren = filterNonZeroAccounts(account.children);
        if (filteredChildren.length > 0) {
          acc.push({ ...account, children: filteredChildren });
        }
      }
      return acc;
    }, []);
  };

  const toggleRowExpansion = (accountCode: string) => {
    const newExpanded = new Set(expandedRows);
    if (newExpanded.has(accountCode)) {
      newExpanded.delete(accountCode);
    } else {
      newExpanded.add(accountCode);
    }
    setExpandedRows(newExpanded);
  };

  const toggleAccountSelection = (accountCode: string) => {
    const newSelected = new Set(selectedAccounts);
    if (newSelected.has(accountCode)) {
      newSelected.delete(accountCode);
    } else {
      newSelected.add(accountCode);
    }
    setSelectedAccounts(newSelected);
  };

  const exportTrialBalance = () => {
    const exportData = {
      period: selectedPeriod,
      accounts: filteredData,
      totals: calculateTotals(filteredData),
      generated: new Date().toISOString(),
      format: 'IFRS17_COMPLIANT'
    };
    
    if (onExport) {
      onExport(exportData);
    } else {
      // Default export to CSV
      const csv = convertToCSV(exportData);
      downloadCSV(csv, `trial_balance_${new Date().toISOString().split('T')[0]}.csv`);
    }
  };

  const convertToCSV = (data: any): string => {
    const headers = [
      'Account Code', 'Account Name', 'Type', 'IFRS17 Category',
      'Opening DR', 'Opening CR', 'Period DR', 'Period CR',
      'Adjustments DR', 'Adjustments CR', 'Closing DR', 'Closing CR',
      'YTD Movement', 'Reconciled'
    ];
    
    const rows: string[][] = [headers];
    
    const processAccounts = (accounts: TrialBalanceAccount[], indent: string = '') => {
      accounts.forEach(account => {
        rows.push([
          indent + account.account_code,
          indent + account.account_name,
          account.account_type,
          account.ifrs17_category || '',
          account.opening_balance_dr.toString(),
          account.opening_balance_cr.toString(),
          account.period_debits.toString(),
          account.period_credits.toString(),
          account.adjustments_dr.toString(),
          account.adjustments_cr.toString(),
          account.closing_balance_dr.toString(),
          account.closing_balance_cr.toString(),
          account.ytd_movement.toString(),
          account.is_reconciled ? 'Yes' : 'No'
        ]);
        
        if (account.children) {
          processAccounts(account.children, indent + '  ');
        }
      });
    };
    
    processAccounts(data.accounts);
    
    return rows.map(row => row.join(',')).join('\n');
  };

  const downloadCSV = (csv: string, filename: string) => {
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const calculateTotals = (accounts: TrialBalanceAccount[]) => {
    let totals = {
      opening_dr: 0,
      opening_cr: 0,
      period_dr: 0,
      period_cr: 0,
      adjustments_dr: 0,
      adjustments_cr: 0,
      closing_dr: 0,
      closing_cr: 0
    };
    
    const accumulate = (accs: TrialBalanceAccount[]) => {
      accs.forEach(account => {
        if (!account.children || account.children.length === 0) {
          totals.opening_dr += account.opening_balance_dr;
          totals.opening_cr += account.opening_balance_cr;
          totals.period_dr += account.period_debits;
          totals.period_cr += account.period_credits;
          totals.adjustments_dr += account.adjustments_dr;
          totals.adjustments_cr += account.adjustments_cr;
          totals.closing_dr += account.closing_balance_dr;
          totals.closing_cr += account.closing_balance_cr;
        }
        if (account.children) {
          accumulate(account.children);
        }
      });
    };
    
    accumulate(accounts);
    return totals;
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

  const renderStandardView = () => {
    const totals = calculateTotals(filteredData);
    const isBalanced = Math.abs(totals.closing_dr - totals.closing_cr) < 0.01;
    
    return (
      <TableContainer component={Paper}>
        <Table size="small">
          <TableHead>
            <TableRow sx={{ backgroundColor: 'primary.main' }}>
              <TableCell sx={{ color: 'white', fontWeight: 'bold' }}>Account</TableCell>
              <TableCell align="right" sx={{ color: 'white', fontWeight: 'bold' }}>Opening Balance</TableCell>
              <TableCell align="right" sx={{ color: 'white', fontWeight: 'bold' }}>Period Movement</TableCell>
              <TableCell align="right" sx={{ color: 'white', fontWeight: 'bold' }}>Adjustments</TableCell>
              <TableCell align="right" sx={{ color: 'white', fontWeight: 'bold' }}>Closing Balance</TableCell>
              <TableCell align="center" sx={{ color: 'white', fontWeight: 'bold' }}>Status</TableCell>
            </TableRow>
            <TableRow sx={{ backgroundColor: 'grey.100' }}>
              <TableCell />
              <TableCell align="center" colSpan={2}>
                <Box display="flex" justifyContent="space-around">
                  <Typography variant="caption">Debit</Typography>
                  <Typography variant="caption">Credit</Typography>
                </Box>
              </TableCell>
              <TableCell align="center" colSpan={2}>
                <Box display="flex" justifyContent="space-around">
                  <Typography variant="caption">Debit</Typography>
                  <Typography variant="caption">Credit</Typography>
                </Box>
              </TableCell>
              <TableCell />
            </TableRow>
          </TableHead>
          <TableBody>
            {renderAccountRows(filteredData, 0)}
          </TableBody>
          <TableFooter>
            <TableRow sx={{ backgroundColor: isBalanced ? 'success.light' : 'error.light' }}>
              <TableCell sx={{ fontWeight: 'bold' }}>TOTALS</TableCell>
              <TableCell align="right" sx={{ fontWeight: 'bold' }}>
                <Box display="flex" justifyContent="space-between">
                  <span>GHS {totals.opening_dr.toLocaleString()}</span>
                  <span>GHS {totals.opening_cr.toLocaleString()}</span>
                </Box>
              </TableCell>
              <TableCell align="right" sx={{ fontWeight: 'bold' }}>
                <Box display="flex" justifyContent="space-between">
                  <span>GHS {totals.period_dr.toLocaleString()}</span>
                  <span>GHS {totals.period_cr.toLocaleString()}</span>
                </Box>
              </TableCell>
              <TableCell align="right" sx={{ fontWeight: 'bold' }}>
                <Box display="flex" justifyContent="space-between">
                  <span>GHS {totals.adjustments_dr.toLocaleString()}</span>
                  <span>GHS {totals.adjustments_cr.toLocaleString()}</span>
                </Box>
              </TableCell>
              <TableCell align="right" sx={{ fontWeight: 'bold' }}>
                <Box display="flex" justifyContent="space-between">
                  <span>GHS {totals.closing_dr.toLocaleString()}</span>
                  <span>GHS {totals.closing_cr.toLocaleString()}</span>
                </Box>
              </TableCell>
              <TableCell align="center">
                {isBalanced ? (
                  <Chip icon={<CheckCircle />} label="Balanced" color="success" size="small" />
                ) : (
                  <Chip icon={<Error />} label="Out of Balance" color="error" size="small" />
                )}
              </TableCell>
            </TableRow>
            {!isBalanced && (
              <TableRow>
                <TableCell colSpan={6} align="center">
                  <Alert severity="error" sx={{ mt: 1 }}>
                    Trial Balance is out of balance by GHS {Math.abs(totals.closing_dr - totals.closing_cr).toLocaleString()}
                  </Alert>
                </TableCell>
              </TableRow>
            )}
          </TableFooter>
        </Table>
      </TableContainer>
    );
  };

  const renderAccountRows = (accounts: TrialBalanceAccount[], level: number) => {
    return accounts.map(account => {
      const hasChildren = account.children && account.children.length > 0;
      const isExpanded = expandedRows.has(account.account_code);
      const isSelected = selectedAccounts.has(account.account_code);
      const indent = level * 20;
      
      return (
        <React.Fragment key={account.account_code}>
          <TableRow 
            hover 
            selected={isSelected}
            sx={{ 
              backgroundColor: level === 0 ? 'grey.50' : 'inherit',
              fontWeight: level === 0 ? 'bold' : 'normal'
            }}
          >
            <TableCell>
              <Box display="flex" alignItems="center" sx={{ pl: `${indent}px` }}>
                {hasChildren && (
                  <IconButton size="small" onClick={() => toggleRowExpansion(account.account_code)}>
                    {isExpanded ? <ExpandLess /> : <ExpandMore />}
                  </IconButton>
                )}
                {!hasChildren && <Box width={30} />}
                {getAccountTypeIcon(account.account_type)}
                <Box ml={1}>
                  <Typography variant={level === 0 ? 'subtitle2' : 'body2'}>
                    {account.account_code} - {account.account_name}
                  </Typography>
                  {account.ifrs17_category && (
                    <Chip 
                      label={account.ifrs17_category} 
                      size="small" 
                      color="secondary" 
                      sx={{ ml: 1, height: 18 }}
                    />
                  )}
                </Box>
              </Box>
            </TableCell>
            <TableCell align="right">
              <Box display="flex" justifyContent="space-between">
                <span>{account.opening_balance_dr > 0 ? `GHS ${account.opening_balance_dr.toLocaleString()}` : '-'}</span>
                <span>{account.opening_balance_cr > 0 ? `GHS ${account.opening_balance_cr.toLocaleString()}` : '-'}</span>
              </Box>
            </TableCell>
            <TableCell align="right">
              <Box display="flex" justifyContent="space-between">
                <span>{account.period_debits > 0 ? `GHS ${account.period_debits.toLocaleString()}` : '-'}</span>
                <span>{account.period_credits > 0 ? `GHS ${account.period_credits.toLocaleString()}` : '-'}</span>
              </Box>
            </TableCell>
            <TableCell align="right">
              <Box display="flex" justifyContent="space-between">
                <span>{account.adjustments_dr > 0 ? `GHS ${account.adjustments_dr.toLocaleString()}` : '-'}</span>
                <span>{account.adjustments_cr > 0 ? `GHS ${account.adjustments_cr.toLocaleString()}` : '-'}</span>
              </Box>
            </TableCell>
            <TableCell align="right">
              <Box display="flex" justifyContent="space-between">
                <span sx={{ fontWeight: level === 0 ? 'bold' : 'normal' }}>
                  {account.closing_balance_dr > 0 ? `GHS ${account.closing_balance_dr.toLocaleString()}` : '-'}
                </span>
                <span sx={{ fontWeight: level === 0 ? 'bold' : 'normal' }}>
                  {account.closing_balance_cr > 0 ? `GHS ${account.closing_balance_cr.toLocaleString()}` : '-'}
                </span>
              </Box>
            </TableCell>
            <TableCell align="center">
              <Stack direction="row" spacing={1} justifyContent="center">
                {account.is_reconciled ? (
                  <Tooltip title="Reconciled">
                    <CheckCircle color="success" fontSize="small" />
                  </Tooltip>
                ) : (
                  <Tooltip title="Not Reconciled">
                    <Warning color="warning" fontSize="small" />
                  </Tooltip>
                )}
                {account.variance && account.variance !== 0 && (
                  <Tooltip title={`Variance: GHS ${account.variance.toLocaleString()}`}>
                    <Chip 
                      label="VAR" 
                      size="small" 
                      color={account.variance > 0 ? 'warning' : 'error'}
                      sx={{ height: 20 }}
                    />
                  </Tooltip>
                )}
              </Stack>
            </TableCell>
          </TableRow>
          {hasChildren && isExpanded && (
            <TableRow>
              <TableCell colSpan={6} sx={{ p: 0 }}>
                <Collapse in={isExpanded} timeout="auto" unmountOnExit>
                  <Table size="small">
                    <TableBody>
                      {renderAccountRows(account.children!, level + 1)}
                    </TableBody>
                  </Table>
                </Collapse>
              </TableCell>
            </TableRow>
          )}
        </React.Fragment>
      );
    });
  };

  const renderIFRS17View = () => {
    const ifrs17Accounts = filterIFRS17Accounts(filteredData);
    
    return (
      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Alert severity="info" icon={<BookOnline />}>
            IFRS17-specific trial balance view showing insurance contract accounts and movements
          </Alert>
        </Grid>
        
        {/* Insurance Contract Liabilities Movement */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <CreditCard sx={{ mr: 1 }} />
                Insurance Contract Liabilities Movement
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Component</TableCell>
                      <TableCell align="right">Opening</TableCell>
                      <TableCell align="right">Movement</TableCell>
                      <TableCell align="right">Closing</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    <TableRow>
                      <TableCell>CSM Liability</TableCell>
                      <TableCell align="right">GHS 23.5M</TableCell>
                      <TableCell align="right" sx={{ color: 'error.main' }}>+1.5M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 25.0M</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Risk Adjustment</TableCell>
                      <TableCell align="right">GHS 8.0M</TableCell>
                      <TableCell align="right" sx={{ color: 'error.main' }}>+0.5M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 8.5M</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Loss Component</TableCell>
                      <TableCell align="right">GHS 1.2M</TableCell>
                      <TableCell align="right" sx={{ color: 'error.main' }}>+0.3M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 1.5M</TableCell>
                    </TableRow>
                    <TableRow sx={{ backgroundColor: 'grey.100' }}>
                      <TableCell sx={{ fontWeight: 'bold' }}>Total ICL</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 82.0M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold', color: 'error.main' }}>+3.0M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 85.0M</TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
        
        {/* Insurance Revenue Analysis */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <TrendingUp sx={{ mr: 1 }} />
                Insurance Revenue Analysis
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Revenue Type</TableCell>
                      <TableCell align="right">Current Period</TableCell>
                      <TableCell align="right">YTD</TableCell>
                      <TableCell align="right">% of Total</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    <TableRow>
                      <TableCell>CSM Release</TableCell>
                      <TableCell align="right">GHS 2.1M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 18.5M</TableCell>
                      <TableCell align="right">74%</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>RA Release</TableCell>
                      <TableCell align="right">GHS 0.5M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 4.5M</TableCell>
                      <TableCell align="right">18%</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Experience Adjustments</TableCell>
                      <TableCell align="right">GHS 0.2M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 2.0M</TableCell>
                      <TableCell align="right">8%</TableCell>
                    </TableRow>
                    <TableRow sx={{ backgroundColor: 'success.light' }}>
                      <TableCell sx={{ fontWeight: 'bold' }}>Total Revenue</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 2.8M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>GHS 25.0M</TableCell>
                      <TableCell align="right" sx={{ fontWeight: 'bold' }}>100%</TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
        
        {/* OCI Movement */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Timeline sx={{ mr: 1 }} />
                Other Comprehensive Income (OCI) Movement
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <LinearProgress variant="determinate" value={75} sx={{ mb: 2 }} />
              <Grid container spacing={2}>
                <Grid item xs={3}>
                  <Typography variant="caption" color="textSecondary">Opening OCI</Typography>
                  <Typography variant="h6">GHS 1.2M</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="textSecondary">Insurance Finance</Typography>
                  <Typography variant="h6" color="primary">+0.3M</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="textSecondary">Investment Revaluation</Typography>
                  <Typography variant="h6" color="success.main">+0.1M</Typography>
                </Grid>
                <Grid item xs={3}>
                  <Typography variant="caption" color="textSecondary">Closing OCI</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 'bold' }}>GHS 1.6M</Typography>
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
          <Balance sx={{ mr: 1 }} />
          Trial Balance
        </Typography>
        <Box display="flex" gap={2}>
          {periodLocked ? (
            <Chip icon={<Lock />} label="Period Locked" color="error" />
          ) : (
            <Chip icon={<LockOpen />} label="Period Open" color="success" />
          )}
          <Button variant="outlined" startIcon={<Refresh />} onClick={loadTrialBalance}>
            Refresh
          </Button>
          <Button variant="outlined" startIcon={<Print />}>
            Print
          </Button>
          <Button variant="contained" startIcon={<GetApp />} onClick={exportTrialBalance}>
            Export
          </Button>
        </Box>
      </Box>

      {/* Validation Alerts */}
      {validationErrors.length > 0 && (
        <Alert severity="error" sx={{ mb: 2 }}>
          <Typography variant="subtitle2" gutterBottom>Trial Balance Validation Errors:</Typography>
          <ul style={{ margin: 0, paddingLeft: 20 }}>
            {validationErrors.map((error, index) => (
              <li key={index}>{error}</li>
            ))}
          </ul>
        </Alert>
      )}

      {/* Period Selection and Filters */}
      <Paper sx={{ p: 2, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={3}>
            <Box display="flex" alignItems="center" gap={1}>
              <TextField
                type="date"
                size="small"
                label="Period Start"
                value={selectedPeriod.start.toISOString().split('T')[0]}
                onChange={(e) => setSelectedPeriod({
                  ...selectedPeriod,
                  start: new Date(e.target.value)
                })}
                InputLabelProps={{ shrink: true }}
              />
              <Typography>to</Typography>
              <TextField
                type="date"
                size="small"
                label="Period End"
                value={selectedPeriod.end.toISOString().split('T')[0]}
                onChange={(e) => setSelectedPeriod({
                  ...selectedPeriod,
                  end: new Date(e.target.value)
                })}
                InputLabelProps={{ shrink: true }}
              />
            </Box>
          </Grid>
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              size="small"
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
          <Grid item xs={12} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>Filter</InputLabel>
              <Select
                value={filterType}
                onChange={(e) => setFilterType(e.target.value)}
                label="Filter"
              >
                <MenuItem value="all">All Accounts</MenuItem>
                <MenuItem value="Asset">Assets</MenuItem>
                <MenuItem value="Liability">Liabilities</MenuItem>
                <MenuItem value="Equity">Equity</MenuItem>
                <MenuItem value="Revenue">Revenue</MenuItem>
                <MenuItem value="Expense">Expenses</MenuItem>
                <MenuItem value="ifrs17">IFRS17 Only</MenuItem>
                <MenuItem value="variances">With Variances</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={2}>
            <ToggleButtonGroup
              value={viewMode}
              exclusive
              onChange={(e, newMode) => newMode && setViewMode(newMode)}
              size="small"
            >
              <ToggleButton value="standard">
                <Tooltip title="Standard View">
                  <Assignment />
                </Tooltip>
              </ToggleButton>
              <ToggleButton value="ifrs17">
                <Tooltip title="IFRS17 View">
                  <BookOnline />
                </Tooltip>
              </ToggleButton>
              <ToggleButton value="comparative">
                <Tooltip title="Comparative View">
                  <Timeline />
                </Tooltip>
              </ToggleButton>
              <ToggleButton value="adjusted">
                <Tooltip title="Adjusted TB">
                  <Calculate />
                </Tooltip>
              </ToggleButton>
            </ToggleButtonGroup>
          </Grid>
          <Grid item xs={12} md={2}>
            <Stack spacing={1}>
              <FormControlLabel
                control={
                  <Switch
                    checked={!showZeroBalances}
                    onChange={(e) => setShowZeroBalances(!e.target.checked)}
                    size="small"
                  />
                }
                label="Hide Zero Balances"
              />
              <FormControlLabel
                control={
                  <Switch
                    checked={showOnlyVariances}
                    onChange={(e) => setShowOnlyVariances(e.target.checked)}
                    size="small"
                  />
                }
                label="Show Variances Only"
              />
            </Stack>
          </Grid>
        </Grid>
      </Paper>

      {/* Summary Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Total Debits
              </Typography>
              <Typography variant="h6" color="primary">
                GHS {calculateTotals(filteredData).closing_dr.toLocaleString()}
              </Typography>
              <LinearProgress variant="determinate" value={50} sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Total Credits
              </Typography>
              <Typography variant="h6" color="error">
                GHS {calculateTotals(filteredData).closing_cr.toLocaleString()}
              </Typography>
              <LinearProgress variant="determinate" value={50} color="error" sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Net Movement
              </Typography>
              <Typography variant="h6" color="success.main">
                GHS {Math.abs(calculateTotals(filteredData).period_dr - calculateTotals(filteredData).period_cr).toLocaleString()}
              </Typography>
              <LinearProgress variant="determinate" value={75} color="success" sx={{ mt: 1 }} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2" color="textSecondary">
                Balance Status
              </Typography>
              <Typography variant="h6">
                {Math.abs(calculateTotals(filteredData).closing_dr - calculateTotals(filteredData).closing_cr) < 0.01 ? (
                  <Chip icon={<CheckCircle />} label="Balanced" color="success" />
                ) : (
                  <Chip icon={<Error />} label="Out of Balance" color="error" />
                )}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Main Content */}
      {loading ? (
        <Box display="flex" justifyContent="center" p={4}>
          <LinearProgress sx={{ width: '50%' }} />
        </Box>
      ) : (
        <Box>
          {viewMode === 'standard' && renderStandardView()}
          {viewMode === 'ifrs17' && renderIFRS17View()}
          {viewMode === 'comparative' && (
            <Alert severity="info">
              Comparative Trial Balance view coming soon - will show period-over-period comparisons
            </Alert>
          )}
          {viewMode === 'adjusted' && (
            <Alert severity="info">
              Adjusted Trial Balance view coming soon - will show post-adjustment entries
            </Alert>
          )}
        </Box>
      )}
    </Box>
  );
}