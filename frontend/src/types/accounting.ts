// Double-Entry Bookkeeping Types

export interface JournalEntryLine {
  id: string;
  account_code: string;
  account_name: string;
  description: string;
  debit_amount: number;
  credit_amount: number;
}

export interface JournalEntry {
  id: string;
  entry_number: string;
  entry_date: string;
  description: string;
  reference: string;
  lines: JournalEntryLine[];
  status: 'draft' | 'posted' | 'cancelled';
  posted_date?: string;
  posted_by?: string;
  created_date: string;
  created_by: string;
  total_debits: number;
  total_credits: number;
  is_balanced: boolean;
}

export interface GeneralLedgerEntry {
  id: string;
  account_code: string;
  journal_entry_id: string;
  entry_date: string;
  description: string;
  debit_amount: number;
  credit_amount: number;
  running_balance: number;
  posted_date: string;
}

export interface TrialBalanceEntry {
  account_code: string;
  account_name: string;
  account_type: string;
  opening_balance_dr: number;
  opening_balance_cr: number;
  period_debits: number;
  period_credits: number;
  closing_balance_dr: number;
  closing_balance_cr: number;
}

export interface AccountBalance {
  account_code: string;
  debit_balance: number;
  credit_balance: number;
  net_balance: number;
  last_updated: string;
}

export interface ValidationResult {
  is_valid: boolean;
  errors: string[];
  warnings: string[];
}