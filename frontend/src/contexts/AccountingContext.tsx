'use client'

import React, { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react';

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
  // Trial Balance specific fields
  opening_balance_dr?: number;
  opening_balance_cr?: number;
  period_debits?: number;
  period_credits?: number;
  adjustments_dr?: number;
  adjustments_cr?: number;
  closing_balance_dr?: number;
  closing_balance_cr?: number;
  is_reconciled?: boolean;
  last_activity_date?: string;
  variance?: number;
  budget_variance?: number;
  created_date?: string;
  modified_date?: string;
  created_by?: string;
}

interface AccountingContextType {
  accounts: Account[];
  setAccounts: (accounts: Account[]) => void;
  getAccountByCode: (code: string) => Account | null;
  updateAccountBalance: (code: string, balance: Partial<Account>) => void;
  refreshAccounts: () => Promise<void>;
  createAccount: (account: Omit<Account, 'created_date' | 'modified_date'>) => Promise<boolean>;
  updateAccount: (code: string, updates: Partial<Account>) => Promise<boolean>;
  deleteAccount: (code: string) => Promise<boolean>;
  loading: boolean;
  error: string | null;
}

const AccountingContext = createContext<AccountingContextType | undefined>(undefined);

export const useAccounting = () => {
  const context = useContext(AccountingContext);
  if (!context) {
    throw new Error('useAccounting must be used within AccountingProvider');
  }
  return context;
};

interface AccountingProviderProps {
  children: ReactNode;
}

