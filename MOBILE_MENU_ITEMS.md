# Mobile Menu Items Reference

This document lists what items should appear in the mobile menu for each navbar type.

## Public Navbar (navbar_public.html)
**Used when:** User is not logged in

**Expected Menu Items:**
1. **Home** - Links to landing page
2. **Events** - Links to events grid
3. **Gallery** - Links to gallery page
4. **Feedback** - Links to feedback form
5. **Login** - Links to login page
6. **Register** - Links to registration page (styled as button)

**Total: 6 items**

---

## Student Navbar (navbar_student.html)
**Used when:** User is logged in as a student

**Expected Menu Items:**
1. **Home** - Links to landing page
2. **Events** - Links to events grid
3. **My Bookings** - Links to student bookings page
4. **Tickets** - Links to student tickets page
5. **Feedback** - Links to student feedback page

**Hidden on Mobile (desktop-only):**
- User info/profile link
- Logout button

**Total: 5 items visible on mobile**

---

## Admin Navbar (navbar_admin.html)
**Used when:** User is logged in as admin/manager/organizer/staff

**Expected Menu Items:**
- **Logout** button (but it's marked as desktop-only, so mobile menu may be empty)

**Note:** Admin navbar primarily uses the sidebar for navigation, so the mobile menu may only show logout if it's not marked as desktop-only.

**Total: 0-1 items (depending on desktop-only class)**

---

## Debugging

When you click the mobile menu button, check the browser console (F12) for detailed debug information showing:
- Which navbar type is active
- Expected items vs actual items found
- Display/visibility/opacity status of each item
- Any desktop-only items that should be hidden

