'use client'

import React, { useState, useEffect } from 'react';
import { 
  Container, Paper, Typography, Box, Button, Grid, Alert, 
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Chip, LinearProgress, Card, CardContent, CardActions, Divider,
  List, ListItem, ListItemText, ListItemIcon, IconButton
} from '@mui/material';
import { 
  CheckCircle, Error, Warning, PlayArrow, Refresh, 
  AccountBalance, Delete, Edit, Add, Assessment
} from '@mui/icons-material';
import { AccountingProvider, useAccounting } from '@/contexts/AccountingContext';

interface TestResult {
  testName: string;
  status: 'pending' | 'running' | 'passed' | 'failed';
  message: string;
  details?: any;
}

function AccountingTestSuite() {
  const { 
    accounts, 
    createAccount, 
    updateAccount, 
    deleteAccount,
    getAccountByCode,
    loading,
    error
  } = useAccounting();
  
  const [testResults, setTestResults] = useState<TestResult[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [testAccountCodes, setTestAccountCodes] = useState<string[]>([]);

  // Test Cases
  const runTests = async () => {
    setIsRunning(true);
    setTestResults([]);
    const results: TestResult[] = [];
    const createdAccounts: string[] = [];

    // Test 1: Create Asset Account
    results.push({ 
      testName: 'Create Asset Account', 
      status: 'running', 
      message: 'Creating test asset account...' 
    });
    setTestResults([...results]);

    try {
      const assetAccount = {
        account_code: 'TEST1001',
        account_name: 'Test Cash Account',
        account_type: 'Asset' as const,
        parent_account: '1100',
        description: 'Test asset account for automated testing',
        ifrs17_category: '',
        is_control_account: false,
        is_active: true,
        normal_balance: 'Debit' as const,
        balance: 10000,
        opening_balance_dr: 10000,
        opening_balance_cr: 0,
        period_debits: 0,
        period_credits: 0,
        closing_balance_dr: 10000,
        closing_balance_cr: 0
      };

      const success = await createAccount(assetAccount);
      if (success) {
        createdAccounts.push('TEST1001');
        results[results.length - 1] = {
          testName: 'Create Asset Account',
          status: 'passed',
          message: 'Successfully created asset account TEST1001',
          details: assetAccount
        };
      } else {
        throw new Error('Failed to create asset account');
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Create Asset Account',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);
    await delay(500);

    // Test 2: Create Liability Account
    results.push({ 
      testName: 'Create Liability Account', 
      status: 'running', 
      message: 'Creating test liability account...' 
    });
    setTestResults([...results]);

    try {
      const liabilityAccount = {
        account_code: 'TEST2001',
        account_name: 'Test Payable Account',
        account_type: 'Liability' as const,
        parent_account: '2200',
        description: 'Test liability account for automated testing',
        ifrs17_category: '',
        is_control_account: false,
        is_active: true,
        normal_balance: 'Credit' as const,
        balance: 5000,
        opening_balance_dr: 0,
        opening_balance_cr: 5000,
        period_debits: 0,
        period_credits: 0,
        closing_balance_dr: 0,
        closing_balance_cr: 5000
      };

      const success = await createAccount(liabilityAccount);
      if (success) {
        createdAccounts.push('TEST2001');
        results[results.length - 1] = {
          testName: 'Create Liability Account',
          status: 'passed',
          message: 'Successfully created liability account TEST2001',
          details: liabilityAccount
        };
      } else {
        throw new Error('Failed to create liability account');
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Create Liability Account',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);
    await delay(500);

    // Test 3: Create Revenue Account
    results.push({ 
      testName: 'Create Revenue Account', 
      status: 'running', 
      message: 'Creating test revenue account...' 
    });
    setTestResults([...results]);

    try {
      const revenueAccount = {
        account_code: 'TEST4001',
        account_name: 'Test Service Revenue',
        account_type: 'Revenue' as const,
        parent_account: '4000',
        description: 'Test revenue account for automated testing',
        ifrs17_category: 'Insurance_Revenue',
        is_control_account: false,
        is_active: true,
        normal_balance: 'Credit' as const,
        balance: 15000,
        opening_balance_dr: 0,
        opening_balance_cr: 15000,
        period_debits: 0,
        period_credits: 15000,
        closing_balance_dr: 0,
        closing_balance_cr: 15000
      };

      const success = await createAccount(revenueAccount);
      if (success) {
        createdAccounts.push('TEST4001');
        results[results.length - 1] = {
          testName: 'Create Revenue Account',
          status: 'passed',
          message: 'Successfully created revenue account TEST4001 with IFRS17 category',
          details: revenueAccount
        };
      } else {
        throw new Error('Failed to create revenue account');
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Create Revenue Account',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);
    await delay(500);

    // Test 4: Verify Accounts in Context
    results.push({ 
      testName: 'Verify Accounts in Context', 
      status: 'running', 
      message: 'Checking if accounts exist in context...' 
    });
    setTestResults([...results]);

    try {
      const test1 = getAccountByCode('TEST1001');
      const test2 = getAccountByCode('TEST2001');
      const test3 = getAccountByCode('TEST4001');

      if (test1 && test2 && test3) {
        results[results.length - 1] = {
          testName: 'Verify Accounts in Context',
          status: 'passed',
          message: 'All test accounts found in context',
          details: { 
            foundAccounts: [test1.account_code, test2.account_code, test3.account_code]
          }
        };
      } else {
        throw new Error('Some accounts not found in context');
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Verify Accounts in Context',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);
    await delay(500);

    // Test 5: Verify Trial Balance Fields
    results.push({ 
      testName: 'Verify Trial Balance Fields', 
      status: 'running', 
      message: 'Checking Trial Balance initialization...' 
    });
    setTestResults([...results]);

    try {
      const assetAcc = getAccountByCode('TEST1001');
      const liabilityAcc = getAccountByCode('TEST2001');
      
      const errors = [];
      
      if (assetAcc) {
        if (assetAcc.opening_balance_dr !== 10000) errors.push('Asset Dr balance incorrect');
        if (assetAcc.opening_balance_cr !== 0) errors.push('Asset Cr balance should be 0');
        if (assetAcc.normal_balance !== 'Debit') errors.push('Asset normal balance should be Debit');
      }
      
      if (liabilityAcc) {
        if (liabilityAcc.opening_balance_cr !== 5000) errors.push('Liability Cr balance incorrect');
        if (liabilityAcc.opening_balance_dr !== 0) errors.push('Liability Dr balance should be 0');
        if (liabilityAcc.normal_balance !== 'Credit') errors.push('Liability normal balance should be Credit');
      }

      if (errors.length === 0) {
        results[results.length - 1] = {
          testName: 'Verify Trial Balance Fields',
          status: 'passed',
          message: 'Trial Balance fields correctly initialized',
          details: { 
            asset: { dr: assetAcc?.opening_balance_dr, cr: assetAcc?.opening_balance_cr },
            liability: { dr: liabilityAcc?.opening_balance_dr, cr: liabilityAcc?.opening_balance_cr }
          }
        };
      } else {
        throw new Error(errors.join(', '));
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Verify Trial Balance Fields',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);
    await delay(500);

    // Test 6: Update Account
    results.push({ 
      testName: 'Update Account Balance', 
      status: 'running', 
      message: 'Updating account balance...' 
    });
    setTestResults([...results]);

    try {
      const updates = {
        balance: 20000,
        opening_balance_dr: 20000,
        closing_balance_dr: 20000,
        description: 'Updated test account'
      };

      const success = await updateAccount('TEST1001', updates);
      if (success) {
        const updated = getAccountByCode('TEST1001');
        if (updated && updated.balance === 20000) {
          results[results.length - 1] = {
            testName: 'Update Account Balance',
            status: 'passed',
            message: 'Successfully updated account balance to 20000',
            details: updates
          };
        } else {
          throw new Error('Update not reflected in context');
        }
      } else {
        throw new Error('Failed to update account');
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Update Account Balance',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);
    await delay(500);

    // Test 7: Duplicate Account Prevention
    results.push({ 
      testName: 'Duplicate Account Prevention', 
      status: 'running', 
      message: 'Testing duplicate account code prevention...' 
    });
    setTestResults([...results]);

    try {
      const duplicateAccount = {
        account_code: 'TEST1001', // Same code as first test
        account_name: 'Duplicate Account',
        account_type: 'Asset' as const,
        parent_account: '',
        description: 'This should fail',
        ifrs17_category: '',
        is_control_account: false,
        is_active: true,
        normal_balance: 'Debit' as const,
        balance: 0
      };

      const success = await createAccount(duplicateAccount);
      if (!success) {
        results[results.length - 1] = {
          testName: 'Duplicate Account Prevention',
          status: 'passed',
          message: 'System correctly prevented duplicate account code',
          details: { preventedCode: 'TEST1001' }
        };
      } else {
        throw new Error('System allowed duplicate account code!');
      }
    } catch (err: any) {
      if (err?.message?.includes('allowed duplicate')) {
        results[results.length - 1] = {
          testName: 'Duplicate Account Prevention',
          status: 'failed',
          message: err.message
        };
      } else {
        results[results.length - 1] = {
          testName: 'Duplicate Account Prevention',
          status: 'passed',
          message: 'System correctly prevented duplicate account code'
        };
      }
    }
    setTestResults([...results]);
    await delay(500);

    // Test 8: Delete Account
    results.push({ 
      testName: 'Delete Account', 
      status: 'running', 
      message: 'Testing account deletion...' 
    });
    setTestResults([...results]);

    try {
      const success = await deleteAccount('TEST4001');
      if (success) {
        const deleted = getAccountByCode('TEST4001');
        if (!deleted) {
          results[results.length - 1] = {
            testName: 'Delete Account',
            status: 'passed',
            message: 'Successfully deleted account TEST4001',
            details: { deletedCode: 'TEST4001' }
          };
          // Remove from cleanup list
          const index = createdAccounts.indexOf('TEST4001');
          if (index > -1) createdAccounts.splice(index, 1);
        } else {
          throw new Error('Account still exists after deletion');
        }
      } else {
        throw new Error('Failed to delete account');
      }
    } catch (err: any) {
      results[results.length - 1] = {
        testName: 'Delete Account',
        status: 'failed',
        message: err?.message || 'Unknown error'
      };
    }
    setTestResults([...results]);

    // Store created accounts for cleanup
    setTestAccountCodes(createdAccounts);
    setIsRunning(false);

    // Summary
    const passed = results.filter(r => r.status === 'passed').length;
    const failed = results.filter(r => r.status === 'failed').length;
    
    results.push({
      testName: 'Test Summary',
      status: failed === 0 ? 'passed' : 'failed',
      message: `Tests Complete: ${passed} passed, ${failed} failed out of ${results.length - 1} tests`,
      details: { passed, failed, total: results.length - 1 }
    });
    setTestResults([...results]);
  };

  const cleanupTestAccounts = async () => {
    setIsRunning(true);
    for (const code of testAccountCodes) {
      try {
        await deleteAccount(code);
      } catch (err) {
        console.error(`Failed to cleanup account ${code}:`, err);
      }
    }
    setTestAccountCodes([]);
    setTestResults([]);
    setIsRunning(false);
  };

  const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed': return <CheckCircle color="success" />;
      case 'failed': return <Error color="error" />;
      case 'running': return <LinearProgress sx={{ width: 20 }} />;
      default: return <Warning color="warning" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'passed': return 'success';
      case 'failed': return 'error';
      case 'running': return 'warning';
      default: return 'default';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        Chart of Accounts & Trial Balance Integration Test Suite
      </Typography>
      
      <Paper sx={{ p: 3, mb: 3 }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6">
            Automated Testing
          </Typography>
          <Box>
            {testAccountCodes.length > 0 && (
              <Button
                variant="outlined"
                color="warning"
                startIcon={<Delete />}
                onClick={cleanupTestAccounts}
                disabled={isRunning}
                sx={{ mr: 2 }}
              >
                Cleanup Test Accounts ({testAccountCodes.length})
              </Button>
            )}
            <Button
              variant="contained"
              color="primary"
              startIcon={<PlayArrow />}
              onClick={runTests}
              disabled={isRunning}
            >
              {isRunning ? 'Running Tests...' : 'Run All Tests'}
            </Button>
          </Box>
        </Box>

        <Alert severity="info" sx={{ mb: 2 }}>
          This test suite will:
          <ul style={{ margin: '8px 0', paddingLeft: '20px' }}>
            <li>Create test accounts in Chart of Accounts</li>
            <li>Verify they appear in Trial Balance with correct initialization</li>
            <li>Test update functionality</li>
            <li>Test duplicate prevention</li>
            <li>Test deletion</li>
            <li>Verify all CRUD operations work correctly</li>
          </ul>
        </Alert>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            Context Error: {error}
          </Alert>
        )}

        {testResults.length > 0 && (
          <TableContainer component={Paper} variant="outlined">
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell width="40">Status</TableCell>
                  <TableCell>Test Name</TableCell>
                  <TableCell>Message</TableCell>
                  <TableCell>Details</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {testResults.map((result, index) => (
                  <TableRow 
                    key={index}
                    sx={{ 
                      backgroundColor: result.testName === 'Test Summary' ? 'action.hover' : 'inherit',
                      fontWeight: result.testName === 'Test Summary' ? 'bold' : 'normal'
                    }}
                  >
                    <TableCell>{getStatusIcon(result.status)}</TableCell>
                    <TableCell>
                      <Typography variant="body2" fontWeight={result.testName === 'Test Summary' ? 'bold' : 'normal'}>
                        {result.testName}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={result.message} 
                        size="small" 
                        color={getStatusColor(result.status) as any}
                        variant={result.status === 'passed' ? 'filled' : 'outlined'}
                      />
                    </TableCell>
                    <TableCell>
                      {result.details && (
                        <Typography variant="caption" component="pre">
                          {JSON.stringify(result.details, null, 2)}
                        </Typography>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </Paper>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <AccountBalance sx={{ mr: 1 }} />
                Current Account Statistics
              </Typography>
              <Divider sx={{ my: 2 }} />
              <List dense>
                <ListItem>
                  <ListItemText 
                    primary="Total Accounts" 
                    secondary={accounts.length}
                  />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="Test Accounts Created" 
                    secondary={testAccountCodes.length}
                  />
                </ListItem>
                <ListItem>
                  <ListItemText 
                    primary="Loading State" 
                    secondary={loading ? 'Loading...' : 'Ready'}
                  />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Assessment sx={{ mr: 1 }} />
                Test Coverage
              </Typography>
              <Divider sx={{ my: 2 }} />
              <List dense>
                <ListItem>
                  <ListItemIcon><CheckCircle color="success" /></ListItemIcon>
                  <ListItemText primary="Account Creation (Asset, Liability, Revenue)" />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircle color="success" /></ListItemIcon>
                  <ListItemText primary="Trial Balance Auto-initialization" />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircle color="success" /></ListItemIcon>
                  <ListItemText primary="Account Updates" />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircle color="success" /></ListItemIcon>
                  <ListItemText primary="Duplicate Prevention" />
                </ListItem>
                <ListItem>
                  <ListItemIcon><CheckCircle color="success" /></ListItemIcon>
                  <ListItemText primary="Account Deletion" />
                </ListItem>
              </List>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
}

export default function TestAccountingPage() {
  return (
    <AccountingProvider>
      <AccountingTestSuite />
    </AccountingProvider>
  );
}