export const AccountingProvider: React.FC<AccountingProviderProps> = ({ children }) => {
  // IFRS17-compliant Chart of Accounts - Single source of truth
  const defaultAccounts: Account[] = [
    // ASSETS (1000 series)
    {
      account_code: '1000',
      account_name: 'ASSETS',
      account_type: 'Asset',
      is_control_account: true,
      normal_balance: 'Debit',
      is_active: true,
      description: 'Total Assets',
      opening_balance_dr: 71500000,
      opening_balance_cr: 0,
      period_debits: 8750000,
      period_credits: 3500000,
      adjustments_dr: 250000,
      adjustments_cr: 0,
      closing_balance_dr: 76500000,
      closing_balance_cr: 0,
      balance: 76500000,
      ytd_movement: 5000000,
      is_reconciled: true,
      children: [
        {
          account_code: '1100',
          account_name: 'Cash and Cash Equivalents',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          opening_balance_dr: 4750000,
          opening_balance_cr: 0,
          period_debits: 3500000,
          period_credits: 3000000,
          adjustments_dr: 0,
          adjustments_cr: 0,
          closing_balance_dr: 5250000,
          closing_balance_cr: 0,
          balance: 5250000,
          ytd_movement: 500000,
          is_reconciled: true,
          last_activity_date: '2024-03-15',
          children: [
            {
              account_code: '1110',
              account_name: 'Cash in Bank - Operating',
              account_type: 'Asset',
              parent_account: '1100',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 3000000,
              opening_balance_cr: 0,
              period_debits: 2000000,
              period_credits: 1500000,
              closing_balance_dr: 3500000,
              closing_balance_cr: 0,
              balance: 3500000,
              is_reconciled: true
            },
            {
              account_code: '1120',
              account_name: 'Cash in Bank - Premium Collection',
              account_type: 'Asset',
              parent_account: '1100',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 1500000,
              opening_balance_cr: 0,
              period_debits: 1000000,
              period_credits: 1000000,
              closing_balance_dr: 1500000,
              closing_balance_cr: 0,
              balance: 1500000,
              is_reconciled: true
            },
            {
              account_code: '1130',
              account_name: 'Mobile Money Wallets',
              account_type: 'Asset',
              parent_account: '1100',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 250000,
              opening_balance_cr: 0,
              period_debits: 500000,
              period_credits: 500000,
              closing_balance_dr: 250000,
              closing_balance_cr: 0,
              balance: 250000,
              description: 'MTN MoMo, Vodafone Cash, AirtelTigo',
              is_reconciled: true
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
          opening_balance_dr: 44000000,
          opening_balance_cr: 0,
          period_debits: 2000000,
          period_credits: 1000000,
          closing_balance_dr: 45000000,
          closing_balance_cr: 0,
          balance: 45000000,
          is_reconciled: true,
          children: [
            {
              account_code: '1210',
              account_name: 'Government Securities',
              account_type: 'Asset',
              parent_account: '1200',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 29500000,
              opening_balance_cr: 0,
              period_debits: 1000000,
              period_credits: 500000,
              closing_balance_dr: 30000000,
              closing_balance_cr: 0,
              balance: 30000000,
              is_reconciled: true
            },
            {
              account_code: '1220',
              account_name: 'Corporate Bonds',
              account_type: 'Asset',
              parent_account: '1200',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 9500000,
              opening_balance_cr: 0,
              period_debits: 750000,
              period_credits: 250000,
              closing_balance_dr: 10000000,
              closing_balance_cr: 0,
              balance: 10000000,
              is_reconciled: true
            },
            {
              account_code: '1230',
              account_name: 'Equity Securities',
              account_type: 'Asset',
              parent_account: '1200',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 5000000,
              opening_balance_cr: 0,
              period_debits: 250000,
              period_credits: 250000,
              closing_balance_dr: 5000000,
              closing_balance_cr: 0,
              balance: 5000000,
              is_reconciled: true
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
          opening_balance_dr: 11500000,
          opening_balance_cr: 0,
          period_debits: 2250000,
          period_credits: 1250000,
          closing_balance_dr: 12500000,
          closing_balance_cr: 0,
          balance: 12500000,
          ytd_movement: 1000000,
          is_reconciled: true,
          variance: 50000,
          last_activity_date: '2024-03-18',
          description: 'IFRS17 Insurance Contract Assets',
          children: [
            {
              account_code: '1310',
              account_name: 'Premiums Receivable',
              account_type: 'Asset',
              parent_account: '1300',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 8000000,
              opening_balance_cr: 0,
              period_debits: 1500000,
              period_credits: 1000000,
              closing_balance_dr: 8500000,
              closing_balance_cr: 0,
              balance: 8500000,
              is_reconciled: true
            },
            {
              account_code: '1320',
              account_name: 'Acquisition Costs Asset',
              account_type: 'Asset',
              parent_account: '1300',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Acquisition_Asset',
              opening_balance_dr: 1800000,
              opening_balance_cr: 0,
              period_debits: 400000,
              period_credits: 200000,
              closing_balance_dr: 2000000,
              closing_balance_cr: 0,
              balance: 2000000,
              is_reconciled: true
            },
            {
              account_code: '1330',
              account_name: 'Insurance Contract Asset - PAA',
              account_type: 'Asset',
              parent_account: '1300',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'PAA_Asset',
              opening_balance_dr: 1700000,
              opening_balance_cr: 0,
              period_debits: 350000,
              period_credits: 50000,
              closing_balance_dr: 2000000,
              closing_balance_cr: 0,
              balance: 2000000,
              is_reconciled: true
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
          opening_balance_dr: 8000000,
          opening_balance_cr: 0,
          period_debits: 1500000,
          period_credits: 750000,
          closing_balance_dr: 8750000,
          closing_balance_cr: 0,
          balance: 8750000,
          ytd_movement: 750000,
          is_reconciled: true,
          last_activity_date: '2024-03-20',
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
              opening_balance_dr: 3200000,
              opening_balance_cr: 0,
              period_debits: 500000,
              period_credits: 200000,
              closing_balance_dr: 3500000,
              closing_balance_cr: 0,
              balance: 3500000,
              is_reconciled: true
            },
            {
              account_code: '1420',
              account_name: 'Reinsurance LIC Asset',
              account_type: 'Asset',
              parent_account: '1400',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Reinsurance_LIC',
              opening_balance_dr: 2500000,
              opening_balance_cr: 0,
              period_debits: 400000,
              period_credits: 150000,
              closing_balance_dr: 2750000,
              closing_balance_cr: 0,
              balance: 2750000,
              is_reconciled: true
            },
            {
              account_code: '1430',
              account_name: 'Reinsurance Recoveries Receivable',
              account_type: 'Asset',
              parent_account: '1400',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 2300000,
              opening_balance_cr: 0,
              period_debits: 600000,
              period_credits: 400000,
              closing_balance_dr: 2500000,
              closing_balance_cr: 0,
              balance: 2500000,
              is_reconciled: true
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
      opening_balance_dr: 0,
      opening_balance_cr: 88500000,
      period_debits: 2500000,
      period_credits: 7000000,
      adjustments_dr: 0,
      adjustments_cr: 500000,
      closing_balance_dr: 0,
      closing_balance_cr: 93000000,
      balance: 93000000,
      ytd_movement: 4500000,
      is_reconciled: true,
      children: [
        {
          account_code: '2100',
          account_name: 'Insurance Contract Liabilities',
          account_type: 'Liability',
          parent_account: '2000',
          normal_balance: 'Credit',
          is_active: true,
          ifrs17_category: 'Insurance_Liability',
          opening_balance_dr: 0,
          opening_balance_cr: 82000000,
          period_debits: 1500000,
          period_credits: 4500000,
          adjustments_dr: 0,
          adjustments_cr: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 85000000,
          balance: 85000000,
          ytd_movement: 3000000,
          is_reconciled: true,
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
              opening_balance_dr: 0,
              opening_balance_cr: 23500000,
              period_debits: 750000,
              period_credits: 2250000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 25000000,
              balance: 25000000,
              ytd_movement: 1500000,
              is_reconciled: true,
              last_activity_date: '2024-03-22',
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
              opening_balance_dr: 0,
              opening_balance_cr: 1200000,
              period_debits: 100000,
              period_credits: 400000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 1500000,
              balance: 1500000,
              ytd_movement: 300000,
              is_reconciled: true,
              variance: -50000,
              last_activity_date: '2024-03-20',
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
              opening_balance_dr: 0,
              opening_balance_cr: 8000000,
              period_debits: 250000,
              period_credits: 750000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 8500000,
              balance: 8500000,
              ytd_movement: 500000,
              is_reconciled: true,
              last_activity_date: '2024-03-21',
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
              opening_balance_dr: 0,
              opening_balance_cr: 34000000,
              period_debits: 300000,
              period_credits: 1300000,
              closing_balance_dr: 0,
              closing_balance_cr: 35000000,
              balance: 35000000,
              is_reconciled: true,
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
              opening_balance_dr: 0,
              opening_balance_cr: 15300000,
              period_debits: 100000,
              period_credits: 200000,
              closing_balance_dr: 0,
              closing_balance_cr: 15000000,
              balance: 15000000,
              is_reconciled: true,
              children: [
                {
                  account_code: '2131',
                  account_name: 'Outstanding Claims Reserve',
                  account_type: 'Liability',
                  parent_account: '2130',
                  normal_balance: 'Credit',
                  is_active: true,
                  opening_balance_dr: 0,
                  opening_balance_cr: 10200000,
                  period_debits: 50000,
                  period_credits: 150000,
                  closing_balance_dr: 0,
                  closing_balance_cr: 10000000,
                  balance: 10000000,
                  is_reconciled: true
                },
                {
                  account_code: '2132',
                  account_name: 'IBNR Reserve',
                  account_type: 'Liability',
                  parent_account: '2130',
                  normal_balance: 'Credit',
                  is_active: true,
                  opening_balance_dr: 0,
                  opening_balance_cr: 5100000,
                  period_debits: 50000,
                  period_credits: 50000,
                  closing_balance_dr: 0,
                  closing_balance_cr: 5000000,
                  balance: 5000000,
                  description: 'Incurred But Not Reported',
                  is_reconciled: true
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
          opening_balance_dr: 0,
          opening_balance_cr: 6500000,
          period_debits: 1000000,
          period_credits: 2500000,
          closing_balance_dr: 0,
          closing_balance_cr: 8000000,
          balance: 8000000,
          is_reconciled: true,
          children: [
            {
              account_code: '2210',
              account_name: 'Accounts Payable',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 2700000,
              period_debits: 400000,
              period_credits: 900000,
              closing_balance_dr: 0,
              closing_balance_cr: 3200000,
              balance: 3200000,
              is_reconciled: true
            },
            {
              account_code: '2220',
              account_name: 'Accrued Expenses',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 1500000,
              period_debits: 200000,
              period_credits: 500000,
              closing_balance_dr: 0,
              closing_balance_cr: 1800000,
              balance: 1800000,
              is_reconciled: true
            },
            {
              account_code: '2230',
              account_name: 'Reinsurance Payables',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 1500000,
              period_debits: 300000,
              period_credits: 800000,
              closing_balance_dr: 0,
              closing_balance_cr: 2000000,
              balance: 2000000,
              is_reconciled: true
            },
            {
              account_code: '2240',
              account_name: 'Commission Payables',
              account_type: 'Liability',
              parent_account: '2200',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 800000,
              period_debits: 100000,
              period_credits: 300000,
              closing_balance_dr: 0,
              closing_balance_cr: 1000000,
              balance: 1000000,
              is_reconciled: true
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
      opening_balance_dr: 0,
      opening_balance_cr: 28000000,
      period_debits: 0,
      period_credits: 2000000,
      adjustments_dr: 0,
      adjustments_cr: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 30000000,
      balance: 30000000,
      ytd_movement: 2000000,
      is_reconciled: true,
      children: [
        {
          account_code: '3100',
          account_name: 'Share Capital',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 15000000,
          period_debits: 0,
          period_credits: 0,
          adjustments_dr: 0,
          adjustments_cr: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 15000000,
          balance: 15000000,
          ytd_movement: 0,
          is_reconciled: true
        },
        {
          account_code: '3200',
          account_name: 'Retained Earnings',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 6500000,
          period_debits: 0,
          period_credits: 1500000,
          closing_balance_dr: 0,
          closing_balance_cr: 8000000,
          balance: 8000000,
          is_reconciled: true
        },
        {
          account_code: '3300',
          account_name: 'Other Comprehensive Income',
          account_type: 'Equity',
          parent_account: '3000',
          normal_balance: 'Credit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 1800000,
          period_debits: 0,
          period_credits: 200000,
          closing_balance_dr: 0,
          closing_balance_cr: 2000000,
          balance: 2000000,
          is_reconciled: true,
          children: [
            {
              account_code: '3310',
              account_name: 'Insurance Finance - OCI',
              account_type: 'Equity',
              parent_account: '3300',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'OCI_Insurance',
              opening_balance_dr: 0,
              opening_balance_cr: 1200000,
              period_debits: 0,
              period_credits: 300000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 1500000,
              balance: 1500000,
              ytd_movement: 300000,
              is_reconciled: true,
              last_activity_date: '2024-03-19',
              description: 'IFRS17 OCI Option'
            },
            {
              account_code: '3320',
              account_name: 'Investment Revaluation Reserve',
              account_type: 'Equity',
              parent_account: '3300',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 600000,
              period_debits: 0,
              period_credits: -100000,
              closing_balance_dr: 0,
              closing_balance_cr: 500000,
              balance: 500000,
              is_reconciled: true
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
          opening_balance_dr: 0,
          opening_balance_cr: 4700000,
          period_debits: 0,
          period_credits: 300000,
          closing_balance_dr: 0,
          closing_balance_cr: 5000000,
          balance: 5000000,
          is_reconciled: true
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
      opening_balance_dr: 0,
      opening_balance_cr: 0,
      period_debits: 250000,
      period_credits: 32000000,
      adjustments_dr: 0,
      adjustments_cr: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 31750000,
      balance: 31750000,
      ytd_movement: 31750000,
      is_reconciled: true,
      children: [
        {
          account_code: '4100',
          account_name: 'Insurance Revenue',
          account_type: 'Revenue',
          parent_account: '4000',
          normal_balance: 'Credit',
          is_active: true,
          ifrs17_category: 'Insurance_Revenue',
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 25000000,
          adjustments_dr: 0,
          adjustments_cr: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 25000000,
          balance: 25000000,
          ytd_movement: 25000000,
          is_reconciled: true,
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
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 0,
              period_credits: 18500000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 18500000,
              balance: 18500000,
              ytd_movement: 18500000,
              is_reconciled: true,
              last_activity_date: '2024-03-22',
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
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 0,
              period_credits: 4500000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 4500000,
              balance: 4500000,
              ytd_movement: 4500000,
              is_reconciled: true,
              last_activity_date: '2024-03-22'
            },
            {
              account_code: '4130',
              account_name: 'Insurance Revenue - Experience Adjustments',
              account_type: 'Revenue',
              parent_account: '4100',
              normal_balance: 'Credit',
              is_active: true,
              ifrs17_category: 'Experience_Adj',
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 0,
              period_credits: 2000000,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 0,
              closing_balance_cr: 2000000,
              balance: 2000000,
              is_reconciled: true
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
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 50000,
          period_credits: 3550000,
          closing_balance_dr: 0,
          closing_balance_cr: 3500000,
          balance: 3500000,
          is_reconciled: true,
          children: [
            {
              account_code: '4210',
              account_name: 'Ceding Commission Income',
              account_type: 'Revenue',
              parent_account: '4200',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 0,
              period_credits: 2500000,
              closing_balance_dr: 0,
              closing_balance_cr: 2500000,
              balance: 2500000,
              is_reconciled: true
            },
            {
              account_code: '4220',
              account_name: 'Reinsurance Recoveries',
              account_type: 'Revenue',
              parent_account: '4200',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 50000,
              period_credits: 1050000,
              closing_balance_dr: 0,
              closing_balance_cr: 1000000,
              balance: 1000000,
              is_reconciled: true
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
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 200000,
          period_credits: 3450000,
          closing_balance_dr: 0,
          closing_balance_cr: 3250000,
          balance: 3250000,
          is_reconciled: true,
          children: [
            {
              account_code: '4310',
              account_name: 'Interest Income',
              account_type: 'Revenue',
              parent_account: '4300',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 0,
              period_credits: 2000000,
              closing_balance_dr: 0,
              closing_balance_cr: 2000000,
              balance: 2000000,
              is_reconciled: true
            },
            {
              account_code: '4320',
              account_name: 'Dividend Income',
              account_type: 'Revenue',
              parent_account: '4300',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 0,
              period_credits: 750000,
              closing_balance_dr: 0,
              closing_balance_cr: 750000,
              balance: 750000,
              is_reconciled: true
            },
            {
              account_code: '4330',
              account_name: 'Realized Gains',
              account_type: 'Revenue',
              parent_account: '4300',
              normal_balance: 'Credit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 200000,
              period_credits: 700000,
              closing_balance_dr: 0,
              closing_balance_cr: 500000,
              balance: 500000,
              is_reconciled: true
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
      opening_balance_dr: 0,
      opening_balance_cr: 0,
      period_debits: 30500000,
      period_credits: 250000,
      adjustments_dr: 250000,
      adjustments_cr: 0,
      closing_balance_dr: 30500000,
      closing_balance_cr: 0,
      balance: 30500000,
      ytd_movement: 30500000,
      is_reconciled: true,
      children: [
        {
          account_code: '5100',
          account_name: 'Insurance Service Expenses',
          account_type: 'Expense',
          parent_account: '5000',
          normal_balance: 'Debit',
          is_active: true,
          ifrs17_category: 'Insurance_Expense',
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 18000000,
          period_credits: 0,
          adjustments_dr: 0,
          adjustments_cr: 0,
          closing_balance_dr: 18000000,
          closing_balance_cr: 0,
          balance: 18000000,
          ytd_movement: 18000000,
          is_reconciled: true,
          children: [
            {
              account_code: '5110',
              account_name: 'Claims and Benefits Incurred',
              account_type: 'Expense',
              parent_account: '5100',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 15250000,
              period_credits: 0,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 15250000,
              closing_balance_cr: 0,
              balance: 15250000,
              ytd_movement: 15250000,
              is_reconciled: true,
              last_activity_date: '2024-03-23'
            },
            {
              account_code: '5120',
              account_name: 'Claims Handling Costs',
              account_type: 'Expense',
              parent_account: '5100',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 1250000,
              period_credits: 0,
              closing_balance_dr: 1250000,
              closing_balance_cr: 0,
              balance: 1250000,
              is_reconciled: true
            },
            {
              account_code: '5140',
              account_name: 'Losses on Onerous Contracts',
              account_type: 'Expense',
              parent_account: '5100',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Onerous_Loss',
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 1500000,
              period_credits: 0,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 1500000,
              closing_balance_cr: 0,
              balance: 1500000,
              ytd_movement: 1500000,
              is_reconciled: false,
              variance: -100000,
              last_activity_date: '2024-03-20'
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
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 4500000,
          period_credits: 0,
          closing_balance_dr: 4500000,
          closing_balance_cr: 0,
          balance: 4500000,
          is_reconciled: true,
          children: [
            {
              account_code: '5210',
              account_name: 'Commission Expenses',
              account_type: 'Expense',
              parent_account: '5200',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 3000000,
              period_credits: 0,
              closing_balance_dr: 3000000,
              closing_balance_cr: 0,
              balance: 3000000,
              is_reconciled: true
            },
            {
              account_code: '5220',
              account_name: 'Underwriting Expenses',
              account_type: 'Expense',
              parent_account: '5200',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 1000000,
              period_credits: 0,
              closing_balance_dr: 1000000,
              closing_balance_cr: 0,
              balance: 1000000,
              is_reconciled: true
            },
            {
              account_code: '5230',
              account_name: 'Policy Administration Expenses',
              account_type: 'Expense',
              parent_account: '5200',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 500000,
              period_credits: 0,
              closing_balance_dr: 500000,
              closing_balance_cr: 0,
              balance: 500000,
              is_reconciled: true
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
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 1500000,
          period_credits: 50000,
          closing_balance_dr: 1500000,
          closing_balance_cr: 0,
          balance: 1500000,
          is_reconciled: true,
          children: [
            {
              account_code: '5310',
              account_name: 'Insurance Finance Costs',
              account_type: 'Expense',
              parent_account: '5300',
              normal_balance: 'Debit',
              is_active: true,
              ifrs17_category: 'Insurance_Finance',
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 1050000,
              period_credits: 0,
              adjustments_dr: 0,
              adjustments_cr: 0,
              closing_balance_dr: 1050000,
              closing_balance_cr: 0,
              balance: 1050000,
              ytd_movement: 1050000,
              is_reconciled: true,
              last_activity_date: '2024-03-21',
              description: 'Discount Unwinding'
            },
            {
              account_code: '5320',
              account_name: 'Investment Management Costs',
              account_type: 'Expense',
              parent_account: '5300',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 450000,
              period_credits: 50000,
              closing_balance_dr: 450000,
              closing_balance_cr: 0,
              balance: 450000,
              is_reconciled: true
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
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 6500000,
          period_credits: 200000,
          closing_balance_dr: 6500000,
          closing_balance_cr: 0,
          balance: 6500000,
          is_reconciled: true,
          children: [
            {
              account_code: '5410',
              account_name: 'Staff Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 4000000,
              period_credits: 0,
              closing_balance_dr: 4000000,
              closing_balance_cr: 0,
              balance: 4000000,
              is_reconciled: true
            },
            {
              account_code: '5420',
              account_name: 'Technology Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 1500000,
              period_credits: 0,
              closing_balance_dr: 1500000,
              closing_balance_cr: 0,
              balance: 1500000,
              is_reconciled: true
            },
            {
              account_code: '5430',
              account_name: 'Regulatory Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 500000,
              period_credits: 0,
              closing_balance_dr: 500000,
              closing_balance_cr: 0,
              balance: 500000,
              description: 'NIC Levies & Compliance',
              is_reconciled: true
            },
            {
              account_code: '5440',
              account_name: 'Occupancy Costs',
              account_type: 'Expense',
              parent_account: '5400',
              normal_balance: 'Debit',
              is_active: true,
              opening_balance_dr: 0,
              opening_balance_cr: 0,
              period_debits: 500000,
              period_credits: 200000,
              closing_balance_dr: 500000,
              closing_balance_cr: 0,
              balance: 500000,
              is_reconciled: true
            }
          ]
        }
      ]
    }
  ];

  const [accounts, setAccounts] = useState<Account[]>(defaultAccounts);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getAccountByCode = (code: string): Account | null => {
    const findAccount = (accountList: Account[]): Account | null => {
      for (const account of accountList) {
        if (account.account_code === code) return account;
        if (account.children) {
          const found = findAccount(account.children);
          if (found) return found;
        }
      }
      return null;
    };
    return findAccount(accounts);
  };

  const updateAccountBalance = (code: string, updates: Partial<Account>) => {
    const updateAccountInList = (accountList: Account[]): Account[] => {
      return accountList.map(account => {
        if (account.account_code === code) {
          return { ...account, ...updates };
        }
        if (account.children) {
          return {
            ...account,
            children: updateAccountInList(account.children)
          };
        }
        return account;
      });
    };
    
    setAccounts(prevAccounts => updateAccountInList(prevAccounts));
  };

  const refreshAccounts = async () => {
    setLoading(true);
    try {
      // In production, fetch from API
      const response = await fetch('http://localhost:9000/api/v1/subledger/trial-balance');
      const data = await response.json();
      
      if (data.trial_balance && data.trial_balance.length > 0) {
        // Map API data to our account structure
        // For now, just update balances in existing structure
        console.log('Refreshing accounts from API...');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh accounts');
      console.error('Error refreshing accounts:', err);
    } finally {
      setLoading(false);
    }
  };

  // Initialize new account with Trial Balance fields
  const initializeTrialBalanceFields = (account: Partial<Account>): Account => {
    const now = new Date().toISOString();
    const normalBalance = account.normal_balance || 
      (account.account_type === 'Asset' || account.account_type === 'Expense' ? 'Debit' : 'Credit');
    
    return {
      ...account,
      normal_balance: normalBalance,
      is_active: account.is_active !== false,
      balance: account.balance || 0,
      // Initialize Trial Balance fields
      opening_balance_dr: account.opening_balance_dr || 0,
      opening_balance_cr: account.opening_balance_cr || 0,
      period_debits: account.period_debits || 0,
      period_credits: account.period_credits || 0,
      adjustments_dr: account.adjustments_dr || 0,
      adjustments_cr: account.adjustments_cr || 0,
      closing_balance_dr: normalBalance === 'Debit' ? (account.balance || 0) : 0,
      closing_balance_cr: normalBalance === 'Credit' ? (account.balance || 0) : 0,
      ytd_movement: account.ytd_movement || 0,
      mtd_movement: account.mtd_movement || 0,
      is_reconciled: account.is_reconciled || false,
      last_activity_date: account.last_activity_date || now.split('T')[0],
      variance: account.variance || 0,
      budget_variance: account.budget_variance || 0,
      created_date: account.created_date || now,
      modified_date: now,
      created_by: account.created_by || 'system'
    } as Account;
  };

  // Create new account - automatically appears in Trial Balance
  const createAccount = useCallback(async (newAccount: Omit<Account, 'created_date' | 'modified_date'>): Promise<boolean> => {
    setLoading(true);
    setError(null);
    
    try {
      // Check if account code already exists
      const existing = getAccountByCode(newAccount.account_code);
      if (existing) {
        setError(`Account code ${newAccount.account_code} already exists`);
        return false;
      }

      // Initialize with Trial Balance fields
      const accountWithTrialBalance = initializeTrialBalanceFields(newAccount);
      
      // Add to appropriate parent or root level
      if (newAccount.parent_account) {
        // Add as child to parent account
        const addToParent = (accountList: Account[]): Account[] => {
          return accountList.map(account => {
            if (account.account_code === newAccount.parent_account) {
              return {
                ...account,
                children: [...(account.children || []), accountWithTrialBalance]
              };
            }
            if (account.children) {
              return {
                ...account,
                children: addToParent(account.children)
              };
            }
            return account;
          });
        };
        
        setAccounts(prevAccounts => addToParent(prevAccounts));
      } else {
        // Add to root level
        setAccounts(prevAccounts => [...prevAccounts, accountWithTrialBalance]);
      }

      // In production, also save to backend
      try {
        await fetch('http://localhost:9000/api/v1/accounts', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(accountWithTrialBalance)
        });
      } catch (apiError) {
        console.error('Failed to save to backend:', apiError);
        // Continue anyway - local state is updated
      }

      return true;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create account');
      return false;
    } finally {
      setLoading(false);
    }
  }, [accounts]);

  // Update existing account
  const updateAccount = useCallback(async (code: string, updates: Partial<Account>): Promise<boolean> => {
    setLoading(true);
    setError(null);
    
    try {
      const updateAccountInList = (accountList: Account[]): Account[] => {
        return accountList.map(account => {
          if (account.account_code === code) {
            const updatedAccount = {
              ...account,
              ...updates,
              modified_date: new Date().toISOString()
            };
            
            // Recalculate closing balances if needed
            if (updates.period_debits !== undefined || updates.period_credits !== undefined) {
              const isDebitAccount = account.normal_balance === 'Debit';
              const netMovement = (updatedAccount.period_debits || 0) - (updatedAccount.period_credits || 0);
              
              if (isDebitAccount) {
                updatedAccount.closing_balance_dr = (updatedAccount.opening_balance_dr || 0) + netMovement;
                updatedAccount.closing_balance_cr = 0;
              } else {
                updatedAccount.closing_balance_cr = (updatedAccount.opening_balance_cr || 0) - netMovement;
                updatedAccount.closing_balance_dr = 0;
              }
              
              updatedAccount.balance = Math.abs(
                updatedAccount.closing_balance_dr - updatedAccount.closing_balance_cr
              );
            }
            
            return updatedAccount;
          }
          if (account.children) {
            return {
              ...account,
              children: updateAccountInList(account.children)
            };
          }
          return account;
        });
      };
      
      setAccounts(prevAccounts => updateAccountInList(prevAccounts));

      // In production, also save to backend
      try {
        await fetch(`http://localhost:9000/api/v1/accounts/${code}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(updates)
        });
      } catch (apiError) {
        console.error('Failed to update backend:', apiError);
      }

      return true;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update account');
      return false;
    } finally {
      setLoading(false);
    }
  }, []);

  // Delete account
  const deleteAccount = useCallback(async (code: string): Promise<boolean> => {
    setLoading(true);
    setError(null);
    
    try {
      const removeFromList = (accountList: Account[]): Account[] => {
        return accountList
          .filter(account => account.account_code !== code)
          .map(account => {
            if (account.children) {
              return {
                ...account,
                children: removeFromList(account.children)
              };
            }
            return account;
          });
      };
      
      setAccounts(prevAccounts => removeFromList(prevAccounts));

      // In production, also delete from backend
      try {
        await fetch(`http://localhost:9000/api/v1/accounts/${code}`, {
          method: 'DELETE'
        });
      } catch (apiError) {
        console.error('Failed to delete from backend:', apiError);
      }

      return true;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete account');
      return false;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAccounts();
  }, []);

  const value = {
    accounts,
    setAccounts,
    getAccountByCode,
    updateAccountBalance,
    refreshAccounts,
    createAccount,
    updateAccount,
    deleteAccount,
    loading,
    error
  };

  return (
    <AccountingContext.Provider value={value}>
      {children}
    </AccountingContext.Provider>
  );
};