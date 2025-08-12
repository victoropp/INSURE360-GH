'use client'

import React, { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react';
import { 
  JournalEntry, 
  JournalEntryLine, 
  GeneralLedgerEntry, 
  ValidationResult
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
  balance?: number;
  ytd_movement?: number;
  mtd_movement?: number;
  children?: Account[];
  // Trial Balance specific fields - updated only by posted journal entries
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

interface IntegratedAccountingContextType {
  // Accounts
  accounts: Account[];
  setAccounts: (accounts: Account[]) => void;
  getAccountByCode: (code: string) => Account | null;
  updateAccountBalance: (code: string, balance: Partial<Account>) => void;
  refreshAccounts: () => Promise<void>;
  createAccount: (account: Omit<Account, 'created_date' | 'modified_date'>) => Promise<boolean>;
  updateAccount: (code: string, updates: Partial<Account>) => Promise<boolean>;
  deleteAccount: (code: string) => Promise<boolean>;
  
  // Journal Entries (Double-Entry)
  journalEntries: JournalEntry[];
  createJournalEntry: (entry: Omit<JournalEntry, 'id' | 'entry_number' | 'created_date' | 'is_balanced' | 'total_debits' | 'total_credits'>) => Promise<ValidationResult>;
  postJournalEntry: (entryId: string) => Promise<ValidationResult>;
  getJournalEntry: (entryId: string) => JournalEntry | null;
  validateJournalEntry: (entry: JournalEntry) => ValidationResult;
  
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
  
  loading: boolean;
  error: string | null;
}

const IntegratedAccountingContext = createContext<IntegratedAccountingContextType | undefined>(undefined);

export const useIntegratedAccounting = () => {
  const context = useContext(IntegratedAccountingContext);
  if (!context) {
    throw new Error('useIntegratedAccounting must be used within IntegratedAccountingProvider');
  }
  return context;
};

interface IntegratedAccountingProviderProps {
  children: ReactNode;
}

export const IntegratedAccountingProvider: React.FC<IntegratedAccountingProviderProps> = ({ children }) => {
  // IFRS17-compliant Chart of Accounts with existing data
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
      opening_balance_dr: 0,
      opening_balance_cr: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 0,
      balance: 0,
      is_reconciled: true,
      children: [
        {
          account_code: '1100',
          account_name: 'Cash and Cash Equivalents',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
        },
        {
          account_code: '1200',
          account_name: 'Investments',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
        },
        {
          account_code: '1300',
          account_name: 'Insurance Contract Assets',
          account_type: 'Asset',
          parent_account: '1000',
          normal_balance: 'Debit',
          is_active: true,
          ifrs17_category: 'Insurance_Asset',
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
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
      opening_balance_cr: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 0,
      balance: 0,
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
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
        },
        {
          account_code: '2200',
          account_name: 'Accounts Payable',
          account_type: 'Liability',
          parent_account: '2000',
          normal_balance: 'Credit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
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
      opening_balance_cr: 0,
      period_debits: 0,
      period_credits: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 0,
      balance: 0,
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
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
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
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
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
      period_debits: 0,
      period_credits: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 0,
      balance: 0,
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
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
        },
        {
          account_code: '4200',
          account_name: 'Investment Income',
          account_type: 'Revenue',
          parent_account: '4000',
          normal_balance: 'Credit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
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
      period_debits: 0,
      period_credits: 0,
      closing_balance_dr: 0,
      closing_balance_cr: 0,
      balance: 0,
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
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
        },
        {
          account_code: '5200',
          account_name: 'Operating Expenses',
          account_type: 'Expense',
          parent_account: '5000',
          normal_balance: 'Debit',
          is_active: true,
          opening_balance_dr: 0,
          opening_balance_cr: 0,
          period_debits: 0,
          period_credits: 0,
          closing_balance_dr: 0,
          closing_balance_cr: 0,
          balance: 0,
          is_reconciled: true
        }
      ]
    }
  ];

  const [accounts, setAccounts] = useState<Account[]>(defaultAccounts);
  const [journalEntries, setJournalEntries] = useState<JournalEntry[]>([]);
  const [generalLedger, setGeneralLedger] = useState<GeneralLedgerEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Get account by code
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

  // Update account balance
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

  // Refresh accounts from backend
  const refreshAccounts = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:9000/api/v1/journals/trial-balance');
      const data = await response.json();
      
      if (data.accounts && data.accounts.length > 0) {
        console.log('Refreshing accounts from backend...');
      }
    } catch (err) {
      setError('Failed to refresh accounts');
      console.error('Error refreshing accounts:', err);
    } finally {
      setLoading(false);
    }
  };

  // Validate journal entry (must balance)
  const validateJournalEntry = (entry: JournalEntry): ValidationResult => {
    const errors: string[] = [];
    const warnings: string[] = [];

    // Check if entry has lines
    if (!entry.lines || entry.lines.length < 2) {
      errors.push('Journal entry must have at least 2 lines');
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

  // Create journal entry (with backend integration)
  const createJournalEntry = async (
    entry: Omit<JournalEntry, 'id' | 'entry_number' | 'created_date' | 'is_balanced' | 'total_debits' | 'total_credits'>
  ): Promise<ValidationResult> => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/journals/entries', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(entry)
      });

      if (!response.ok) {
        const error = await response.json();
        return {
          is_valid: false,
          errors: [error.detail || 'Failed to create journal entry'],
          warnings: []
        };
      }

      const newEntry = await response.json();
      setJournalEntries(prev => [...prev, newEntry]);

      return { is_valid: true, errors: [], warnings: [] };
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
      const response = await fetch(`http://localhost:9000/api/v1/journals/entries/${entryId}/post`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ entry_id: entryId, posted_by: 'user' })
      });

      if (!response.ok) {
        const error = await response.json();
        return {
          is_valid: false,
          errors: [error.detail || 'Failed to post journal entry'],
          warnings: []
        };
      }

      const result = await response.json();
      
      // Update local state
      await refreshAccounts();
      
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
    const flattenAccounts = (accountList: Account[]): Account[] => {
      const result: Account[] = [];
      for (const account of accountList) {
        result.push(account);
        if (account.children) {
          result.push(...flattenAccounts(account.children));
        }
      }
      return result;
    };

    const allAccounts = flattenAccounts(accounts);
    
    const trialBalanceAccounts = allAccounts
      .filter(account => !account.is_control_account)
      .map(account => {
        const isDebitBalance = account.normal_balance === 'Debit';
        const balance = Math.abs(account.closing_balance_dr || 0) - Math.abs(account.closing_balance_cr || 0);
        
        return {
          account_code: account.account_code,
          account_name: account.account_name,
          account_type: account.account_type,
          debit_balance: isDebitBalance && balance > 0 ? Math.abs(balance) : 
                        !isDebitBalance && balance < 0 ? 0 : 
                        account.closing_balance_dr || 0,
          credit_balance: !isDebitBalance && balance > 0 ? Math.abs(balance) : 
                         isDebitBalance && balance < 0 ? 0 : 
                         account.closing_balance_cr || 0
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

  // Create account
  const createAccount = useCallback(async (newAccount: Omit<Account, 'created_date' | 'modified_date'>): Promise<boolean> => {
    setLoading(true);
    setError(null);
    
    try {
      const existing = getAccountByCode(newAccount.account_code);
      if (existing) {
        setError(`Account code ${newAccount.account_code} already exists`);
        return false;
      }

      const accountWithDefaults = {
        ...newAccount,
        opening_balance_dr: 0,
        opening_balance_cr: 0,
        period_debits: 0,
        period_credits: 0,
        closing_balance_dr: 0,
        closing_balance_cr: 0,
        created_date: new Date().toISOString(),
        modified_date: new Date().toISOString()
      };

      // Add to appropriate parent or root level
      if (newAccount.parent_account) {
        const addToParent = (accountList: Account[]): Account[] => {
          return accountList.map(account => {
            if (account.account_code === newAccount.parent_account) {
              return {
                ...account,
                children: [...(account.children || []), accountWithDefaults]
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
        setAccounts(prevAccounts => [...prevAccounts, accountWithDefaults]);
      }

      return true;
    } catch (err) {
      setError('Failed to create account');
      return false;
    } finally {
      setLoading(false);
    }
  }, [accounts]);

  // Update account
  const updateAccount = useCallback(async (code: string, updates: Partial<Account>): Promise<boolean> => {
    setLoading(true);
    setError(null);
    
    try {
      updateAccountBalance(code, updates);
      return true;
    } catch (err) {
      setError('Failed to update account');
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
      return true;
    } catch (err) {
      setError('Failed to delete account');
      return false;
    } finally {
      setLoading(false);
    }
  }, []);

  // Load journal entries on mount
  useEffect(() => {
    const loadJournalEntries = async () => {
      try {
        const response = await fetch('http://localhost:9000/api/v1/journals/entries');
        if (response.ok) {
          const entries = await response.json();
          setJournalEntries(entries);
        }
      } catch (err) {
        console.error('Failed to load journal entries:', err);
      }
    };

    const loadGeneralLedger = async () => {
      try {
        const response = await fetch('http://localhost:9000/api/v1/journals/general-ledger');
        if (response.ok) {
          const ledger = await response.json();
          setGeneralLedger(ledger);
        }
      } catch (err) {
        console.error('Failed to load general ledger:', err);
      }
    };

    loadJournalEntries();
    loadGeneralLedger();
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
    journalEntries,
    createJournalEntry,
    postJournalEntry,
    getJournalEntry,
    validateJournalEntry,
    generalLedger,
    getAccountLedger,
    getTrialBalance,
    loading,
    error
  };

  return (
    <IntegratedAccountingContext.Provider value={value}>
      {children}
    </IntegratedAccountingContext.Provider>
  );
};