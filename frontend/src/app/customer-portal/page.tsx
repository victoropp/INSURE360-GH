'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  Avatar,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  ListItemAvatar,
  Chip,
  LinearProgress,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Badge,
  Alert,
  Paper,
  Fab,
  Slide,
  Zoom,
  Tooltip,
  SpeedDial,
  SpeedDialAction,
  SpeedDialIcon
} from '@mui/material'
import {
  AccountCircle,
  Policy,
  Payment,
  Assignment,
  Notifications,
  Security,
  Phone,
  Chat,
  CameraAlt,
  Fingerprint,
  QrCode,
  SmartToy,
  TrendingUp,
  Star,
  CardGiftcard,
  MonetizationOn,
  MobileFriendly,
  NearMe,
  AccountBalance,
  Help,
  Settings,
  CloudUpload
} from '@mui/icons-material'

export default function CustomerPortalPage() {
  const [customerData, setCustomerData] = useState<any>(null)
  const [chatOpen, setChatOpen] = useState(false)
  const [chatMessages, setChatMessages] = useState<any[]>([])
  const [chatInput, setChatInput] = useState('')
  const [biometricAuth, setBiometricAuth] = useState(false)
  const [notifications, setNotifications] = useState(5)
  const [rewardsPoints, setRewardsPoints] = useState(2350)

  useEffect(() => {
    fetchCustomerData()
    simulateBiometricAuth()
  }, [])

  const fetchCustomerData = async () => {
    try {
      // Use mock data for demo
      setCustomerData({
        customer: {
          name: "Sarah Johnson",
          email: "sarah.johnson@example.com",
          phone: "+233 24 123 4567",
          id_number: "GHA-123456789",
          customer_code: "CUST10001",
          biometric_enrolled: true,
          preferred_language: "en",
          digital_id: "GHA-DIG-1234"
        },
        policies: [
          {
            policy_number: "POL-2024-1001",
            type: "Comprehensive Motor",
            status: "active",
            premium: 2500,
            next_payment: "2024-04-15",
            coverage: "GHS 75,000"
          },
          {
            policy_number: "POL-2024-1002", 
            type: "Health Insurance",
            status: "active",
            premium: 1800,
            next_payment: "2024-04-20",
            coverage: "GHS 50,000"
          }
        ],
        claims: [
          {
            claim_number: "CLM-2024-2001",
            status: "processing",
            amount: 15000,
            date: "2024-03-15",
            type: "Motor Accident"
          }
        ]
      })
    } catch (error) {
      console.error('Error fetching customer data:', error)
    }
  }

  const simulateBiometricAuth = () => {
    setTimeout(() => setBiometricAuth(true), 2000)
  }

  const handleChatSend = async () => {
    if (!chatInput.trim()) return
    
    const userMessage = { type: 'user', message: chatInput, timestamp: new Date() }
    setChatMessages(prev => [...prev, userMessage])
    
    try {
      const response = await fetch('http://localhost:9000/api/v1/customer/ai-assistant', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customer_id: 'demo-customer-123',
          query: chatInput,
          language: 'en'
        })
      })
      const aiResponse = await response.json()
      
      const botMessage = { 
        type: 'bot', 
        message: aiResponse.response, 
        timestamp: new Date(),
        actions: aiResponse.suggested_actions
      }
      setChatMessages(prev => [...prev, botMessage])
    } catch (error) {
      const errorMessage = { 
        type: 'bot', 
        message: "I'm sorry, I'm having trouble connecting right now. Please try again later.",
        timestamp: new Date()
      }
      setChatMessages(prev => [...prev, errorMessage])
    }
    
    setChatInput('')
  }

  const processPayment = async (policyNumber: string, amount: number) => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/customer/transaction', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customer_id: 'demo-customer-123',
          transaction_type: 'premium_payment',
          amount: amount,
          reference_number: `PAY-${Date.now()}`,
          payment_method: 'mobile_money',
          details: { policy_number: policyNumber }
        })
      })
      const result = await response.json()
      
      if (result.status === 'success') {
        setRewardsPoints(prev => prev + result.rewards_earned)
        alert(`Payment successful! You earned ${result.rewards_earned} reward points.`)
      }
    } catch (error) {
      console.error('Payment error:', error)
      alert('Payment failed. Please try again.')
    }
  }

  const speedDialActions = [
    { icon: <Chat />, name: 'AI Chat Assistant', action: () => setChatOpen(true) },
    { icon: <Assignment />, name: 'File Claim', action: () => {} },
    { icon: <Payment />, name: 'Make Payment', action: () => {} },
    { icon: <Phone />, name: 'Call Support', action: () => {} },
  ]

  if (!biometricAuth) {
    return (
      <Box sx={{ 
        display: 'flex', 
        flexDirection: 'column', 
        alignItems: 'center', 
        justifyContent: 'center',
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
      }}>
        <Card sx={{ p: 4, textAlign: 'center', maxWidth: 400 }}>
          <Fingerprint sx={{ fontSize: 80, color: 'primary.main', mb: 2 }} />
          <Typography variant="h5" gutterBottom>
            Biometric Authentication
          </Typography>
          <Typography color="textSecondary" sx={{ mb: 3 }}>
            Verifying your identity using Ghana Card biometric data...
          </Typography>
          <LinearProgress sx={{ mb: 2 }} />
          <Typography variant="body2" color="success.main">
            ✓ Fingerprint verified | ✓ Face ID matched
          </Typography>
        </Card>
      </Box>
    )
  }

  return (
    <Box sx={{ flexGrow: 1, background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)', minHeight: '100vh', p: 3 }}>
      {/* Welcome Header */}
      <Slide direction="down" in={true} timeout={1000}>
        <Card sx={{ mb: 3, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
          <CardContent>
            <Grid container alignItems="center" spacing={2}>
              <Grid item>
                <Avatar sx={{ width: 80, height: 80, bgcolor: 'white', color: 'primary.main' }}>
                  <AccountCircle sx={{ fontSize: 60 }} />
                </Avatar>
              </Grid>
              <Grid item xs>
                <Typography variant="h4" gutterBottom>
                  Welcome back, {customerData?.customer?.name}! 👋
                </Typography>
                <Typography variant="body1" sx={{ opacity: 0.9 }}>
                  Your digital insurance assistant is ready to help
                </Typography>
                <Box sx={{ display: 'flex', gap: 1, mt: 1 }}>
                  <Chip icon={<Security />} label="Verified Account" color="success" variant="filled" />
                  <Chip icon={<Star />} label={`${rewardsPoints} Points`} sx={{ bgcolor: 'gold', color: 'black' }} />
                  <Badge badgeContent={notifications} color="error">
                    <Chip icon={<Notifications />} label="Notifications" variant="filled" />
                  </Badge>
                </Box>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      </Slide>

      {/* Quick Actions */}
      <Zoom in={true} timeout={1500}>
        <Grid container spacing={2} sx={{ mb: 3 }}>
          {[
            { icon: <Payment />, title: "Quick Pay", desc: "Pay premium instantly", color: "#4caf50" },
            { icon: <QrCode />, title: "QR Payment", desc: "Scan & pay with mobile money", color: "#ff9800" },
            { icon: <Assignment />, title: "File Claim", desc: "Report incident & upload photos", color: "#2196f3" },
            { icon: <CameraAlt />, title: "Document Scan", desc: "AI-powered document capture", color: "#9c27b0" },
            { icon: <SmartToy />, title: "AI Assistant", desc: "24/7 intelligent support", color: "#f44336" },
            { icon: <NearMe />, title: "Find Agent", desc: "Locate nearest office", color: "#607d8b" }
          ].map((action, index) => (
            <Grid item xs={6} md={2} key={index}>
              <Card 
                sx={{ 
                  cursor: 'pointer', 
                  transition: 'all 0.3s ease',
                  '&:hover': { 
                    transform: 'translateY(-5px)', 
                    boxShadow: 6,
                    '& .action-icon': { transform: 'scale(1.1)' }
                  }
                }}
                onClick={() => action.title === 'AI Assistant' && setChatOpen(true)}
              >
                <CardContent sx={{ textAlign: 'center', p: 2 }}>
                  <Box 
                    className="action-icon"
                    sx={{ 
                      bgcolor: action.color, 
                      color: 'white', 
                      borderRadius: '50%', 
                      p: 1, 
                      display: 'inline-flex',
                      mb: 1,
                      transition: 'transform 0.3s ease'
                    }}
                  >
                    {action.icon}
                  </Box>
                  <Typography variant="subtitle2" fontWeight="bold">
                    {action.title}
                  </Typography>
                  <Typography variant="caption" color="textSecondary">
                    {action.desc}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </Zoom>

      {/* Main Content */}
      <Grid container spacing={3}>
        {/* Policies Section */}
        <Grid item xs={12} md={8}>
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🛡️ Your Active Policies
              </Typography>
              
              {customerData?.policies?.map((policy: any) => (
                <Card key={policy.policy_number} variant="outlined" sx={{ mb: 2 }}>
                  <CardContent>
                    <Grid container spacing={2} alignItems="center">
                      <Grid item xs={12} md={4}>
                        <Typography variant="h6">{policy.type}</Typography>
                        <Typography variant="body2" color="textSecondary">
                          {policy.policy_number}
                        </Typography>
                        <Chip 
                          label={policy.status} 
                          color="success" 
                          size="small"
                          sx={{ mt: 1 }}
                        />
                      </Grid>
                      
                      <Grid item xs={12} md={4}>
                        <Typography variant="body2" color="textSecondary">Coverage</Typography>
                        <Typography variant="h6" color="primary">{policy.coverage}</Typography>
                        
                        <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>Next Payment</Typography>
                        <Typography variant="body2">{policy.next_payment}</Typography>
                      </Grid>
                      
                      <Grid item xs={12} md={4}>
                        <Typography variant="h5" color="primary">
                          GHS {policy.premium}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">Monthly Premium</Typography>
                        
                        <Button 
                          variant="contained" 
                          size="small"
                          startIcon={<MobileFriendly />}
                          sx={{ mt: 1 }}
                          onClick={() => processPayment(policy.policy_number, policy.premium)}
                        >
                          Pay with MoMo
                        </Button>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>
              ))}
            </CardContent>
          </Card>

          {/* Claims Section */}
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                📋 Your Claims
              </Typography>
              
              {customerData?.claims?.map((claim: any) => (
                <Card key={claim.claim_number} variant="outlined">
                  <CardContent>
                    <Grid container spacing={2} alignItems="center">
                      <Grid item xs={12} md={6}>
                        <Typography variant="h6">{claim.type}</Typography>
                        <Typography variant="body2" color="textSecondary">
                          {claim.claim_number}
                        </Typography>
                        <Typography variant="body2" sx={{ mt: 1 }}>
                          Filed: {claim.date}
                        </Typography>
                      </Grid>
                      
                      <Grid item xs={12} md={3}>
                        <Typography variant="h5" color="primary">
                          GHS {claim.amount.toLocaleString()}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">
                          Claim Amount
                        </Typography>
                      </Grid>
                      
                      <Grid item xs={12} md={3}>
                        <Chip 
                          label={claim.status} 
                          color="warning" 
                          sx={{ mb: 1 }}
                        />
                        <Typography variant="body2" color="textSecondary">
                          Est. 3-5 business days
                        </Typography>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>
              ))}
              
              <Button 
                variant="outlined" 
                startIcon={<CloudUpload />}
                sx={{ mt: 2 }}
                fullWidth
              >
                File New Claim - Upload Photos Instantly
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Sidebar */}
        <Grid item xs={12} md={4}>
          {/* Rewards & Loyalty */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🎁 Loyalty Rewards
              </Typography>
              
              <Box sx={{ textAlign: 'center', mb: 2 }}>
                <Typography variant="h3" color="primary">
                  {rewardsPoints}
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  Reward Points
                </Typography>
              </Box>

              <LinearProgress 
                variant="determinate" 
                value={75} 
                sx={{ mb: 1, height: 8, borderRadius: 4 }}
              />
              <Typography variant="body2" color="textSecondary" align="center">
                750 points to next reward tier
              </Typography>

              <List dense sx={{ mt: 2 }}>
                <ListItem>
                  <ListItemIcon><CardGiftcard /></ListItemIcon>
                  <ListItemText 
                    primary="Premium Discount" 
                    secondary="Available: 10% off"
                  />
                </ListItem>
                <ListItem>
                  <ListItemIcon><MonetizationOn /></ListItemIcon>
                  <ListItemText 
                    primary="Cashback Rewards" 
                    secondary="Earn 2% on payments"
                  />
                </ListItem>
              </List>
            </CardContent>
          </Card>

          {/* AI Insights */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🤖 AI Insights for You
              </Typography>
              
              <Alert severity="info" sx={{ mb: 2 }}>
                Based on your driving pattern, you could save 15% with our SafeDriver program!
              </Alert>
              
              <Alert severity="success" sx={{ mb: 2 }}>
                Your claim-free record earned you a 20% loyalty bonus. Well done!
              </Alert>
              
              <Button variant="outlined" size="small" fullWidth>
                View All Recommendations
              </Button>
            </CardContent>
          </Card>

          {/* Mobile Money Integration */}
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                💳 Mobile Money
              </Typography>
              
              <List dense>
                <ListItem>
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'primary.main' }}>
                      MTN
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText 
                    primary="MTN Mobile Money" 
                    secondary="**** 4567 - Linked"
                  />
                  <Chip label="Primary" color="primary" size="small" />
                </ListItem>
                
                <ListItem>
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'error.main' }}>
                      VOD
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText 
                    primary="Vodafone Cash" 
                    secondary="**** 8901 - Linked"
                  />
                </ListItem>
              </List>
              
              <Button variant="text" size="small">
                + Add Payment Method
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Floating Speed Dial */}
      <SpeedDial
        ariaLabel="Quick Actions"
        sx={{ position: 'fixed', bottom: 16, right: 16 }}
        icon={<SpeedDialIcon />}
        FabProps={{
          sx: {
            background: 'linear-gradient(45deg, #667eea 30%, #764ba2 90%)',
          }
        }}
      >
        {speedDialActions.map((action) => (
          <SpeedDialAction
            key={action.name}
            icon={action.icon}
            tooltipTitle={action.name}
            onClick={action.action}
          />
        ))}
      </SpeedDial>

      {/* AI Chat Dialog */}
      <Dialog 
        open={chatOpen} 
        onClose={() => setChatOpen(false)}
        maxWidth="sm"
        fullWidth
        PaperProps={{
          sx: {
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white'
          }
        }}
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <SmartToy sx={{ mr: 1 }} />
            AI Assistant - Akosua
            <Chip label="Online" color="success" size="small" sx={{ ml: 'auto' }} />
          </Box>
        </DialogTitle>
        
        <DialogContent>
          <Box sx={{ height: 300, overflowY: 'auto', mb: 2 }}>
            {chatMessages.length === 0 && (
              <Typography variant="body2" sx={{ textAlign: 'center', mt: 2, opacity: 0.8 }}>
                Hi! I'm Akosua, your AI insurance assistant. How can I help you today?
              </Typography>
            )}
            
            {chatMessages.map((message, index) => (
              <Box 
                key={index}
                sx={{
                  display: 'flex',
                  justifyContent: message.type === 'user' ? 'flex-end' : 'flex-start',
                  mb: 1
                }}
              >
                <Paper 
                  sx={{
                    p: 1,
                    maxWidth: '80%',
                    bgcolor: message.type === 'user' ? 'rgba(255,255,255,0.2)' : 'rgba(255,255,255,0.9)',
                    color: message.type === 'user' ? 'white' : 'black'
                  }}
                >
                  <Typography variant="body2">{message.message}</Typography>
                  {message.actions && (
                    <Box sx={{ mt: 1 }}>
                      {message.actions.map((action: any, i: number) => (
                        <Button 
                          key={i} 
                          size="small" 
                          variant="outlined" 
                          sx={{ mr: 1, mt: 0.5 }}
                        >
                          {action.action}
                        </Button>
                      ))}
                    </Box>
                  )}
                </Paper>
              </Box>
            ))}
          </Box>
          
          <TextField
            fullWidth
            placeholder="Type your question..."
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleChatSend()}
            sx={{
              '& .MuiOutlinedInput-root': {
                bgcolor: 'rgba(255,255,255,0.9)',
                '& fieldset': { borderColor: 'rgba(255,255,255,0.5)' },
              }
            }}
          />
        </DialogContent>
        
        <DialogActions>
          <Button onClick={() => setChatOpen(false)}>Close</Button>
          <Button onClick={handleChatSend} variant="contained">Send</Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}