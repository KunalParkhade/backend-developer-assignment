# Quick Start Guide

## 🚀 Application is Running!

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/v1/docs

## ✅ Test Accounts

### Admin Account
- **Username**: `admin`
- **Password**: `Admin123`

### Regular User Account
- **Username**: `testuser`
- **Password**: `User123`

## 📝 Registration Requirements

When creating a new account, your password MUST:
- ✅ Be at least **8 characters** long
- ✅ Contain at least **1 uppercase letter** (A-Z)
- ✅ Contain at least **1 lowercase letter** (a-z)
- ✅ Contain at least **1 digit** (0-9)

### Valid Password Examples:
- ✅ `Password123`
- ✅ `MyPass123`
- ✅ `Test1234`
- ✅ `Welcome1`

### Invalid Password Examples:
- ❌ `Test123` (only 7 characters - too short)
- ❌ `password123` (no uppercase letter)
- ❌ `PASSWORD123` (no lowercase letter)
- ❌ `Password` (no digit)
- ❌ `Pass123` (only 7 characters)

## 🔐 How to Register

1. Go to http://localhost:3000
2. Click "Sign up" or go to the register page
3. Fill in the form:
   - **Email**: Must be a valid email format
   - **Username**: 3-50 characters, only letters, numbers, underscore, and hyphen
   - **Password**: Must meet the requirements above
   - **Full Name**: Optional
4. Click "Sign Up"
5. You'll be redirected to the login page
6. Use your username and password to log in

## 🔑 How to Login

1. Go to http://localhost:3000
2. Enter your **username** (not email)
3. Enter your **password**
4. Click "Sign In"

## ❓ Common Issues

### "Registration failed"
- **Check your password**: Make sure it meets all 4 requirements (8+ chars, uppercase, lowercase, digit)
- **Check the error message**: The form will show exactly what's wrong
- **Username taken**: Try a different username
- **Email already used**: Try a different email

### "Login failed"
- **Use username, not email**: Login requires your username
- **Check password**: Make sure you're using the correct password
- **Account not activated**: Make sure registration was successful

## 🧪 Testing the API Directly

### Register a new user:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "username": "newuser",
    "password": "Password123",
    "full_name": "New User"
  }'
```

### Login:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "Admin123"
  }'
```

## 📖 Next Steps

1. **Login** with one of the test accounts
2. **Create tasks** on the dashboard
3. **Test permissions** (admin vs regular user)
4. **Explore the API** at http://localhost:8000/api/v1/docs
5. **Check the full documentation** in README.md

## 🆘 Still Having Issues?

1. **Check browser console** for error messages (F12 -> Console)
2. **Check backend logs** in the terminal running uvicorn
3. **Verify services are running**:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:3000
   ```
4. **Check the detailed error message** - the forms show specific validation errors

---

**Remember**: The most common issue is using a password that doesn't meet the requirements!
