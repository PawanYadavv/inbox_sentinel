# Gmail Setup Guide - Google Cloud Console (Beginner-Friendly)

## 🎯 Goal
You will use the Gmail API to read emails. But first you need to create a project in Google Cloud Console and download OAuth credentials.

**This guide shows you exactly what to click, step by step.**

---

## 📋 Prerequisites (check these first)

- ✅ A Google account (the Gmail account Inbox Sentinel will use)
- ✅ A browser (Chrome/Firefox/Safari - any will work)
- ✅ An internet connection
- ✅ About 10 minutes

---

## 🚀 STEP-BY-STEP SETUP

### **STEP 1: Go to Google Cloud Console**

1. In your browser, go to: **https://console.cloud.google.com**

2. If you are not logged in, you will see a sign-in screen:
   ```
   ┌─────────────────────────────────┐
   │  "Sign in with Google"          │
   │  [Enter Gmail ID]               │
   │  [Enter Password]               │
   └─────────────────────────────────┘
   ```

   - Enter the Gmail ID that Inbox Sentinel will use
   - Enter your password
   - Complete any 2FA (two-factor authentication) prompt

3. Once logged in, you will see the dashboard:
   ```
   ┌──────────────────────────────────────┐
   │ Google Cloud Console Dashboard       │
   │                                      │
   │ In the top-left corner you will see  │
   │ "Select a project"                   │
   └──────────────────────────────────────┘
   ```

---

### **STEP 2: Create a new project**

1. In the top left, click the **"Select a Project"** button (dropdown).

   This screen opens:
   ```
   ┌──────────────────────────────────┐
   │ Projects                          │
   │                                   │
   │ ☐ My First Project (if you       │
   │                     already have)  │
   │                                   │
   │ [+ NEW PROJECT]                  │
   └──────────────────────────────────┘
   ```

2. Click the **"NEW PROJECT"** button (bottom right).

3. This dialog opens:
   ```
   ┌──────────────────────────────────┐
   │ Create a new project              │
   │                                   │
   │ Project name: [____________]      │
   │                                   │
   │ [CANCEL]  [CREATE]               │
   └──────────────────────────────────┘
   ```

4. Enter the project name: **`Inbox Sentinel`** (or whatever you prefer).

5. Click the **[CREATE]** button.

6. Wait about 30 seconds for the project to be created.

   ```
   ⏳ "Creating project Inbox Sentinel..."
   ```

---

### **STEP 3: Enable the Gmail API**

1. After the project is created, open the left sidebar:
   ```
   ☰ (hamburger menu - top left)
   ```

2. Clicking it opens this menu:
   ```
   ┌──────────────────┐
   │ APIs & Services  │  ← Click this
   │ Credentials      │
   │ OAuth consent    │
   │ ...              │
   └──────────────────┘
   ```

3. Click **"APIs & Services"**.

4. This page opens:
   ```
   ┌─────────────────────────────────┐
   │ APIs & Services                  │
   │                                   │
   │ [+ ENABLE APIS AND SERVICES]    │
   │                                   │
   │ (empty area where APIs appear)   │
   └─────────────────────────────────┘
   ```

5. Click the **"ENABLE APIS AND SERVICES"** button (blue, top center).

6. In the search bar, type: **`Gmail`**
   ```
   ┌──────────────────┐
   │ Search:          │
   │ [Gmail____]      │
   └──────────────────┘
   ```

7. In the results, click **"Gmail API"** (the first result).

8. This page opens:
   ```
   ┌──────────────────────────────────┐
   │ Gmail API                         │
   │                                   │
   │ Description: Provides access to  │
   │ Gmail mailbox data                │
   │                                   │
   │ [ENABLE]                         │
   └──────────────────────────────────┘
   ```

9. Click the **[ENABLE]** button (blue).

10. Wait about 10 seconds and the API is enabled.

---

### **STEP 4: Set up the OAuth consent screen**

1. In the left sidebar, under "APIs & Services":
   ```
   OAuth consent screen  ← Click this
   ```

2. This screen opens:
   ```
   ┌──────────────────────────────────┐
   │ OAuth consent screen             │
   │                                   │
   │ User Type:                        │
   │ ○ External                        │
   │ ○ Internal (if you have a Google │
   │         Workspace account)       │
   └──────────────────────────────────┘
   ```

3. Select **"External"** (this is the option for most people).

4. Click the **[CREATE]** button (if it appears).

5. This form opens:
   ```
   ┌──────────────────────────────────┐
   │ App name:       [Inbox Sentinel] │
   │                                   │
   │ User support email:               │
   │ [your-email@gmail.com]           │
   │                                   │
   │ Developer contact:                │
   │ [your-email@gmail.com]           │
   │                                   │
   │ [SAVE AND CONTINUE]              │
   └──────────────────────────────────┘
   ```

   - **App name:** enter `Inbox Sentinel`
   - **User support email:** enter your Gmail
   - **Developer contact:** enter your Gmail

6. Click **[SAVE AND CONTINUE]**.

