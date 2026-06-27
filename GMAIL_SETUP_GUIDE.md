# Gmail Setup Guide - Google Cloud Console (Beginner-Friendly)

## 🎯 Goal
Gmail API ko use karte ho emails read karne ke liye, lekin pehle Google Cloud Console mein project banani padegi aur OAuth credentials download karni padegi.

**Ye guide aapko BILKUL step-by-step dikhayega kya click karna!**

---

## 📋 Prerequisites (Pehle ye check karo)

- ✅ Google account hai (Gmail account jis se Inbox Sentinel use karega)
- ✅ Browser (Chrome/Firefox/Safari - koi bhi chalega)
- ✅ Internet connection
- ✅ 10 minutes ka time

---

## 🚀 STEP-BY-STEP SETUP

### **STEP 1: Google Cloud Console pe jaao**

1. Browser mein jaao: **https://console.cloud.google.com**
   
2. Ye screen dikhega (agar login nahi ho):
   ```
   ┌─────────────────────────────────┐
   │  "Sign in with Google"          │
   │  [Gmail ID likho]               │
   │  [Password likho]               │
   └─────────────────────────────────┘
   ```
   
   - Apna Gmail ID likho (jo Inbox Sentinel se use karega)
   - Password likho
   - Kisi bhi 2FA (Two-factor authentication) prompt ko complete karo

3. Login ho gaye to ye screen dikhega:
   ```
   ┌──────────────────────────────────────┐
   │ Google Cloud Console Dashboard       │
   │                                      │
   │ Upar left corner mein "Select a...   │
   │ project" likha hoga                  │
   └──────────────────────────────────────┘
   ```

---

### **STEP 2: Naya Project Banao**

1. Top left mein click karo **"Select a Project"** button (dropdown)
   
   Ye screen khulega:
   ```
   ┌──────────────────────────────────┐
   │ Projects                          │
   │                                   │
   │ ☐ My First Project (agar pehle   │
   │                     se hai)        │
   │                                   │
   │ [+ NEW PROJECT]                  │
   └──────────────────────────────────┘
   ```

2. **"NEW PROJECT"** button par click karo (neeche daya side par)

3. Ye dialog khulega:
   ```
   ┌──────────────────────────────────┐
   │ Create a new project              │
   │                                   │
   │ Project name: [____________]      │
   │                                   │
   │ [CANCEL]  [CREATE]               │
   └──────────────────────────────────┘
   ```

4. Project name likho: **`Inbox Sentinel`** (ya jo chahte ho)

5. **[CREATE]** button par click karo

6. 30 seconds wait karo (project create ho jaata hai)

   ```
   ⏳ "Creating project Inbox Sentinel..."
   ```

---

### **STEP 3: Gmail API ko Enable Karo**

1. Project create hone ke baad, left sidebar mein jaao:
   ```
   ☰ (hamburger menu - top left)
   ```

2. Click karo to ye menu khul jaata hai:
   ```
   ┌──────────────────┐
   │ APIs & Services  │  ← Click karo
   │ Credentials      │
   │ OAuth consent    │
   │ ...              │
   └──────────────────┘
   ```

3. **"APIs & Services"** par click karo

4. Ye page khulega:
   ```
   ┌─────────────────────────────────┐
   │ APIs & Services                  │
   │                                   │
   │ [+ ENABLE APIS AND SERVICES]    │
   │                                   │
   │ (empty area jahan APIs dekhenge) │
   └─────────────────────────────────┘
   ```

5. **"ENABLE APIS AND SERVICES"** button par click karo (blue button, top center)

6. Search bar mein likho: **`Gmail`**
   ```
   ┌──────────────────┐
   │ Search:          │
   │ [Gmail____]      │
   └──────────────────┘
   ```

7. Results mein **"Gmail API"** (pehla result) par click karo

8. Ye page khulega:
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

9. **[ENABLE]** button par click karo (blue button)

10. 10 seconds wait karo, API enable ho jaata hai!

---

### **STEP 4: OAuth Consent Screen Setup Karo**

1. Left sidebar mein "APIs & Services" ke under se:
   ```
   OAuth consent screen  ← Click karo
   ```

2. Ye screen khulega:
   ```
   ┌──────────────────────────────────┐
   │ OAuth consent screen             │
   │                                   │
   │ User Type:                        │
   │ ○ External                        │
   │ ○ Internal (agar aapka Google    │
   │         Workspace account hai)   │
   └──────────────────────────────────┘
   ```

3. **"External"** select karo (zyada tar log ke liye ye hai)

4. **[CREATE]** button par click karo (agar dikhta hai)

5. Ye form khulega:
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

   - **App name:** `Inbox Sentinel` likho
   - **User support email:** Apna Gmail likho
   - **Developer contact:** Apna Gmail likho

