'use client'

import React, { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react';
import { 
  JournalEntry, 
  JournalEntryLine, 
  GeneralLedgerEntry, 
  ValidationResult,
  AccountBalance
} from '@/types/accounting';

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
  // Only posted journal entries affect these balances
  opening_balance: number;
  period_debits: number;
  period_credits: number;
  closing_balance: number;
  created_date: string;
  modified_date: string;
}

interface DoubleEntryContextType {
  // Accounts
  accounts: Account[];
  getAccountByCode: (code: string) => Account | null;
  createAccount: (account: Omit<Account, 'created_date' | 'modified_date'>) => Promise<boolean>;
  
  // Journal Entries
  journalEntries: JournalEntry[];
  createJournalEntry: (entry: Omit<JournalEntry, 'id' | 'entry_number' | 'created_date' | 'is_balanced' | 'total_debits' | 'total_credits'>) => Promise<ValidationResult>;
  postJournalEntry: (entryId: string) => Promise<ValidationResult>;
  getJournalEntry: (entryId: string) => JournalEntry | null;
  
  // General Ledger
  generalLedger: GeneralLedgerEntry[];
  getAccountLedger: (accountCode: string) => GeneralLedgerEntry[];
  
  // Trial Balance (always balanced)
  getTrialBalance: () => {
    accounts: Array<{
      account_code: string;
      account_name: string;
      account_type: string;
      debit_balance: number;
      credit_balance: number;
    }>;
    total_debits: number;
    total_credits: number;
    is_balanced: boolean;
  };
  
  // Validation
  validateJournalEntry: (entry: JournalEntry) => ValidationResult;
  
  loading: boolean;
  error: string | null;
}

const DoubleEntryContext = createContext<DoubleEntryContextType | undefined>(undefined);

export const useDoubleEntry = () => {
  const context = useContext(DoubleEntryContext);
  if (!context) {
    throw new Error('useDoubleEntry must be used within DoubleEntryProvider');
  }
  return context;
};

interface DoubleEntryProviderProps {
  children: ReactNode;
}

