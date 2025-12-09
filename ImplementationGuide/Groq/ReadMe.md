# Groq API Setup Guide

Complete guide to setting up Groq API for your project.

---

## What is Groq?

**Groq** is an AI inference company that provides:
- ✅ **Ultra-fast AI responses** (GPU-accelerated LPU chips)
- ✅ **Free tier** - No payment method required initially
- ✅ **Multiple models**: Llama 3.1, Mixtral, Gemma
- ✅ **Excellent LangChain support**
- ✅ **Stable API** - No deprecation issues

**Key Feature:** Groq uses custom "LPU" (Language Processing Unit) chips that are extremely fast at AI inference - often 10x faster than traditional GPU APIs.

---

## Step 1: Create a Groq Account

### 1.1 Go to Groq Console
Visit: **https://console.groq.com**

### 1.2 Sign Up
1. Click **"Sign Up"** or **"Get Started"**
2. Choose one of these sign-up methods:
   - **Email** (recommended - use your email)
   - **Google** (quick option)
   - **GitHub** (if you prefer)

3. Fill in your details:
   - Email address
   - Password
   - Name (optional)

4. Verify your email if prompted (check your inbox)

### 1.3 Log In
After signing up, log in with your credentials.

---

## Step 2: Generate API Key

### 2.1 Navigate to API Keys
Once logged in:
1. Go to: **https://console.groq.com/keys**
   - Or click on **"API Keys"** in the navigation menu
   - Or look for **"Keys"** / **"API Keys"** in the dashboard

### 2.2 Create New API Key
1. Click **"Create API Key"** or **"Generate New Key"** button
2. Give it a name (e.g., "Company Project")
3. Click **"Generate"** or **"Create"**

### 2.3 Copy Your Key
⚠️ **IMPORTANT:** Copy the API key immediately! It starts with `gsk_...` and looks like:
```
gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**You won't be able to see it again** after closing the dialog, so:
- Copy it right away
- Save it to your `.env` file immediately
- Don't share it publicly

---

## Step 3: Available Models

Groq offers several models on their free tier:

### Recommended Models:
- **`llama-3.1-8b-instant`** - Fast, efficient, great for demos
- **`llama-3.1-70b-versatile`** - More capable, slightly slower
- **`mixtral-8x7b-32768`** - Good balance
- **`gemma-7b-it`** - Google's Gemma model

### Model Comparison:
| Model | Speed | Quality | Best For |
|-------|-------|---------|----------|
| `llama-3.1-8b-instant` | ⚡⚡⚡ Very Fast | ⭐⭐⭐ Good | Demos, quick responses |
| `llama-3.1-70b-versatile` | ⚡⚡ Fast | ⭐⭐⭐⭐ Better | More complex tasks |
| `mixtral-8x7b-32768` | ⚡⚡ Fast | ⭐⭐⭐⭐ Better | Balanced use |

**Recommendation for your project:** Start with `llama-3.1-8b-instant` - it's fast and perfect for demos.

---

## Step 4: Free Tier Limits

Groq's free tier includes:
- ✅ **Generous rate limits** - Perfect for demos and testing
- ✅ **No credit card required** initially
- ✅ **Multiple models available**
- ✅ **Fast responses**

**Note:** Check Groq's website for current free tier limits as they may update.

---

## Step 5: Add to Your Project

### 5.1 Update `.env` File

Add to your `api/.env` file:

```bash
# Groq Configuration
AI_PROVIDER=groq
AI_MODEL=llama-3.1-8b-instant
GROQ_API_KEY=gsk_your-actual-api-key-here
```

Replace `gsk_your-actual-api-key-here` with your actual key from Step 2.

### 5.2 Update `env.example`

Add to `api/env.example`:

```bash
GROQ_API_KEY=gsk-xxxx  # Your Groq API key
```

---

## Step 6: Test Your API Key

You can test if your key works:

```bash
cd api
poetry run python -c "
import os
from dotenv import load_dotenv
from pathlib import Path

env_path = Path('.env')
load_dotenv(dotenv_path=env_path)

key = os.getenv('GROQ_API_KEY')
if key and key.startswith('gsk_'):
    print('✅ Groq API key found and looks valid')
    print(f'Key starts with: {key[:10]}...')
else:
    print('❌ Groq API key not found or invalid format')
"
```

---

## Step 7: Integration with Your Code

Once you have the key, we'll need to:
1. Install `langchain-groq` package
2. Add Groq support to `api/app/services/ai.py`
3. Test it

See integration guide in the next section.

---

## Troubleshooting

### Issue: "API key not found"
- ✅ Check that `GROQ_API_KEY` is in your `.env` file
- ✅ Make sure there are no spaces around the `=` sign
- ✅ Restart your server after adding the key

### Issue: "Invalid API key"
- ✅ Make sure you copied the full key (starts with `gsk_`)
- ✅ Check for extra spaces or quotes
- ✅ Verify the key is active in Groq console

### Issue: "Rate limit exceeded"
- ✅ You're using the free tier too much
- ✅ Wait a bit and try again
- ✅ Consider upgrading if needed

---

## Security Best Practices

1. **Never commit `.env` file** - It's already in `.gitignore`
2. **Don't share API keys** - Treat them like passwords
3. **Rotate keys** - If you suspect a key is compromised, generate a new one
4. **Use different keys** - One for development, one for production (when you deploy)

---

## Next Steps

After setting up your Groq account and API key:

1. ✅ Add the key to `api/.env`
2. ⏭️ Install `langchain-groq` package
3. ⏭️ Update code to support Groq
4. ⏭️ Test the integration

---

## Useful Links

- **Groq Console**: https://console.groq.com
- **API Keys Page**: https://console.groq.com/keys
- **Groq Documentation**: https://console.groq.com/docs
- **LangChain Groq Integration**: https://python.langchain.com/docs/integrations/chat/groq

---

## Summary Checklist

- [ ] Created Groq account at console.groq.com
- [ ] Generated API key (starts with `gsk_`)
- [ ] Copied and saved the key securely
- [ ] Added `GROQ_API_KEY` to `api/.env` file
- [ ] Verified key format is correct (no spaces, no quotes)
- [ ] Ready for code integration

Once you've completed these steps, let me know and we can add Groq support to your code!

