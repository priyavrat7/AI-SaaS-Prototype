# Free AI API Alternatives for LangChain Integration

This document compares free AI API services that work with LangChain and don't require upfront payment methods.

## ⚠️ Known Deprecation Issues

| Service | Status | Issue |
|---------|--------|-------|
| **Hugging Face Inference API** | 🔴 **DEPRECATED** | `api-inference.huggingface.co` endpoint deprecated (returns 410). New router endpoint format unclear/unstable. |
| **Groq** | ✅ **ACTIVE** | Currently stable, no deprecation issues reported |
| **Together.ai** | ✅ **ACTIVE** | Currently stable, actively maintained |
| **OpenAI** | ✅ **ACTIVE** | Stable (requires payment method) |
| **Anthropic Claude** | ✅ **ACTIVE** | Stable (requires payment method) |

## Quick Comparison Table

| Service | Free Tier | Payment Method Required? | LangChain Support | Speed | Status | Deprecation Risk |
|---------|-----------|-------------------------|-------------------|-------|--------|------------------|
| **Groq** | ✅ Very generous | ❌ No (initially) | ✅ Excellent | ⚡ Very Fast | ✅ Active | ✅ Low |
| **Together.ai** | ✅ Good | ❌ No (initially) | ✅ Yes | ⚡ Fast | ✅ Active | ✅ Low |
| **Hugging Face** | ✅ 1K req/month | ❌ No | ✅ Yes | 🐢 Variable | 🔴 **DEPRECATED ENDPOINT** | 🔴 High |
| **Perplexity** | ✅ Limited | ❌ No (initially) | ⚠️ Partial | ⚡ Fast | ✅ Active | ✅ Low |
| **Anthropic Claude** | ⚠️ Trial credits | ✅ Yes | ✅ Yes | ⚡ Fast | ✅ Active | ✅ Low |
| **OpenAI** | ⚠️ Trial credits | ✅ Yes | ✅ Yes | ⚡ Fast | ✅ Active | ✅ Low |

## Top Recommendations

### 1. **Groq** ⭐ (Best Option)

**Why:**
- ✅ **Very fast** responses (GPU acceleration)
- ✅ **Generous free tier** - no credit card initially
- ✅ **Excellent LangChain support** - `langchain-groq` package
- ✅ **Multiple models**: Llama 3.1, Mixtral, Gemma

**How to get:**
1. Go to https://console.groq.com
2. Sign up (free)
3. Get API key from https://console.groq.com/keys
4. No payment method required initially

**LangChain Integration:**
```python
from langchain_groq import ChatGroq

llm = ChatGroq(
    groq_api_key="your-key",
    model_name="llama-3.1-8b-instant"
)
```

**Free Tier Limits:**
- Very generous rate limits
- Perfect for demos and testing

---

### 2. **Together.ai** ⭐⭐

**Why:**
- ✅ **No payment method** required initially
- ✅ **Multiple open models** (Llama, Mistral, etc.)
- ✅ **LangChain support** available

**How to get:**
1. Go to https://api.together.xyz
2. Sign up
3. Get API key
4. No credit card needed initially

**LangChain Integration:**
```python
from langchain_together import Together

llm = Together(
    together_api_key="your-key",
    model="mistralai/Mixtral-8x7B-Instruct-v0.1"
)
```

---

### 3. **Perplexity API**

**Why:**
- ✅ Free tier available
- ⚠️ More focused on search/answers
- ⚠️ Limited LangChain integration

**Status:** Less suitable for your use case (mixing guidance).

---

## Recommendation for Your Project

### **Best Choice: Groq**

1. **Fastest setup**: Sign up, get key, integrate
2. **No payment method** required initially
3. **Excellent LangChain support**: `langchain-groq` package
4. **Fast responses**: Great for demos
5. **Multiple models**: Llama 3.1 is excellent

### Integration Steps

1. **Install LangChain Groq:**
   ```bash
   cd api
   poetry add langchain-groq
   ```

2. **Get API Key:**
   - Sign up at https://console.groq.com
   - Get key from https://console.groq.com/keys

3. **Update `.env`:**
   ```bash
   AI_PROVIDER=groq
   AI_MODEL=llama-3.1-8b-instant
   GROQ_API_KEY=your-groq-key-here
   ```

4. **Update code** to support Groq (similar to OpenAI/HuggingFace)

---

## Alternative: Stick with Mock Mode

For this project, **mock mode is perfectly acceptable**:
- ✅ Project brief says "mocked integration is acceptable"
- ✅ Your architecture demonstrates LangChain patterns
- ✅ Code is production-ready
- ✅ No API dependency issues

---

## Deprecation Status Summary

### 🔴 Known Issues
- **Hugging Face Inference API**: The `api-inference.huggingface.co` endpoint is deprecated (returns 410). While HF suggests using `router.huggingface.co`, the exact format is unclear and may not work for all models. **Risk: High** - Endpoint migration is incomplete.

### ✅ Stable Options (No Known Deprecation Issues)
- **Groq**: Actively maintained, stable API, widely used
- **Together.ai**: Active development, stable endpoints
- **OpenAI**: Enterprise-grade, very stable (but requires payment method)
- **Anthropic**: Enterprise-grade, very stable (but requires payment method)

### ⚠️ Recommendation
**Use Groq or Together.ai** for production/demos - they have:
- Stable endpoints
- No known deprecation issues
- Active maintenance
- Good LangChain support

**Avoid Hugging Face Inference API** for now until the endpoint migration is complete.

## Summary

**For immediate use:** **Groq** is the best free option:
- ✅ Fast setup
- ✅ No payment method initially  
- ✅ Excellent LangChain support
- ✅ Very fast responses
- ✅ **No deprecation issues**

**For this project:** **Mock mode** is also perfectly fine and demonstrates your architecture clearly.

