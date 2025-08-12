'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Grid,
  Chip,
  Alert
} from '@mui/material'
import {
  Add,
  CheckCircle,
  Cancel,
  Visibility,
  AttachMoney
} from '@mui/icons-material'

interface Claim {
  id: string
  claim_number: string
  policy_id: string
  claim_amount: number
  claim_date: string
  description: string
  status: string
  created_at: string
}

export default function ClaimsPage() {
  const [claims, setClaims] = useState<Claim[]>([])
  const [openDialog, setOpenDialog] = useState(false)
  const [newClaim, setNewClaim] = useState({
    claim_number: `CLM-${Date.now()}`,
    policy_id: '',
    claim_amount: 0,
    claim_date: new Date().toISOString().split('T')[0],
    description: ''
  })
  const [alert, setAlert] = useState<{ show: boolean; message: string; type: 'success' | 'error' }>({
    show: false,
    message: '',
    type: 'success'
  })

  useEffect(() => {
    fetchClaims()
  }, [])

  const fetchClaims = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/claims')
      const data = await response.json()
      setClaims(data)
    } catch (error) {
      console.error('Error fetching claims:', error)
    }
  }

  const handleCreateClaim = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/claims', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newClaim)
      })
      
      if (response.ok) {
        setOpenDialog(false)
        fetchClaims()
        setAlert({ show: true, message: 'Claim created successfully', type: 'success' })
        // Reset form
        setNewClaim({
          claim_number: `CLM-${Date.now()}`,
          policy_id: '',
          claim_amount: 0,
          claim_date: new Date().toISOString().split('T')[0],
          description: ''
        })
      }
    } catch (error) {
      console.error('Error creating claim:', error)
      setAlert({ show: true, message: 'Error creating claim', type: 'error' })
    }
  }

  const handleApproveClaim = async (claimId: string) => {
    try {
      const response = await fetch(`http://localhost:9000/api/v1/claims/${claimId}/approve`, {
        method: 'PUT'
      })
      
      if (response.ok) {
        fetchClaims()
        setAlert({ show: true, message: 'Claim approved successfully', type: 'success' })
      }
    } catch (error) {
      console.error('Error approving claim:', error)
      setAlert({ show: true, message: 'Error approving claim', type: 'error' })
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'approved': return 'success'
      case 'rejected': return 'error'
      case 'pending': return 'warning'
      case 'processing': return 'info'
      default: return 'default'
    }
  }

  const totalClaims = claims.reduce((sum, claim) => sum + claim.claim_amount, 0)
  const pendingClaims = claims.filter(c => c.status === 'pending')
  const approvedClaims = claims.filter(c => c.status === 'approved')

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1">
          Claims Management
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setOpenDialog(true)}
        >
          New Claim
        </Button>
      </Box>

      {alert.show && (
        <Alert 
          severity={alert.type} 
          onClose={() => setAlert({ ...alert, show: false })}
          sx={{ mb: 2 }}
        >
          {alert.message}
        </Alert>
      )}

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Claims
              </Typography>
              <Typography variant="h4">
                {claims.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Pending Claims
              </Typography>
              <Typography variant="h4" color="warning.main">
                {pendingClaims.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Approved Claims
              </Typography>
              <Typography variant="h4" color="success.main">
                {approvedClaims.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Claim Amount
              </Typography>
              <Typography variant="h4">
                GHS {totalClaims.toLocaleString()}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Claims Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Claim Number</TableCell>
              <TableCell>Policy ID</TableCell>
              <TableCell align="right">Claim Amount</TableCell>
              <TableCell>Claim Date</TableCell>
              <TableCell>Description</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {claims.map((claim) => (
              <TableRow key={claim.id}>
                <TableCell>{claim.claim_number}</TableCell>
                <TableCell>{claim.policy_id.slice(0, 8)}...</TableCell>
                <TableCell align="right">GHS {claim.claim_amount.toLocaleString()}</TableCell>
                <TableCell>{new Date(claim.claim_date).toLocaleDateString()}</TableCell>
                <TableCell>{claim.description}</TableCell>
                <TableCell>
                  <Chip 
                    label={claim.status} 
                    color={getStatusColor(claim.status) as any}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <IconButton size="small" color="primary">
                    <Visibility />
                  </IconButton>
                  {claim.status === 'pending' && (
                    <>
                      <IconButton 
                        size="small" 
                        color="success"
                        onClick={() => handleApproveClaim(claim.id)}
                      >
                        <CheckCircle />
                      </IconButton>
                      <IconButton size="small" color="error">
                        <Cancel />
                      </IconButton>
                    </>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Create Claim Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>File New Claim</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Claim Number"
                value={newClaim.claim_number}
                disabled
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Policy ID"
                value={newClaim.policy_id}
                onChange={(e) => setNewClaim({ ...newClaim, policy_id: e.target.value })}
                helperText="Enter the policy ID for this claim"
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="Claim Amount"
                type="number"
                value={newClaim.claim_amount}
                onChange={(e) => setNewClaim({ ...newClaim, claim_amount: parseFloat(e.target.value) })}
                InputProps={{
                  startAdornment: 'GHS'
                }}
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="Claim Date"
                type="date"
                value={newClaim.claim_date}
                onChange={(e) => setNewClaim({ ...newClaim, claim_date: e.target.value })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                multiline
                rows={4}
                label="Description"
                value={newClaim.description}
                onChange={(e) => setNewClaim({ ...newClaim, description: e.target.value })}
                helperText="Provide details about the claim"
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={handleCreateClaim} variant="contained">File Claim</Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}