export const DoubleEntryProvider: React.FC<DoubleEntryProviderProps> = ({ children }) => {
  // Initialize with zero balances - only posted journal entries create balances
  const initialAccounts: Account[] = [
    // Assets
    {
      account_code: '1000',
      account_name: 'Cash and Cash Equivalents',
      account_type: 'Asset',
      normal_balance: 'Debit',
      is_active: true,
      is_control_account: false,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    {
      account_code: '1100',
      account_name: 'Accounts Receivable',
      account_type: 'Asset',
      normal_balance: 'Debit',
      is_active: true,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    {
      account_code: '1200',
      account_name: 'Premiums Receivable',
      account_type: 'Asset',
      normal_balance: 'Debit',
      is_active: true,
      ifrs17_category: 'Insurance_Asset',
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    // Liabilities
    {
      account_code: '2000',
      account_name: 'Accounts Payable',
      account_type: 'Liability',
      normal_balance: 'Credit',
      is_active: true,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    {
      account_code: '2100',
      account_name: 'Insurance Contract Liabilities',
      account_type: 'Liability',
      normal_balance: 'Credit',
      is_active: true,
      ifrs17_category: 'Insurance_Liability',
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    // Equity
    {
      account_code: '3000',
      account_name: 'Share Capital',
      account_type: 'Equity',
      normal_balance: 'Credit',
      is_active: true,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    {
      account_code: '3100',
      account_name: 'Retained Earnings',
      account_type: 'Equity',
      normal_balance: 'Credit',
      is_active: true,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    // Revenue
    {
      account_code: '4000',
      account_name: 'Insurance Revenue',
      account_type: 'Revenue',
      normal_balance: 'Credit',
      is_active: true,
      ifrs17_category: 'Insurance_Revenue',
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    {
      account_code: '4100',
      account_name: 'Investment Income',
      account_type: 'Revenue',
      normal_balance: 'Credit',
      is_active: true,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    // Expenses
    {
      account_code: '5000',
      account_name: 'Claims and Benefits',
      account_type: 'Expense',
      normal_balance: 'Debit',
      is_active: true,
      ifrs17_category: 'Insurance_Expense',
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    },
    {
      account_code: '5100',
      account_name: 'Operating Expenses',
      account_type: 'Expense',
      normal_balance: 'Debit',
      is_active: true,
      opening_balance: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance: 0,
      created_date: new Date().toISOString(),
      modified_date: new Date().toISOString()
    }
  ];

  const [accounts, setAccounts] = useState<Account[]>(initialAccounts);
  const [journalEntries, setJournalEntries] = useState<JournalEntry[]>([]);
  const [generalLedger, setGeneralLedger] = useState<GeneralLedgerEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [entryCounter, setEntryCounter] = useState(1);

  // Get account by code
  const getAccountByCode = (code: string): Account | null => {
    return accounts.find(acc => acc.account_code === code) || null;
  };

  // Create new account (with zero balance)
  const createAccount = async (newAccount: Omit<Account, 'created_date' | 'modified_date'>): Promise<boolean> => {
    try {
      const existing = getAccountByCode(newAccount.account_code);
      if (existing) {
        setError(`Account ${newAccount.account_code} already exists`);
        return false;
      }

      const account: Account = {
        ...newAccount,
        opening_balance: 0,
        period_debits: 0,
        period_credits: 0,
        closing_balance: 0,
        created_date: new Date().toISOString(),
        modified_date: new Date().toISOString()
      };

      setAccounts(prev => [...prev, account]);
      return true;
    } catch (err) {
      setError('Failed to create account');
      return false;
    }
  };

  // Validate journal entry (must balance)
  const validateJournalEntry = (entry: JournalEntry): ValidationResult => {
    const errors: string[] = [];
    const warnings: string[] = [];

    // Check if entry has lines
    if (!entry.lines || entry.lines.length === 0) {
      errors.push('Journal entry must have at least one line');
    }

    // Check if all accounts exist
    entry.lines.forEach(line => {
      const account = getAccountByCode(line.account_code);
      if (!account) {
        errors.push(`Account ${line.account_code} does not exist`);
      }
      if (account && !account.is_active) {
        warnings.push(`Account ${line.account_code} is inactive`);
      }
    });

    // Calculate totals
    const totalDebits = entry.lines.reduce((sum, line) => sum + line.debit_amount, 0);
    const totalCredits = entry.lines.reduce((sum, line) => sum + line.credit_amount, 0);

    // Check if balanced
    if (Math.abs(totalDebits - totalCredits) > 0.01) {
      errors.push(`Entry is not balanced. Debits: ${totalDebits.toFixed(2)}, Credits: ${totalCredits.toFixed(2)}`);
    }

    // Check for valid amounts
    entry.lines.forEach((line, index) => {
      if (line.debit_amount < 0 || line.credit_amount < 0) {
        errors.push(`Line ${index + 1}: Amounts cannot be negative`);
      }
      if (line.debit_amount > 0 && line.credit_amount > 0) {
        errors.push(`Line ${index + 1}: Cannot have both debit and credit on same line`);
      }
      if (line.debit_amount === 0 && line.credit_amount === 0) {
        errors.push(`Line ${index + 1}: Must have either debit or credit amount`);
      }
    });

    return {
      is_valid: errors.length === 0,
      errors,
      warnings
    };
  };

  // Create journal entry (draft)
  const createJournalEntry = async (
    entry: Omit<JournalEntry, 'id' | 'entry_number' | 'created_date' | 'is_balanced' | 'total_debits' | 'total_credits'>
  ): Promise<ValidationResult> => {
    try {
      // Calculate totals
      const totalDebits = entry.lines.reduce((sum, line) => sum + line.debit_amount, 0);
      const totalCredits = entry.lines.reduce((sum, line) => sum + line.credit_amount, 0);
      
      const newEntry: JournalEntry = {
        ...entry,
        id: `JE-${Date.now()}`,
        entry_number: `JE${String(entryCounter).padStart(6, '0')}`,
        created_date: new Date().toISOString(),
        total_debits: totalDebits,
        total_credits: totalCredits,
        is_balanced: Math.abs(totalDebits - totalCredits) < 0.01,
        status: 'draft'
      };

      // Validate before saving
      const validation = validateJournalEntry(newEntry);
      if (!validation.is_valid) {
        return validation;
      }

      setJournalEntries(prev => [...prev, newEntry]);
      setEntryCounter(prev => prev + 1);

      return { is_valid: true, errors: [], warnings: validation.warnings };
    } catch (err) {
      return {
        is_valid: false,
        errors: ['Failed to create journal entry'],
        warnings: []
      };
    }
  };

  // Post journal entry (affects account balances)
  const postJournalEntry = async (entryId: string): Promise<ValidationResult> => {
    try {
      const entry = journalEntries.find(je => je.id === entryId);
      if (!entry) {
        return {
          is_valid: false,
          errors: ['Journal entry not found'],
          warnings: []
        };
      }

      if (entry.status === 'posted') {
        return {
          is_valid: false,
          errors: ['Entry already posted'],
          warnings: []
        };
      }

      // Validate again before posting
      const validation = validateJournalEntry(entry);
      if (!validation.is_valid) {
        return validation;
      }

      // Update account balances
      const updatedAccounts = [...accounts];
      const newLedgerEntries: GeneralLedgerEntry[] = [];

      entry.lines.forEach(line => {
        const accountIndex = updatedAccounts.findIndex(acc => acc.account_code === line.account_code);
        if (accountIndex !== -1) {
          const account = updatedAccounts[accountIndex];
          
          // Update period movements
          account.period_debits += line.debit_amount;
          account.period_credits += line.credit_amount;
          
          // Calculate new closing balance
          if (account.normal_balance === 'Debit') {
            account.closing_balance = account.opening_balance + account.period_debits - account.period_credits;
          } else {
            account.closing_balance = account.opening_balance + account.period_credits - account.period_debits;
          }
          
          account.modified_date = new Date().toISOString();

          // Create general ledger entry
          const ledgerEntry: GeneralLedgerEntry = {
            id: `GL-${Date.now()}-${line.account_code}`,
            account_code: line.account_code,
            journal_entry_id: entry.id,
            entry_date: entry.entry_date,
            description: line.description || entry.description,
            debit_amount: line.debit_amount,
            credit_amount: line.credit_amount,
            running_balance: account.closing_balance,
            posted_date: new Date().toISOString()
          };
          
          newLedgerEntries.push(ledgerEntry);
        }
      });

      // Update entry status
      const updatedEntries = journalEntries.map(je => 
        je.id === entryId 
          ? { ...je, status: 'posted' as const, posted_date: new Date().toISOString() }
          : je
      );

      // Apply all updates
      setAccounts(updatedAccounts);
      setJournalEntries(updatedEntries);
      setGeneralLedger(prev => [...prev, ...newLedgerEntries]);

      return { is_valid: true, errors: [], warnings: [] };
    } catch (err) {
      return {
        is_valid: false,
        errors: ['Failed to post journal entry'],
        warnings: []
      };
    }
  };

  // Get journal entry by ID
  const getJournalEntry = (entryId: string): JournalEntry | null => {
    return journalEntries.find(je => je.id === entryId) || null;
  };

  // Get account ledger
  const getAccountLedger = (accountCode: string): GeneralLedgerEntry[] => {
    return generalLedger.filter(entry => entry.account_code === accountCode);
  };

  // Get trial balance (always balanced by design)
  const getTrialBalance = () => {
    const trialBalanceAccounts = accounts.map(account => {
      const isDebitBalance = account.normal_balance === 'Debit';
      const balance = Math.abs(account.closing_balance);
      
      return {
        account_code: account.account_code,
        account_name: account.account_name,
        account_type: account.account_type,
        debit_balance: isDebitBalance && balance > 0 ? balance : 0,
        credit_balance: !isDebitBalance && balance > 0 ? balance : 0
      };
    });

    const totalDebits = trialBalanceAccounts.reduce((sum, acc) => sum + acc.debit_balance, 0);
    const totalCredits = trialBalanceAccounts.reduce((sum, acc) => sum + acc.credit_balance, 0);

    return {
      accounts: trialBalanceAccounts,
      total_debits: totalDebits,
      total_credits: totalCredits,
      is_balanced: Math.abs(totalDebits - totalCredits) < 0.01
    };
  };

  const value = {
    accounts,
    getAccountByCode,
    createAccount,
    journalEntries,
    createJournalEntry,
    postJournalEntry,
    getJournalEntry,
    generalLedger,
    getAccountLedger,
    getTrialBalance,
    validateJournalEntry,
    loading,
    error
  };

  return (
    <DoubleEntryContext.Provider value={value}>
      {children}
    </DoubleEntryContext.Provider>
  );
};