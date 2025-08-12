'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  Alert,
  LinearProgress,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Snackbar,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  IconButton
} from '@mui/material'
import {
  Business,
  People,
  Assessment,
  Add,
  Edit,
  Delete,
  Save,
  Cancel,
  TrendingUp,
  Security,
  AccountBalance,
  Work,
  Analytics,
  Refresh
} from '@mui/icons-material'

interface TabPanelProps {
  children?: React.ReactNode
  index: number
  value: number
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props
  return (
    <div hidden={value !== index} {...other}>
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  )
}

interface Company {
  id: string
  name: string
  registration_number: string
  tax_id?: string
  address: string
  phone: string
  email: string
  license_number: string
  business_type: string
  created_at: string
  updated_at: string
}

interface Customer {
  id: string
  customer_code: string
  name: string
  email: string
  phone: string
  date_of_birth: string
  address: string
  registration_date: string
  kyc_status: string
  risk_rating: string
  total_premium: number
  active_policies: number
}

interface Employee {
  id: string
  employee_code: string
  name: string
  email: string
  phone: string
  position: string
  department: string
  hire_date: string
  salary: number
  status: string
  manager_id?: string
}

export default function EnterprisePage() {
  const [tabValue, setTabValue] = useState(0)
  const [loading, setLoading] = useState(false)
  const [companies, setCompanies] = useState<Company[]>([])
  const [customers, setCustomers] = useState<Customer[]>([])
  const [employees, setEmployees] = useState<Employee[]>([])
  const [openDialog, setOpenDialog] = useState(false)
  const [dialogType, setDialogType] = useState<'company' | 'customer' | 'employee'>('company')
  const [editingItem, setEditingItem] = useState<any>(null)
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' as 'success' | 'error' })

  const [formData, setFormData] = useState({
    name: '',
    registration_number: '',
    tax_id: '',
    address: '',
    phone: '',
    email: '',
    license_number: '',
    business_type: '',
    customer_code: '',
    date_of_birth: '',
    kyc_status: 'pending',
    risk_rating: 'low',
    employee_code: '',
    position: '',
    department: '',
    salary: 0,
    status: 'active'
  })

  useEffect(() => {
    fetchAllData()
  }, [])

  const fetchAllData = async () => {
    setLoading(true)
    try {
      const [companiesRes, customersRes, employeesRes] = await Promise.allSettled([
        fetch('http://localhost:9000/api/v1/parties?party_type=company', {
          headers: { 'Authorization': 'Bearer demo-token' }
        }).catch(() => null),
        fetch('http://localhost:9000/api/v1/parties?party_type=customer', {
          headers: { 'Authorization': 'Bearer demo-token' }
        }).catch(() => null),
        fetch('http://localhost:9000/api/v1/parties?party_type=employee', {
          headers: { 'Authorization': 'Bearer demo-token' }
        }).catch(() => null)
      ])

      if (companiesRes.status === 'fulfilled' && companiesRes.value?.ok) {
        const companiesData = await companiesRes.value.json()
        setCompanies(companiesData)
      }

      if (customersRes.status === 'fulfilled' && customersRes.value?.ok) {
        const customersData = await customersRes.value.json()
        setCustomers(customersData)
      }

      if (employeesRes.status === 'fulfilled' && employeesRes.value?.ok) {
        const employeesData = await employeesRes.value.json()
        setEmployees(employeesData)
      }

    } catch (error) {
      console.error('Error fetching data:', error)
      // Don't show error snackbar for initial load
    } finally {
      setLoading(false)
    }
  }

  const showSnackbar = (message: string, severity: 'success' | 'error') => {
    setSnackbar({ open: true, message, severity })
  }

  const handleOpenDialog = (type: 'company' | 'customer' | 'employee', item?: any) => {
    setDialogType(type)
    setEditingItem(item)
    if (item) {
      setFormData({ ...formData, ...item })
    } else {
      setFormData({
        name: '',
        registration_number: '',
        tax_id: '',
        address: '',
        phone: '',
        email: '',
        license_number: '',
        business_type: '',
        customer_code: '',
        date_of_birth: '',
        kyc_status: 'pending',
        risk_rating: 'low',
        employee_code: '',
        position: '',
        department: '',
        salary: 0,
        status: 'active'
      })
    }
    setOpenDialog(true)
  }

  const handleSave = async () => {
    setLoading(true)
    try {
      const endpoint = editingItem
        ? `http://localhost:9000/api/v1/parties/${editingItem.id}`
        : `http://localhost:9000/api/v1/parties`
      
      const method = editingItem ? 'PUT' : 'POST'
      
      const response = await fetch(endpoint, {
        method,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer demo-token'
        },
        body: JSON.stringify(formData)
      })

      if (response.ok) {
        showSnackbar(`${dialogType} ${editingItem ? 'updated' : 'created'} successfully!`, 'success')
        setOpenDialog(false)
        fetchAllData()
      } else {
        const error = await response.json()
        showSnackbar(error.detail || 'Operation failed', 'error')
      }
    } catch (error) {
      console.error('Error saving:', error)
      showSnackbar('Save operation failed', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (type: string, id: string) => {
    if (!confirm('Are you sure you want to delete this item?')) return
    
    setLoading(true)
    try {
      const response = await fetch(`http://localhost:9000/api/v1/parties/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': 'Bearer demo-token' }
      })

      if (response.ok) {
        showSnackbar(`${type} deleted successfully!`, 'success')
        fetchAllData()
      } else {
        showSnackbar('Delete operation failed', 'error')
      }
    } catch (error) {
      console.error('Error deleting:', error)
      showSnackbar('Delete operation failed', 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          INSURE360-GH Enterprise ERP
        </Typography>
        <Button
          variant="outlined"
          startIcon={<Refresh />}
          onClick={fetchAllData}
          disabled={loading}
        >
          Refresh Data
        </Button>
      </Box>

      {loading && <LinearProgress sx={{ mb: 2 }} />}

      <Alert severity="success" sx={{ mb: 3 }}>
        Connected to Enterprise ERP Backend (Port 9000) with SQLite Database Persistence
      </Alert>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Business sx={{ fontSize: 40, color: 'primary.main', mr: 2 }} />
                <Box>
                  <Typography variant="h4">{companies.length}</Typography>
                  <Typography variant="body2" color="textSecondary">Companies</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <People sx={{ fontSize: 40, color: 'success.main', mr: 2 }} />
                <Box>
                  <Typography variant="h4">{customers.length}</Typography>
                  <Typography variant="body2" color="textSecondary">Customers</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Work sx={{ fontSize: 40, color: 'warning.main', mr: 2 }} />
                <Box>
                  <Typography variant="h4">{employees.length}</Typography>
                  <Typography variant="body2" color="textSecondary">Employees</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Assessment sx={{ fontSize: 40, color: 'info.main', mr: 2 }} />
                <Box>
                  <Typography variant="h4">
                    {customers.reduce((sum, c) => sum + (c.total_premium || 0), 0).toLocaleString()}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">Total Premium (GHS)</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tabs */}
      <Paper sx={{ width: '100%' }}>
        <Tabs 
          value={tabValue} 
          onChange={(e, v) => setTabValue(v)}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab label="Companies" />
          <Tab label="Customers" />
          <Tab label="Employees" />
          <Tab label="Analytics" />
        </Tabs>

        {/* Companies Tab */}
        <TabPanel value={tabValue} index={0}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
            <Typography variant="h6">Company Management</Typography>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('company')}
            >
              Add Company
            </Button>
          </Box>

          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Name</TableCell>
                  <TableCell>Registration Number</TableCell>
                  <TableCell>Business Type</TableCell>
                  <TableCell>Phone</TableCell>
                  <TableCell>Email</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {companies.map((company) => (
                  <TableRow key={company.id}>
                    <TableCell>{company.name}</TableCell>
                    <TableCell>{company.registration_number}</TableCell>
                    <TableCell>
                      <Chip label={company.business_type} size="small" />
                    </TableCell>
                    <TableCell>{company.phone}</TableCell>
                    <TableCell>{company.email}</TableCell>
                    <TableCell>
                      <IconButton
                        size="small"
                        onClick={() => handleOpenDialog('company', company)}
                      >
                        <Edit />
                      </IconButton>
                      <IconButton
                        size="small"
                        color="error"
                        onClick={() => handleDelete('company', company.id)}
                      >
                        <Delete />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </TabPanel>

        {/* Customers Tab */}
        <TabPanel value={tabValue} index={1}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
            <Typography variant="h6">Customer Management</Typography>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('customer')}
            >
              Add Customer
            </Button>
          </Box>

          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Name</TableCell>
                  <TableCell>Customer Code</TableCell>
                  <TableCell>Email</TableCell>
                  <TableCell>Phone</TableCell>
                  <TableCell>KYC Status</TableCell>
                  <TableCell>Risk Rating</TableCell>
                  <TableCell>Total Premium (GHS)</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {customers.map((customer) => (
                  <TableRow key={customer.id}>
                    <TableCell>{customer.name}</TableCell>
                    <TableCell>{customer.customer_code}</TableCell>
                    <TableCell>{customer.email}</TableCell>
                    <TableCell>{customer.phone}</TableCell>
                    <TableCell>
                      <Chip 
                        label={customer.kyc_status} 
                        color={customer.kyc_status === 'verified' ? 'success' : 'warning'}
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={customer.risk_rating}
                        color={customer.risk_rating === 'low' ? 'success' : customer.risk_rating === 'medium' ? 'warning' : 'error'}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>{(customer.total_premium || 0).toLocaleString()}</TableCell>
                    <TableCell>
                      <IconButton
                        size="small"
                        onClick={() => handleOpenDialog('customer', customer)}
                      >
                        <Edit />
                      </IconButton>
                      <IconButton
                        size="small"
                        color="error"
                        onClick={() => handleDelete('customer', customer.id)}
                      >
                        <Delete />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </TabPanel>

        {/* Employees Tab */}
        <TabPanel value={tabValue} index={2}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
            <Typography variant="h6">Employee Management</Typography>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('employee')}
            >
              Add Employee
            </Button>
          </Box>

          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Name</TableCell>
                  <TableCell>Employee Code</TableCell>
                  <TableCell>Position</TableCell>
                  <TableCell>Department</TableCell>
                  <TableCell>Salary (GHS)</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {employees.map((employee) => (
                  <TableRow key={employee.id}>
                    <TableCell>{employee.name}</TableCell>
                    <TableCell>{employee.employee_code}</TableCell>
                    <TableCell>{employee.position}</TableCell>
                    <TableCell>
                      <Chip label={employee.department} size="small" />
                    </TableCell>
                    <TableCell>{(employee.salary || 0).toLocaleString()}</TableCell>
                    <TableCell>
                      <Chip 
                        label={employee.status}
                        color={employee.status === 'active' ? 'success' : 'error'}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <IconButton
                        size="small"
                        onClick={() => handleOpenDialog('employee', employee)}
                      >
                        <Edit />
                      </IconButton>
                      <IconButton
                        size="small"
                        color="error"
                        onClick={() => handleDelete('employee', employee.id)}
                      >
                        <Delete />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </TabPanel>

        {/* Analytics Tab */}
        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>Real-time Analytics</Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    <TrendingUp sx={{ mr: 1 }} />
                    Customer Analytics
                  </Typography>
                  <List>
                    <ListItem>
                      <ListItemText 
                        primary="Average Premium per Customer"
                        secondary={`GHS ${customers.length > 0 ? Math.round(customers.reduce((sum, c) => sum + (c.total_premium || 0), 0) / customers.length).toLocaleString() : 0}`}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="KYC Verified Customers"
                        secondary={`${customers.filter(c => c.kyc_status === 'verified').length} of ${customers.length}`}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="High Risk Customers"
                        secondary={`${customers.filter(c => c.risk_rating === 'high').length}`}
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
                    <Work sx={{ mr: 1 }} />
                    HR Analytics
                  </Typography>
                  <List>
                    <ListItem>
                      <ListItemText 
                        primary="Total Employee Payroll"
                        secondary={`GHS ${employees.reduce((sum, e) => sum + (e.salary || 0), 0).toLocaleString()}`}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Average Salary"
                        secondary={`GHS ${employees.length > 0 ? Math.round(employees.reduce((sum, e) => sum + (e.salary || 0), 0) / employees.length).toLocaleString() : 0}`}
                      />
                    </ListItem>
                    <ListItem>
                      <ListItemText 
                        primary="Active Employees"
                        secondary={`${employees.filter(e => e.status === 'active').length} of ${employees.length}`}
                      />
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>
      </Paper>

      {/* Dialog for Add/Edit */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>
          {editingItem ? 'Edit' : 'Add'} {dialogType.charAt(0).toUpperCase() + dialogType.slice(1)}
        </DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Name"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              />
            </Grid>
            
            {dialogType === 'company' && (
              <>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Registration Number"
                    value={formData.registration_number}
                    onChange={(e) => setFormData({ ...formData, registration_number: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Tax ID"
                    value={formData.tax_id}
                    onChange={(e) => setFormData({ ...formData, tax_id: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="License Number"
                    value={formData.license_number}
                    onChange={(e) => setFormData({ ...formData, license_number: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Business Type"
                    value={formData.business_type}
                    onChange={(e) => setFormData({ ...formData, business_type: e.target.value })}
                  />
                </Grid>
              </>
            )}

            {dialogType === 'customer' && (
              <>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Customer Code"
                    value={formData.customer_code}
                    onChange={(e) => setFormData({ ...formData, customer_code: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Date of Birth"
                    type="date"
                    value={formData.date_of_birth}
                    onChange={(e) => setFormData({ ...formData, date_of_birth: e.target.value })}
                    InputLabelProps={{ shrink: true }}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    select
                    label="KYC Status"
                    value={formData.kyc_status}
                    onChange={(e) => setFormData({ ...formData, kyc_status: e.target.value })}
                  >
                    <MenuItem value="pending">Pending</MenuItem>
                    <MenuItem value="verified">Verified</MenuItem>
                    <MenuItem value="rejected">Rejected</MenuItem>
                  </TextField>
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    select
                    label="Risk Rating"
                    value={formData.risk_rating}
                    onChange={(e) => setFormData({ ...formData, risk_rating: e.target.value })}
                  >
                    <MenuItem value="low">Low</MenuItem>
                    <MenuItem value="medium">Medium</MenuItem>
                    <MenuItem value="high">High</MenuItem>
                  </TextField>
                </Grid>
              </>
            )}

            {dialogType === 'employee' && (
              <>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Employee Code"
                    value={formData.employee_code}
                    onChange={(e) => setFormData({ ...formData, employee_code: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Position"
                    value={formData.position}
                    onChange={(e) => setFormData({ ...formData, position: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Department"
                    value={formData.department}
                    onChange={(e) => setFormData({ ...formData, department: e.target.value })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Salary"
                    type="number"
                    value={formData.salary}
                    onChange={(e) => setFormData({ ...formData, salary: parseFloat(e.target.value) || 0 })}
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    select
                    label="Status"
                    value={formData.status}
                    onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                  >
                    <MenuItem value="active">Active</MenuItem>
                    <MenuItem value="inactive">Inactive</MenuItem>
                  </TextField>
                </Grid>
              </>
            )}

            <Grid item xs={12}>
              <TextField
                fullWidth
                multiline
                rows={3}
                label="Address"
                value={formData.address}
                onChange={(e) => setFormData({ ...formData, address: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Phone"
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)} startIcon={<Cancel />}>
            Cancel
          </Button>
          <Button onClick={handleSave} variant="contained" startIcon={<Save />} disabled={loading}>
            {editingItem ? 'Update' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Snackbar */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        message={snackbar.message}
      />
    </Box>
  )
}