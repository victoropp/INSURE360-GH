import React from 'react'
import { 
  Card, 
  CardContent, 
  CardHeader, 
  List, 
  ListItem, 
  ListItemText,
  ListItemAvatar,
  Avatar,
  Typography,
  Chip
} from '@mui/material'
import { 
  Policy, 
  Payment, 
  Assignment,
  PersonAdd 
} from '@mui/icons-material'

const activities = [
  {
    id: 1,
    type: 'policy',
    title: 'New Policy Created',
    description: 'Motor insurance policy POL-2024-003',
    time: '5 minutes ago',
    icon: Policy,
    color: '#4caf50'
  },
  {
    id: 2,
    type: 'claim',
    title: 'Claim Approved',
    description: 'Claim CLM-2024-002 approved for GHS 3,000',
    time: '1 hour ago',
    icon: Assignment,
    color: '#2196f3'
  },
  {
    id: 3,
    type: 'payment',
    title: 'Premium Payment Received',
    description: 'GHS 1,500 from John Doe',
    time: '2 hours ago',
    icon: Payment,
    color: '#ff9800'
  },
  {
    id: 4,
    type: 'customer',
    title: 'New Customer Registered',
    description: 'Sarah Johnson joined',
    time: '3 hours ago',
    icon: PersonAdd,
    color: '#9c27b0'
  }
]

export const RecentActivities: React.FC = () => {
  return (
    <Card>
      <CardHeader title="Recent Activities" />
      <CardContent>
        <List>
          {activities.map((activity) => {
            const IconComponent = activity.icon
            return (
              <ListItem key={activity.id} alignItems="flex-start">
                <ListItemAvatar>
                  <Avatar sx={{ bgcolor: activity.color }}>
                    <IconComponent />
                  </Avatar>
                </ListItemAvatar>
                <ListItemText
                  primary={activity.title}
                  secondary={
                    <>
                      <Typography
                        component="span"
                        variant="body2"
                        color="text.primary"
                      >
                        {activity.description}
                      </Typography>
                      {' — '}
                      {activity.time}
                    </>
                  }
                />
              </ListItem>
            )
          })}
        </List>
      </CardContent>
    </Card>
  )
}