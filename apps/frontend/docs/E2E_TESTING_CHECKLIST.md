# E2E Mobile User Flow Testing Checklist

Print this checklist for manual testing sessions.

## Test Session Info
- **Date:** _______________
- **Tester:** _______________
- **iOS Device:** _______________
- **Android Device:** _______________
- **Backend URL:** _______________

---

## Pre-Test Setup

| Check | Status |
|-------|--------|
| Backend running with migrations applied | [ ] |
| Firebase Admin SDK configured | [ ] |
| Mobile app built (`npm run generate`) | [ ] |
| Assets synced (`npm run mobile:sync`) | [ ] |
| Test user account created | [ ] |
| Xcode/Android Studio installed | [ ] |

---

## iOS Testing

### Fresh Install (Scenario 1)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| App installs without errors | [ ] | [ ] | |
| Login page loads | [ ] | [ ] | |
| No console errors | [ ] | [ ] | |

### Login & Push Registration (Scenario 3)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Login succeeds with valid credentials | [ ] | [ ] | |
| User redirected to home page | [ ] | [ ] | |
| Permission dialog appears | [ ] | [ ] | |
| Permission granted | [ ] | [ ] | |
| Device token generated | [ ] | [ ] | |
| Token registered in backend | [ ] | [ ] | |

### Push Notifications (Scenario 4)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Foreground notification shows toast | [ ] | [ ] | |
| Background notification appears | [ ] | [ ] | |
| Tap notification opens app | [ ] | [ ] | |

### Navigation (Scenario 5)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Home page loads correctly | [ ] | [ ] | |
| Demo Components page works | [ ] | [ ] | |
| Date Pickers page works | [ ] | [ ] | |

### Mobile Navigation (Scenario 6)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Bottom tab bar visible | [ ] | [ ] | |
| Home tab navigates correctly | [ ] | [ ] | |
| Demo tab navigates correctly | [ ] | [ ] | |
| Dates tab navigates correctly | [ ] | [ ] | |
| Active tab highlighted | [ ] | [ ] | |

### Safe Area Insets (Scenario 7)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Content below status bar | [ ] | [ ] | |
| Nav above home indicator | [ ] | [ ] | |
| Landscape mode works | [ ] | [ ] | |

### Logout (Scenario 8)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Logout button works | [ ] | [ ] | |
| Device unregistered (is_active=False) | [ ] | [ ] | |
| Redirected to login | [ ] | [ ] | |

### Re-Login (Scenario 9)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Login works again | [ ] | [ ] | |
| Device re-registered (is_active=True) | [ ] | [ ] | |
| Push notifications work | [ ] | [ ] | |

---

## Android Testing

### Fresh Install (Scenario 1)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| App installs without errors | [ ] | [ ] | |
| Login page loads | [ ] | [ ] | |
| No console errors | [ ] | [ ] | |

### Login & Push Registration (Scenario 3)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Login succeeds with valid credentials | [ ] | [ ] | |
| User redirected to home page | [ ] | [ ] | |
| Permission dialog (Android 13+) | [ ] | [ ] | |
| Permission granted | [ ] | [ ] | |
| FCM token generated | [ ] | [ ] | |
| Token registered in backend | [ ] | [ ] | |

### Push Notifications (Scenario 4)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Foreground notification shows toast | [ ] | [ ] | |
| Background notification appears | [ ] | [ ] | |
| Tap notification opens app | [ ] | [ ] | |

### Navigation (Scenario 5)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Home page loads correctly | [ ] | [ ] | |
| Demo Components page works | [ ] | [ ] | |
| Date Pickers page works | [ ] | [ ] | |

### Mobile Navigation (Scenario 6)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Bottom tab bar visible | [ ] | [ ] | |
| Home tab navigates correctly | [ ] | [ ] | |
| Demo tab navigates correctly | [ ] | [ ] | |
| Dates tab navigates correctly | [ ] | [ ] | |
| Active tab highlighted | [ ] | [ ] | |

### Safe Area Insets (Scenario 7)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Content below status bar | [ ] | [ ] | |
| Nav above navigation bar | [ ] | [ ] | |
| Landscape mode works | [ ] | [ ] | |

### Logout (Scenario 8)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Logout button works | [ ] | [ ] | |
| Device unregistered (is_active=False) | [ ] | [ ] | |
| Redirected to login | [ ] | [ ] | |

### Re-Login (Scenario 9)
| Step | Pass | Fail | Notes |
|------|------|------|-------|
| Login works again | [ ] | [ ] | |
| Device re-registered (is_active=True) | [ ] | [ ] | |
| Push notifications work | [ ] | [ ] | |

---

## Issues Found

| Issue # | Platform | Severity | Description | Status |
|---------|----------|----------|-------------|--------|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

---

## Sign-Off

| Platform | All Tests Passed | Tester Signature | Date |
|----------|------------------|------------------|------|
| iOS | [ ] Yes [ ] No | | |
| Android | [ ] Yes [ ] No | | |

---

## Quick Commands Reference

```bash
# Backend
cd apps/backend
python manage.py verify_push_notifications --list
python manage.py verify_push_notifications --send --email <user>

# Frontend build
cd apps/frontend
npm run generate && npm run mobile:sync

# Open IDEs
npm run mobile:ios
npm run mobile:android

# Verify setup
./scripts/verify-e2e-setup.sh --all
```