6. **[SAVE AND CONTINUE]** par click karo

7. Next page mein **"Scopes"** dikhega - ab **[SAVE AND CONTINUE]** karo (default fine hai)

8. Next page: **[SAVE AND CONTINUE]** karo

9. Summary page khulega, usse **[BACK TO DASHBOARD]** karo

---

### **STEP 5: OAuth 2.0 Credentials Banao**

1. Left sidebar mein "Credentials" par click karo:
   ```
   Credentials  ← Click karo
   ```

2. Ye page khulega:
   ```
   ┌──────────────────────────────────┐
   │ Credentials                       │
   │                                   │
   │ [+ CREATE CREDENTIALS]           │
   │   (dropdown button, blue)        │
   └──────────────────────────────────┘
   ```

3. **"CREATE CREDENTIALS"** button par click karo

   Dropdown menu khul jaata hai:
   ```
   ┌──────────────────────────────────┐
   │ OAuth client ID                  │  ← Click karo
   │ API key                          │
   │ Service account                  │
   └──────────────────────────────────┘
   ```

4. **"OAuth client ID"** par click karo

5. Ye dialog aayega:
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

   - **[CONFIGURE CONSENT SCREEN]** par click karo
   - Jo screen khule, usme **[SAVE AND CONTINUE]** 3-4 baar karo
   - Phir back aao

6. Ab phir se **"Create Credentials"** → **"OAuth client ID"** karo

7. Ab ye form khulega:
   ```
   ┌──────────────────────────────────┐
   │ Application type:                 │
   │ ○ Desktop app      ← SELECT KARO  │
   │ ○ Web application                 │
   │ ○ Android                         │
   │                                   │
   │ Name: [Inbox Sentinel]           │
   │                                   │
   │ [CREATE]                         │
   └──────────────────────────────────┘
   ```

   - **"Desktop app"** select karo
   - **Name:** `Inbox Sentinel` likho
   - **[CREATE]** click karo

8. Ye popup aayega:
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

   - **[DOWNLOAD JSON]** button par click karo!
   - Chrome ke downloads folder mein JSON file save ho jaata hai

---

### **STEP 6: Credentials.json File Ko Sahi Jagah Rakho**

1. Downloaded file ka naam ye hoga:
   ```
   client_secret_123456789.apps.googleusercontent.com.json
   ```

2. Is file ko rename karo: **`credentials.json`**

3. Is file ko move karo:
   ```
   inbox_sentinel/
   └── credentials/
       └── credentials.json  ← Yahan rakho
   ```

   (Windows Explorer/Finder se drag-drop karo)

4. Confirm: `c:\email_system\inbox_sentinel\credentials\credentials.json` mein file hona chahiye

---

### **STEP 7: Ready!**

Ab credentials download ho gaya! 🎉

Jab aap pehli baar Inbox Sentinel run karega, ye hoga:

```
Browser mein Google login screen aayega:
"Inbox Sentinel wants to access your Gmail"

[Allow]  [Deny]

Select [Allow] - to gmail_client.py ko token generate hota hai
Token save ho jaata hai: credentials/token.pickle
Next time automatic login ho jaata hai!
```

---

## 🔐 Security Notes (Important!)

```
credentials.json      ← SECRET! GitHub par upload mat karo!
credentials/          ← .gitignore mein already hain
token.pickle          ← SECRET! Saved locally

.gitignore file mein ye already likha hai:
credentials/
*.json
token.pickle

Isse GitHub ko signal jaata hai: "Ye files mat upload karna!"
```

---

## ✅ Checklist (Final Verification)

- ✅ Google Cloud Console mein "Inbox Sentinel" project banai?
- ✅ Gmail API enabled?
- ✅ OAuth consent screen setup?
- ✅ OAuth 2.0 Desktop App credentials banai?
- ✅ credentials.json download aur `credentials/` folder mein rakha?
- ✅ `.gitignore` mein credentials folder already likha hai?

---

## 🆘 Common Issues & Solutions

### Issue 1: "credentials.json not found"

```
Error: FileNotFoundError: credentials.json not found
```

**Fix:** File ko `inbox_sentinel/credentials/` folder mein rakho aur filename exactly `credentials.json` ho

### Issue 2: "Invalid client"

```
Error: oauth2_error
```

**Fix:** Google Cloud Console mein OAuth consent screen setup properly nahi hua
→ Phir se STEP 4 follow karo

### Issue 3: "Access denied"

```
Error: Access Denied
```

**Fix:** Google login screen mein [Allow] button par click karo

---

## 📝 Next Step (Step 4)

Ab credentials tayyar hain! 

Next, humm banayenge:
- **Embeddings** (sentence-transformers)
- **Qdrant client** (vector database)
- **RAG functions** (retrieve old emails by company)

**Ready?** 🚀
