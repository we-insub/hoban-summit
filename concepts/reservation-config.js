// Public anon key only. Server secrets and Slack webhooks never belong here.
window.RESERVATION_CONFIG = Object.assign(window.RESERVATION_CONFIG || {}, {
  "url": "https://zivveabkhokznlnegpgo.supabase.co/functions/v1/hoban-summit-reservation",
  "anonKey": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InppdnZlYWJraG9rem5sbmVncGdvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODg5ODI2NTUsImV4cCI6MjEwNDU1ODY1NX0.6r94MFtlej0qmJerBefjJf9NHLFxNXMzlYsa0tsJcIQ",
  "previewMode": false
});