7. The next page shows **"Scopes"** - just click **[SAVE AND CONTINUE]** (the default is fine).

8. On the next page, click **[SAVE AND CONTINUE]**.

9. A summary page opens; click **[BACK TO DASHBOARD]**.

---

### **STEP 5: Create OAuth 2.0 credentials**

1. In the left sidebar, click **"Credentials"**:
   ```
   Credentials  ← Click this
   ```

2. This page opens:
   ```
   ┌──────────────────────────────────┐
   │ Credentials                       │
   │                                   │
   │ [+ CREATE CREDENTIALS]           │
   │   (dropdown button, blue)        │
   └──────────────────────────────────┘
   ```

3. Click the **"CREATE CREDENTIALS"** button.

   A dropdown menu opens:
   ```
   ┌──────────────────────────────────┐
   │ OAuth client ID                  │  ← Click this
   │ API key                          │
   │ Service account                  │
   └──────────────────────────────────┘
   ```

4. Click **"OAuth client ID"**.

5. This dialog appears:
   ```
   ┌──────────────────────────────────┐
   │ Create OAuth 2.0 client ID       │
   │                                   │
   │ First, you need to set your      │
   │ OAuth consent screen domain      │
   │                                   │
   │ [CONFIGURE CONSENT SCREEN]       │
   └──────────────────────────────────┘
   ```

   - Click **[CONFIGURE CONSENT SCREEN]**
   - On the screen that opens, click **[SAVE AND CONTINUE]** 3-4 times
   - Then go back

6. Now again do **"Create Credentials"** → **"OAuth client ID"**.

7. This form opens:
   ```
   ┌──────────────────────────────────┐
   │ Application type:                 │
   │ ○ Desktop app      ← SELECT THIS  │
   │ ○ Web application                 │
   │ ○ Android                         │
   │                                   │
   │ Name: [Inbox Sentinel]           │
   │                                   │
   │ [CREATE]                         │
   └──────────────────────────────────┘
   ```

   - Select **"Desktop app"**
   - **Name:** enter `Inbox Sentinel`
   - Click **[CREATE]**

8. This popup appears:
   ```
   ┌──────────────────────────────────┐
   │ OAuth 2.0 client created!        │
   │                                   │
   │ Client ID: 123456...             │
   │ Client secret: xyz789...         │
   │                                   │
   │ [DOWNLOAD JSON]  [CLOSE]        │
   └──────────────────────────────────┘
   ```

   - Click the **[DOWNLOAD JSON]** button.
   - The JSON file is saved to your browser's downloads folder.

---

### **STEP 6: Put credentials.json in the right place**

1. The downloaded file will be named something like:
   ```
   client_secret_123456789.apps.googleusercontent.com.json
   ```

2. Rename this file to: **`credentials.json`**

3. Move this file to:
   ```
   inbox_sentinel/
   └── credentials/
       └── credentials.json  ← Put it here
   ```

   (Drag and drop it using Windows Explorer / Finder.)

4. Confirm that the file exists at: `c:\email_system\inbox_sentinel\credentials\credentials.json`

---

### **STEP 7: Ready!**

The credentials are now downloaded. 🎉

The first time you run Inbox Sentinel, this happens:

```
A Google login screen opens in the browser:
"Inbox Sentinel wants to access your Gmail"

[Allow]  [Deny]

Click [Allow] - then gmail_client.py generates a token
The token is saved to: credentials/token.pickle
Next time, login happens automatically!
```

---

## 🔐 Security Notes (Important!)

```
credentials.json      ← SECRET! Do not upload to GitHub!
credentials/          ← already in .gitignore
token.pickle          ← SECRET! Saved locally

The .gitignore file already contains:
credentials/
*.json
token.pickle

This tells GitHub: "Do not upload these files!"
```

---

## ✅ Checklist (Final Verification)

- ✅ Created the "Inbox Sentinel" project in Google Cloud Console?
- ✅ Enabled the Gmail API?
- ✅ Set up the OAuth consent screen?
- ✅ Created OAuth 2.0 Desktop App credentials?
- ✅ Downloaded credentials.json and placed it in the `credentials/` folder?
- ✅ Confirmed `.gitignore` already excludes the credentials folder?

---

## 🆘 Common Issues & Solutions

### Issue 1: "credentials.json not found"

```
Error: FileNotFoundError: credentials.json not found
```

**Fix:** Put the file in the `inbox_sentinel/credentials/` folder and make sure the filename is exactly `credentials.json`.

### Issue 2: "Invalid client"

```
Error: oauth2_error
```

**Fix:** The OAuth consent screen was not set up correctly in Google Cloud Console.
→ Follow STEP 4 again.

### Issue 3: "Access denied"

```
Error: Access Denied
```

**Fix:** Click the [Allow] button on the Google login screen.

---

## 📝 What's next

Your credentials are ready. The rest of the system handles:

- **Embeddings** (OpenAI `text-embedding-3-small`)
- **Qdrant client** (vector database)
- **RAG functions** (retrieve old emails by company)

You're ready to run the app. 🚀
